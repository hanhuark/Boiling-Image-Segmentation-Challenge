"""Foreground overlap and a challenge-specific contour-F adaptation.

The region/contour principle follows DAVIS. The four-neighbor inner contour,
ROI-relative tolerance and exclusion band are explicit challenge choices, not
claims of byte-identical DAVIS behavior. See docs/metrics.md for provenance.
"""

from typing import Sequence

import numpy as np

from .geometry import (
    binary_mask,
    boundary_tolerance,
    contour,
    contour_support,
    distance_from,
    valid_region,
)


def score_semantic(
    predicted: np.ndarray,
    reference: np.ndarray,
    *,
    roi: Sequence[int],
    ignore: np.ndarray | None = None,
) -> dict[str, float | int]:
    reference = binary_mask(reference)
    predicted = binary_mask(predicted, reference.shape)
    valid = valid_region(reference.shape, roi, ignore)
    valid_count = int(valid.sum())
    if valid_count == 0:
        raise ValueError("Image has no valid pixels; it cannot receive a score")
    p, g = predicted & valid, reference & valid
    p_count, g_count = int(p.sum()), int(g.sum())
    intersection, union = int((p & g).sum()), int((p | g).sum())
    iou = intersection / union if union else 1.0
    dice = 2 * intersection / (p_count + g_count) if p_count + g_count else 1.0
    radius = boundary_tolerance(roi)
    support = contour_support(reference.shape, roi, ignore, radius)
    bp, bg = contour(predicted) & support, contour(reference) & support
    if p_count == 0 or g_count == 0:
        precision = recall = boundary_f = float(p_count == g_count)
    elif not bp.any() or not bg.any():
        precision = recall = boundary_f = float(not bp.any() and not bg.any())
    else:
        precision = float((distance_from(bg)[bp] <= radius).mean())
        recall = float((distance_from(bp)[bg] <= radius).mean())
        boundary_f = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    p_fraction, g_fraction = p_count / valid_count, g_count / valid_count
    return {
        "score": float((iou + boundary_f) / 2),
        "iou": float(iou),
        "dice": float(dice),
        "boundary_precision": precision,
        "boundary_recall": recall,
        "boundary_f": boundary_f,
        "boundary_tolerance_px": radius,
        "valid_pixels": valid_count,
        "reference_area_fraction": g_fraction,
        "predicted_area_fraction": p_fraction,
        "area_signed_error": p_fraction - g_fraction,
        "area_abs_error": abs(p_fraction - g_fraction),
        "reference_empty": int(g_count == 0),
    }
