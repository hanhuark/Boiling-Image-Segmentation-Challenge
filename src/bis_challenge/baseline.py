"""Transparent Otsu/component starter, not a validated boiling model."""

from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image
from scipy import ndimage

from .demo import empty_output
from .geometry import NEIGHBORS_4, valid_region
from .interchange import load_input_manifest, safe_path, save_mask, write_json


def otsu_threshold(pixels: np.ndarray) -> int:
    """Maximize between-class variance of a uint8 grayscale histogram."""
    histogram = np.bincount(np.asarray(pixels, dtype=np.uint8).ravel(), minlength=256).astype(float)
    probability = histogram / histogram.sum()
    weight = np.cumsum(probability)
    moment = np.cumsum(probability * np.arange(256))
    denominator = weight * (1 - weight)
    variance = np.full(256, -1.0)
    usable = denominator > 0
    variance[usable] = (moment[-1] * weight[usable] - moment[usable]) ** 2 / denominator[usable]
    return int(np.argmax(variance)) if usable.any() else int(np.flatnonzero(histogram)[0])


def predict(input_manifest: Path, output: Path, polarity: str = "bright") -> dict:
    if polarity not in {"bright", "dark"}:
        raise ValueError("Foreground polarity must be bright or dark")
    started = perf_counter()
    input_manifest = Path(input_manifest)
    rows = load_input_manifest(input_manifest)
    output = empty_output(output)
    predictions = []
    for index, row in enumerate(rows):
        shape = (row["height"], row["width"])
        with Image.open(safe_path(input_manifest.parent, row["image"])) as image:
            if image.size != (shape[1], shape[0]):
                raise ValueError("Input image dimensions differ from input manifest")
            gray = np.asarray(image.convert("L"))
        region = valid_region(shape, row["roi"])
        threshold = otsu_threshold(gray[region])
        foreground = ((gray > threshold) if polarity == "bright" else (gray <= threshold)) & region
        labels, count = ndimage.label(foreground, structure=NEIGHBORS_4)
        areas = np.bincount(labels.ravel())
        # A declared baseline cap, not a change to semantic foreground coverage.
        selected = sorted(range(1, count + 1), key=lambda label: (-int(areas[label]), label))[:500]
        prefix = f"masks/case_{index:06d}"
        semantic_file = prefix + "_semantic.png"
        save_mask(output / semantic_file, foreground)
        instances = []
        for number, label in enumerate(selected):
            filename = prefix + f"_object_{number:03d}.png"
            save_mask(output / filename, labels == label)
            instances.append(dict(mask=filename, score=1.0))
        predictions.append(dict(id=row["id"], semantic=semantic_file, instances=instances))
    write_json(output / "predictions.json", dict(schema_version="1.0", images=predictions))
    runtime = dict(model="otsu-components", polarity=polarity, images=len(rows), prediction_body_seconds=perf_counter() - started)
    write_json(output / "runtime.json", runtime)
    return runtime
