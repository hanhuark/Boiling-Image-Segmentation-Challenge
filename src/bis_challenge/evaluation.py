"""File-bundle orchestration. It scores files; it does not run entrant code."""

from collections import defaultdict
from importlib.metadata import version
from pathlib import Path

import numpy as np

from . import __version__
from .aggregation import aggregate_domains, aggregate_images
from .geometry import valid_region
from .instance import evaluate_instances
from .interchange import load_mask, load_prediction_manifest, load_reference_manifest, read_json, safe_path
from .semantic import score_semantic


def score_bundle(reference_file: Path, prediction_file: Path, track: str = "both") -> dict:
    if track not in {"semantic", "instance", "both"}:
        raise ValueError("Track must be semantic, instance, or both")
    reference_file, prediction_file = Path(reference_file), Path(prediction_file)
    references = load_reference_manifest(reference_file)
    predictions = load_prediction_manifest(prediction_file, {row["id"] for row in references}, track)
    semantic_rows, count_rows = [], []
    domains = defaultdict(list)
    for row in references:
        domains[(row["mode"], row["fluid"], row["domain"])].append(row)
    domain_results = []

    def load_reference(row, field):
        filename = row.get(field)
        return load_mask(safe_path(reference_file.parent, filename), (row["height"], row["width"])) if filename else None

    for (mode, fluid, domain), rows in sorted(domains.items()):
        domain_result = dict(mode=mode, fluid=fluid, domain=domain)
        if track in {"semantic", "both"}:
            for row in rows:
                prediction = predictions[row["id"]]
                result = score_semantic(
                    load_mask(safe_path(prediction_file.parent, prediction["semantic"]), (row["height"], row["width"])),
                    load_reference(row, "semantic"), roi=row["roi"], ignore=load_reference(row, "semantic_ignore"))
                semantic_rows.append(dict(id=row["id"], mode=mode, fluid=fluid, domain=domain, group=row["group"], **result))

        def instance_records():
            for row in rows:
                shape = (row["height"], row["width"])
                foreground = load_reference(row, "semantic")
                uncertainty = load_reference(row, "semantic_ignore")
                cluster = load_reference(row, "cluster_ignore")
                valid = valid_region(shape, row["roi"], uncertainty)
                if cluster is not None and (cluster & valid & ~foreground).any():
                    raise ValueError("Cluster reference lies outside semantic foreground")
                objects = [load_mask(safe_path(reference_file.parent, name), shape) for name in row["instances"]]
                if any((mask & valid & ~foreground).any() for mask in objects):
                    raise ValueError("Individual reference lies outside semantic foreground")
                covered = cluster.copy() if cluster is not None else np.zeros(shape, bool)
                for mask in objects:
                    covered |= mask
                if (foreground & valid & ~covered).any():
                    raise ValueError("Reference instance/cluster coverage is incomplete; annotate or explicitly ignore uncertain foreground")
                predicted = [(load_mask(safe_path(prediction_file.parent, item["mask"]), shape), item["score"])
                             for item in predictions[row["id"]]["instances"]]
                yield dict(id=row["id"], shape=shape, roi=row["roi"], reference=objects,
                           predicted=predicted, semantic_ignore=uncertainty, cluster_ignore=cluster)

        if track in {"instance", "both"}:
            instances = evaluate_instances(instance_records())
            domain_result.update(ap=instances["ap"], ap50=instances["ap50"], ap75=instances["ap75"],
                reference_count=instances["reference_count"], matched_count=instances["matched_count"],
                matched_size_mae_px=instances["matched_size_mae_px"])
            for row in rows:
                counts = instances["images"][row["id"]]
                count_rows.append(dict(id=row["id"], mode=mode, fluid=fluid, domain=domain, group=row["group"], **counts))
        domain_results.append(domain_result)

    origin = read_json(reference_file)["data_origin"]
    result = dict(protocol_version="BISC-1.0", software_version=__version__, track=track,
        data_origin=origin, dependencies={name: version(name) for name in ["numpy", "scipy", "pillow", "pycocotools"]},
        domains=domain_results)
    if semantic_rows:
        result["semantic"] = {metric: aggregate_images(semantic_rows, metric) for metric in
            ["score", "iou", "dice", "boundary_f", "area_abs_error", "area_signed_error"]}
        result["semantic"]["area_mae_percentage_points"] = 100 * result["semantic"]["area_abs_error"]
        result["semantic_images"] = semantic_rows
    if count_rows:
        result["instance"] = dict(score=aggregate_domains(domain_results, "ap"),
            ap50=aggregate_domains(domain_results, "ap50"), ap75=aggregate_domains(domain_results, "ap75"),
            count_mae=aggregate_images(count_rows, "count_abs_error"),
            count_signed_bias=aggregate_images(count_rows, "count_signed_error"))
        result["instance_images"] = count_rows
    return result
