import numpy as np
import pytest

from bis_challenge.instance import evaluate_instances


def mask(x=2, y=2, width=3):
    result = np.zeros((32, 32), bool)
    result[y : y + width, x : x + width] = True
    return result


def image(image_id, reference, predicted, **kwargs):
    return dict(id=image_id, reference=reference, predicted=predicted, roi=(0, 0, 32, 32), **kwargs)


def test_exact_instance_scores_one():
    result = evaluate_instances([image("a", [mask()], [(mask(), 0.8)])])
    assert result["ap"] == pytest.approx(1)
    assert result["ap50"] == pytest.approx(1)
    assert result["ap75"] == pytest.approx(1)
    assert result["images"]["a"]["count_abs_error"] == 0


def test_one_of_two_missed_objects_has_101_point_recall_limit():
    result = evaluate_instances([image("a", [mask(), mask(15)], [(mask(), 0.8)])])
    assert result["ap"] == pytest.approx(51 / 101)
    assert result["images"]["a"]["count_signed_error"] == -1


def test_high_confidence_false_positive_on_empty_image_reduces_domain_ap():
    result = evaluate_instances([
        image("empty", [], [(mask(), 0.9)]),
        image("positive", [mask()], [(mask(), 0.8)]),
    ])
    assert result["ap"] == pytest.approx(0.5)


def test_low_rank_duplicate_keeps_ap_but_exposes_count_error():
    result = evaluate_instances([image("a", [mask()], [(mask(), 0.9), (mask(), 0.8)])])
    assert result["ap"] == pytest.approx(1)
    assert result["images"]["a"]["count_abs_error"] == 1


def test_no_predictions_is_zero_not_undefined():
    result = evaluate_instances([image("a", [mask()], [])])
    assert result["ap"] == 0


def test_domain_without_reference_objects_is_invalid():
    with pytest.raises(ValueError, match="reference instances"):
        evaluate_instances([image("a", [], [])])


def test_cluster_predictions_are_ignored_and_not_counted():
    cluster = mask(20, 20, 7)
    result = evaluate_instances([image("a", [mask()], [(mask(), 0.8), (cluster, 0.95)], cluster_ignore=cluster)])
    assert result["ap"] == pytest.approx(1)
    assert result["images"]["a"]["count_abs_error"] == 0


def test_partial_overlap_with_ignore_is_clipped_not_reusable_crowd_matching():
    ignored = np.zeros((32, 32), bool)
    ignored[:, 17:] = True
    reference = mask(8, 8, 8)
    prediction = reference.copy()
    prediction[8:16, 16:28] = True
    result = evaluate_instances([image("a", [reference], [(prediction, 0.8)], cluster_ignore=ignored)])
    assert result["ap"] == pytest.approx(1)


def test_dense_scene_exceeds_default_100_detections_without_truncation():
    references = []
    for y in range(10):
        for x in range(12):
            item = np.zeros((64, 64), bool)
            item[2 + y * 5 : 4 + y * 5, 2 + x * 5 : 4 + x * 5] = True
            references.append(item)
    result = evaluate_instances([dict(id="dense", reference=references, predicted=[(m, 1.0) for m in references], roi=(0, 0, 64, 64))])
    assert result["ap"] == pytest.approx(1)
    assert result["reference_count"] == 120
    assert result["max_detections"] == 500


def test_more_than_500_predictions_is_rejected_not_silently_truncated():
    with pytest.raises(ValueError, match="500"):
        evaluate_instances([image("a", [mask()], [(mask(), 0.5)] * 501)])


@pytest.mark.parametrize("score", [float("nan"), float("inf"), -0.1, 1.1])
def test_invalid_confidences_rejected(score):
    with pytest.raises(ValueError, match="confidence"):
        evaluate_instances([image("a", [mask()], [(mask(), score)])])


def test_duplicate_image_ids_rejected():
    with pytest.raises(ValueError, match="duplicate"):
        evaluate_instances([image("a", [mask()], []), image("a", [mask()], [])])


def test_reference_empty_mask_is_invalid():
    with pytest.raises(ValueError, match="empty"):
        evaluate_instances([image("a", [np.zeros((32, 32), bool)], [])])


def test_identical_duplicate_reference_geometry_is_invalid_even_with_distinct_files():
    with pytest.raises(ValueError, match="duplicate"):
        evaluate_instances([image("a", [mask(), mask().copy()], [(mask(), 1)])])
