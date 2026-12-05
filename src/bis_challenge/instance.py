"""Domain-pooled COCO-style AP with explicit challenge preprocessing.

pycocotools supplies ordinary one-to-one confidence-ranked matching. Uncertain
regions are clipped before encoding; they are not masqueraded as COCO crowds.
We extract precision at maxDets=500 directly, avoiding summarize()'s 100 cap.
"""

from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from typing import Iterable

import numpy as np
from pycocotools import mask as mask_api
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

from .geometry import binary_mask, boundary_tolerance, buffered_ignore, checked_roi, valid_region

MAX_DETECTIONS = 500


def _annotation(mask: np.ndarray, image_id: int, object_id: int) -> dict:
    encoded = mask_api.encode(np.asfortranarray(mask, dtype=np.uint8))
    return dict(
        id=object_id,
        image_id=image_id,
        category_id=1,
        segmentation=encoded,
        area=float(mask_api.area(encoded)),
        bbox=mask_api.toBbox(encoded).tolist(),
        iscrowd=0,
    )


def evaluate_instances(images: Iterable[dict]) -> dict:
    """Score one imaging domain; iterable records avoid retaining decoded masks.

    A record contains id, roi, reference masks and (mask, confidence) predictions.
    Optional fields are shape, semantic_ignore and cluster_ignore. Empty masks
    before clipping are invalid; masks entirely removed by ignore/ROI are ignored.
    All retained submitted predictions contribute to count diagnostics.
    """
    image_rows, references, detections = [], [], []
    image_names, diagnostics = {}, {}
    gt_index, dt_index = 0, 0
    for image_index, image in enumerate(images, start=1):
        name = image["id"]
        if not isinstance(name, str) or not name:
            raise ValueError("Image id must be a nonempty string")
        if name in diagnostics:
            raise ValueError(f"duplicate image id: {name}")
        raw_gt, raw_dt = image["reference"], image["predicted"]
        if len(raw_dt) > MAX_DETECTIONS:
            raise ValueError("Submission exceeds the 500-instance limit for an image")
        x, y, width, height = checked_roi(image["roi"])
        candidates = list(raw_gt) + [entry[0] for entry in raw_dt]
        shape = image.get("shape") or (np.asarray(candidates[0]).shape if candidates else (y + height, x + width))
        uncertainty = np.zeros(shape, bool)
        for key in ["semantic_ignore", "cluster_ignore"]:
            if image.get(key) is not None:
                uncertainty |= binary_mask(image[key], shape)
        ignored = buffered_ignore(uncertainty, boundary_tolerance(image["roi"]))
        valid = valid_region(shape, image["roi"], ignored)
        if not valid.any():
            raise ValueError(f"Image {name} has no valid instance pixels")
        image_rows.append(dict(id=image_index, width=shape[1], height=shape[0]))
        image_names[image_index] = name
        n_gt, n_dt = 0, 0
        reference_masks_seen = set()
        for mask in raw_gt:
            original = binary_mask(mask, shape)
            if not original.any():
                raise ValueError("Reference instance mask is empty before clipping")
            digest = sha256(original.tobytes()).digest()
            if digest in reference_masks_seen:
                raise ValueError("Reference contains duplicate instance geometry")
            reference_masks_seen.add(digest)
            clipped = original & valid
            if clipped.any():
                gt_index += 1
                references.append(_annotation(clipped, image_index, gt_index))
                n_gt += 1
        if n_gt > MAX_DETECTIONS:
            raise ValueError("Reference exceeds 500 resolvable instances; dataset must be reviewed")
        for mask, confidence in raw_dt:
            if isinstance(confidence, bool) or not np.isfinite(confidence) or not 0 <= confidence <= 1:
                raise ValueError("Instance confidence must be finite and in [0,1]")
            original = binary_mask(mask, shape)
            if not original.any():
                raise ValueError("Predicted instance mask is empty before clipping")
            clipped = original & valid
            if clipped.any():
                dt_index += 1
                annotation = _annotation(clipped, image_index, dt_index)
                annotation["score"] = float(confidence)
                detections.append(annotation)
                n_dt += 1
        diagnostics[name] = dict(
            reference_count=n_gt,
            predicted_count=n_dt,
            count_signed_error=n_dt - n_gt,
            count_abs_error=abs(n_dt - n_gt),
            valid_pixels=int(valid.sum()),
            matched_count=0,
            matched_size_mae_px=None,
        )
    if not references:
        raise ValueError("Domain has no scored reference instances; AP is undefined")
    if not detections:
        return dict(ap=0.0, ap50=0.0, ap75=0.0, reference_count=gt_index,
                    max_detections=MAX_DETECTIONS, matched_count=0,
                    matched_size_mae_px=None, images=diagnostics)
    with redirect_stdout(StringIO()):
        truth, prediction = COCO(), COCO()
        truth.dataset = dict(images=image_rows, categories=[dict(id=1, name="bubble")], annotations=references)
        prediction.dataset = dict(images=image_rows, categories=[dict(id=1, name="bubble")], annotations=detections)
        truth.createIndex()
        prediction.createIndex()
        evaluator = COCOeval(truth, prediction, iouType="segm")
        evaluator.params.maxDets = [MAX_DETECTIONS]
        evaluator.params.areaRng = [[0, float("inf")]]
        evaluator.params.areaRngLbl = ["all"]
        evaluator.evaluate()
        evaluator.accumulate()
    # Axes are IoU, recall, category, area range, maxDets.
    precision = evaluator.eval["precision"][:, :, 0, 0, 0]
    if (precision < 0).any():
        raise ValueError("Undefined COCO precision cannot enter a domain score")
    ious = evaluator.params.iouThrs
    size_errors, matched_count = [], 0
    gt_by_id = {entry["id"]: entry for entry in references}
    dt_by_id = {entry["id"]: entry for entry in detections}
    for evaluated in evaluator.evalImgs:
        if evaluated is None:
            continue
        local_errors = []
        for detection_id, reference_id in zip(evaluated["dtIds"], evaluated["dtMatches"][0]):
            if reference_id:
                area_gt = gt_by_id[int(reference_id)]["area"]
                area_dt = dt_by_id[detection_id]["area"]
                local_errors.append(abs(2 * np.sqrt(area_dt / np.pi) - 2 * np.sqrt(area_gt / np.pi)))
        name = image_names[evaluated["image_id"]]
        diagnostics[name]["matched_count"] = len(local_errors)
        diagnostics[name]["matched_size_mae_px"] = float(np.mean(local_errors)) if local_errors else None
        size_errors.extend(local_errors)
        matched_count += len(local_errors)
    return dict(
        ap=float(precision.mean()),
        ap50=float(precision[np.isclose(ious, 0.5)].mean()),
        ap75=float(precision[np.isclose(ious, 0.75)].mean()),
        reference_count=gt_index,
        max_detections=MAX_DETECTIONS,
        matched_count=matched_count,
        matched_size_mae_px=float(np.mean(size_errors)) if size_errors else None,
        images=diagnostics,
    )
