"""Pixel geometry; all coordinates are native-resolution image coordinates."""

from numbers import Integral
from typing import Sequence

import numpy as np
from scipy import ndimage

NEIGHBORS_4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool)


def binary_mask(mask: np.ndarray, shape: tuple[int, int] | None = None) -> np.ndarray:
    array = np.asarray(mask)
    if array.ndim != 2 or 0 in array.shape:
        raise ValueError("A binary mask must be a nonempty two-dimensional array")
    if shape is not None and array.shape != shape:
        raise ValueError(f"Mask shape {array.shape} differs from expected shape {shape}")
    if not np.all((array == 0) | (array == 1)):
        raise ValueError("Mask values must be binary (zero or one)")
    return array.astype(bool, copy=False)


def checked_roi(roi: Sequence[int]) -> tuple[int, int, int, int]:
    try:
        roi = tuple(roi)
    except TypeError as exc:
        raise ValueError("ROI must contain integer x, y, width, height") from exc
    if len(roi) != 4 or any(isinstance(v, bool) or not isinstance(v, Integral) for v in roi):
        raise ValueError("ROI must contain integer x, y, width, height")
    x, y, width, height = map(int, roi)
    if min(x, y) < 0 or min(width, height) <= 0:
        raise ValueError("ROI origin must be nonnegative and dimensions positive")
    return x, y, width, height


def boundary_tolerance(roi: Sequence[int]) -> int:
    _, _, width, height = checked_roi(roi)
    return max(1, int(np.ceil(0.005 * np.hypot(width, height))))


def valid_region(
    shape: tuple[int, int], roi: Sequence[int], ignore: np.ndarray | None = None
) -> np.ndarray:
    try:
        shape = tuple(shape)
    except TypeError as exc:
        raise ValueError("Image shape must be a positive integer height/width pair") from exc
    if len(shape) != 2 or any(isinstance(v, bool) or not isinstance(v, Integral) for v in shape) or min(shape) <= 0:
        raise ValueError("Image shape must be a positive height/width pair")
    x, y, width, height = checked_roi(roi)
    if x + width > shape[1] or y + height > shape[0]:
        raise ValueError("ROI extends outside image shape")
    valid = np.zeros(shape, dtype=bool)
    valid[y : y + height, x : x + width] = True
    if ignore is not None:
        valid &= ~binary_mask(ignore, shape)
    return valid


def distance_from(mask: np.ndarray) -> np.ndarray:
    """Euclidean center-to-center distance to true pixels; infinity if absent."""
    mask = binary_mask(mask)
    if not mask.any():
        return np.full(mask.shape, np.inf)
    return ndimage.distance_transform_edt(~mask)


def buffered_ignore(ignore: np.ndarray, radius: int) -> np.ndarray:
    checked_radius(radius)
    return distance_from(ignore) <= radius


def checked_radius(radius: int) -> None:
    if isinstance(radius, bool) or not isinstance(radius, Integral) or radius < 0:
        raise ValueError("Ignore/contour radius must be a nonnegative integer")


def contour(mask: np.ndarray) -> np.ndarray:
    """Four-neighbor inner boundary, extracted before ROI/ignore clipping."""
    mask = binary_mask(mask)
    return mask & ~ndimage.binary_erosion(mask, structure=NEIGHBORS_4, border_value=0)


def contour_support(
    shape: tuple[int, int], roi: Sequence[int], ignore: np.ndarray | None, radius: int
) -> np.ndarray:
    checked_radius(radius)
    x, y, width, height = checked_roi(roi)
    support = valid_region(shape, roi, ignore)
    rows, columns = np.indices(shape)
    edge_distance = np.minimum.reduce(
        [columns - x, x + width - 1 - columns, rows - y, y + height - 1 - rows]
    )
    support &= edge_distance > radius
    if ignore is not None:
        support &= distance_from(ignore) > radius
    return support
