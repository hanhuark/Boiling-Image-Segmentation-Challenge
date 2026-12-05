"""Strict JSON/PNG interchange and relative paths confined to their bundle."""

import json
import re
from pathlib import Path, PurePosixPath

import numpy as np
from PIL import Image

from .geometry import checked_roi, valid_region


def safe_path(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError("Paths must be nonempty POSIX-style relative paths")
    relative = PurePosixPath(value)
    for component in value.split("/"):
        if component.endswith((".", " ")) or re.match(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", component, re.IGNORECASE):
            raise ValueError("Reserved device names and trailing dots/spaces are prohibited")
    if relative.is_absolute() or any(part in {".", ".."} for part in value.split("/")):
        raise ValueError("Absolute or traversal paths are prohibited")
    root = Path(root).resolve()
    result = (root / value).resolve()
    if not result.is_relative_to(root) or result == root:
        raise ValueError("Path escapes its bundle root")
    return result


def read_json(path: Path) -> dict:
    path = Path(path)
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("JSON manifest exceeds the 64-MiB limit")
    with path.open(encoding="utf-8") as stream:
        result = json.load(stream)
    if not isinstance(result, dict):
        raise ValueError("Manifest root must be a JSON object")
    return result


def write_json(path: Path, value: dict) -> None:
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def load_mask(path: Path, shape: tuple[int, int]) -> np.ndarray:
    with Image.open(path) as image:
        if image.format != "PNG" or image.mode not in {"1", "L", "P"}:
            raise ValueError("Mask must be a one-channel binary PNG")
        if image.size != (shape[1], shape[0]):
            raise ValueError("Mask dimensions differ from original image dimensions")
        array = np.asarray(image)
    values = set(np.unique(array).tolist())
    if not values <= {0, 1} and not values <= {0, 255}:
        raise ValueError("Mask values must be binary 0/1 or 0/255")
    return array != 0


def save_mask(path: Path, mask: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.asarray(mask, dtype=np.uint8) * 255).save(path)


def _header(data: dict, allowed: set[str]) -> list[dict]:
    if set(data) - allowed:
        raise ValueError("Manifest contains unexpected root fields")
    if data.get("schema_version") != "1.0" or not isinstance(data.get("images"), list) or not data["images"]:
        raise ValueError("Manifest needs schema_version 1.0 and a nonempty images list")
    seen = set()
    for row in data["images"]:
        if not isinstance(row, dict):
            raise ValueError("Each image entry must be an object")
        image_id = row.get("id")
        if not isinstance(image_id, str) or not image_id or len(image_id) > 128:
            raise ValueError("Image id must be a nonempty string of at most 128 characters")
        if image_id in seen:
            raise ValueError("duplicate image id")
        seen.add(image_id)
    return sorted(data["images"], key=lambda row: row["id"])


def _image_geometry(row: dict) -> tuple[int, int]:
    shape = (row.get("height"), row.get("width"))
    valid_region(shape, row.get("roi"))
    return shape


def load_input_manifest(path: Path) -> list[dict]:
    path = Path(path)
    rows = _header(read_json(path), {"schema_version", "images"})
    for row in rows:
        if set(row) != {"id", "image", "width", "height", "roi"}:
            raise ValueError("Input image has missing or unexpected fields (labels/metadata are prohibited)")
        _image_geometry(row)
        safe_path(path.parent, row["image"])
    return rows


def load_reference_manifest(path: Path) -> list[dict]:
    path = Path(path)
    data = read_json(path)
    if data.get("data_origin") not in {"public_development", "private_qualification", "private_final", "synthetic_illustration"}:
        raise ValueError("Reference manifest needs an explicit supported data_origin")
    rows = _header(data, {"schema_version", "images", "data_origin"})
    required = {"id", "width", "height", "roi", "mode", "fluid", "domain", "group", "semantic", "instances"}
    allowed = required | {"semantic_ignore", "cluster_ignore"}
    for row in rows:
        if not required <= set(row) or set(row) - allowed:
            raise ValueError("Reference image has missing or unexpected fields")
        _image_geometry(row)
        for field in ["mode", "fluid", "domain", "group"]:
            if not isinstance(row[field], str) or not row[field]:
                raise ValueError("Reference grouping fields must be nonempty strings")
        if row["mode"] not in {"pool", "flow"}:
            raise ValueError("Reference mode must be pool or flow")
        if not isinstance(row["instances"], list):
            raise ValueError("Reference instances must be a list of relative mask paths")
        for field in ["semantic", "semantic_ignore", "cluster_ignore"]:
            if row.get(field) is not None:
                safe_path(path.parent, row[field])
        for filename in row["instances"]:
            safe_path(path.parent, filename)
        if len(set(row["instances"])) != len(row["instances"]):
            raise ValueError("Reference contains duplicate instance paths")
    return rows


def load_prediction_manifest(path: Path, expected_ids: set[str], track: str) -> dict[str, dict]:
    path = Path(path)
    rows = _header(read_json(path), {"schema_version", "images"})
    if {row["id"] for row in rows} != expected_ids:
        raise ValueError("Prediction ids must exactly match reference ids; missing/extra cases are invalid")
    result = {}
    for row in rows:
        if set(row) - {"id", "semantic", "instances"}:
            raise ValueError("Prediction entry contains unexpected fields")
        if track in {"semantic", "both"} and not isinstance(row.get("semantic"), str):
            raise ValueError("Semantic track requires a foreground mask for every image")
        if row.get("semantic") is not None:
            safe_path(path.parent, row["semantic"])
        if track in {"instance", "both"} and not isinstance(row.get("instances"), list):
            raise ValueError("Instance track requires a list for every image, including empty lists")
        if row.get("instances") is not None:
            if not isinstance(row["instances"], list) or len(row["instances"]) > 500:
                raise ValueError("Instance predictions must be a list of at most 500 objects")
            for item in row["instances"]:
                if not isinstance(item, dict) or set(item) != {"mask", "score"}:
                    raise ValueError("Each predicted instance needs exactly mask and score")
                safe_path(path.parent, item["mask"])
                confidence = item["score"]
                if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not np.isfinite(confidence) or not 0 <= confidence <= 1:
                    raise ValueError("Instance confidence must be finite and in [0,1]")
        result[row["id"]] = row
    return result
