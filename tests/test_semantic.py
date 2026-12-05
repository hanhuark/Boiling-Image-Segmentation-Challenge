import numpy as np
import pytest

from bis_challenge.geometry import boundary_tolerance, buffered_ignore, checked_roi, contour, contour_support, distance_from, valid_region
from bis_challenge.semantic import score_semantic


def square():
    mask = np.zeros((32, 32), dtype=bool)
    mask[10:20, 10:20] = True
    return mask


def test_identical_mask_has_unit_overlap_and_boundary_scores():
    result = score_semantic(square(), square(), roi=(0, 0, 32, 32))
    for metric in ["iou", "dice", "boundary_f", "score"]:
        assert result[metric] == pytest.approx(1)
    assert result["area_abs_error"] == 0


def test_shift_has_hand_calculated_overlap_and_area_error_zero():
    reference = square()
    predicted = np.roll(reference, 5, axis=1)
    result = score_semantic(predicted, reference, roi=(0, 0, 32, 32))
    assert result["iou"] == pytest.approx(50 / 150)
    assert result["dice"] == pytest.approx(0.5)
    assert result["area_abs_error"] == 0
    assert result["score"] < 1


@pytest.mark.parametrize("full", [False, True])
def test_identical_empty_or_full_roi_scores_one(full):
    mask = np.full((16, 16), full, dtype=bool)
    result = score_semantic(mask, mask, roi=(0, 0, 16, 16))
    assert result["score"] == 1
    assert result["boundary_f"] == 1


@pytest.mark.parametrize("reverse", [False, True])
def test_one_empty_foreground_scores_zero(reverse):
    predicted, reference = square(), np.zeros((32, 32), dtype=bool)
    if reverse:
        predicted, reference = reference, predicted
    result = score_semantic(predicted, reference, roi=(0, 0, 32, 32))
    assert result["iou"] == result["boundary_f"] == result["score"] == 0


def test_ignored_foreground_does_not_become_false_background():
    predicted, reference = square(), square()
    predicted[2:5, 2:5] = True
    ignored = np.zeros_like(reference)
    ignored[1:6, 1:6] = True
    result = score_semantic(predicted, reference, roi=(0, 0, 32, 32), ignore=ignored)
    assert result["score"] == 1
    assert result["area_abs_error"] == 0


def test_roi_excludes_unannotated_full_frame():
    reference = square()
    predicted = reference.copy()
    predicted[:5, :] = True
    result = score_semantic(predicted, reference, roi=(8, 8, 16, 16))
    assert result["score"] == 1
    assert result["reference_area_fraction"] == pytest.approx(100 / 256)


def test_fully_ignored_image_is_invalid_not_perfect():
    with pytest.raises(ValueError, match="valid pixels"):
        score_semantic(square(), square(), roi=(0, 0, 32, 32), ignore=np.ones((32, 32), bool))


def test_nonmatching_nonempty_contours_produce_zero_not_nan():
    reference = square()
    predicted = np.zeros_like(reference)
    predicted[4:7, 4:7] = True
    result = score_semantic(predicted, reference, roi=(0, 0, 32, 32))
    assert result["boundary_f"] == 0
    assert np.isfinite(result["score"])


def test_tolerance_uses_roi_not_full_frame_diagonal():
    assert boundary_tolerance((0, 0, 1024, 1024)) == 8
    assert boundary_tolerance((0, 485, 1024, 70)) == 6
    assert boundary_tolerance((0, 0, 10, 10)) == 1


@pytest.mark.parametrize("roi", [(-1, 0, 10, 10), (0, 0, 0, 5), (0, 0, 33, 32), (0.5, 0, 10, 10)])
def test_invalid_roi_rejected(roi):
    with pytest.raises(ValueError):
        valid_region((32, 32), roi)


def test_shape_mismatch_rejected():
    with pytest.raises(ValueError, match="shape"):
        score_semantic(np.zeros((16, 16), bool), square(), roi=(0, 0, 16, 16))


def test_nonbinary_arrays_rejected():
    with pytest.raises(ValueError, match="binary"):
        score_semantic(np.full((32, 32), 2), square(), roi=(0, 0, 32, 32))


@pytest.mark.parametrize("radius", [-1, float("nan"), float("inf"), True, 1.5])
def test_invalid_ignore_radius_cannot_disable_or_expand_uncertainty(radius):
    with pytest.raises(ValueError, match="radius"):
        buffered_ignore(square(), radius)
    with pytest.raises(ValueError, match="radius"):
        contour_support((32, 32), (0, 0, 32, 32), None, radius)


@pytest.mark.parametrize("shape", [(3.0, 3.0), (True, 3), None])
def test_malformed_shape_has_consistent_error(shape):
    with pytest.raises(ValueError):
        valid_region(shape, (0, 0, 2, 2))


def test_none_roi_has_consistent_error():
    with pytest.raises(ValueError):
        checked_roi(None)


def test_four_neighbor_contour_keeps_plus_center_interior():
    plus = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool)
    expected = plus.copy()
    expected[1, 1] = False
    assert np.array_equal(contour(plus), expected)


def test_distance_is_euclidean_not_manhattan_or_square_dilation():
    center = np.zeros((7, 7), bool)
    center[3, 3] = True
    distance = distance_from(center)
    assert distance[4, 4] == pytest.approx(np.sqrt(2))
    assert distance[5, 4] == pytest.approx(np.sqrt(5))
    assert not buffered_ignore(center, 1)[4, 4]
