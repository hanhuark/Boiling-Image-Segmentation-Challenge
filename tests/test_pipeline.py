import json

import pytest

from bis_challenge.demo import make_demo
from bis_challenge.baseline import predict
from bis_challenge.evaluation import score_bundle
from bis_challenge.interchange import load_input_manifest


def test_synthetic_end_to_end_both_tracks_and_ignored_cluster(tmp_path):
    source, output = tmp_path / "demo", tmp_path / "predicted"
    make_demo(source)
    inputs = load_input_manifest(source / "inputs" / "inputs.json")
    assert all(set(row) == {"id", "image", "width", "height", "roi"} for row in inputs)
    runtime = predict(source / "inputs" / "inputs.json", output)
    assert runtime["prediction_body_seconds"] >= 0
    assert "elapsed_seconds" not in runtime
    result = score_bundle(source / "reference" / "reference.json", output / "predictions.json", track="both")
    assert result["data_origin"] == "synthetic_illustration"
    assert result["semantic"]["score"] == pytest.approx(1)
    assert result["instance"]["score"] == pytest.approx(1)
    assert result["instance"]["count_mae"] == 0
    assert {row["mode"] for row in result["domains"]} == {"pool", "flow"}


def test_missing_prediction_cannot_disappear_from_average(tmp_path):
    source, output = tmp_path / "demo", tmp_path / "predicted"
    make_demo(source)
    predict(source / "inputs" / "inputs.json", output)
    path = output / "predictions.json"
    data = json.loads(path.read_text())
    data["images"].pop()
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="exactly match"):
        score_bundle(source / "reference" / "reference.json", path, track="both")


def test_demo_does_not_overwrite_user_files(tmp_path):
    source = tmp_path / "data"
    source.mkdir()
    (source / "user.txt").write_text("preserve")
    with pytest.raises(ValueError, match="empty"):
        make_demo(source)
    assert (source / "user.txt").read_text() == "preserve"


def test_predict_does_not_overwrite_previous_results(tmp_path):
    source, output = tmp_path / "demo", tmp_path / "predicted"
    make_demo(source)
    predict(source / "inputs" / "inputs.json", output)
    with pytest.raises(ValueError, match="empty"):
        predict(source / "inputs" / "inputs.json", output)


def test_inference_bundle_directory_contains_no_reference_labels(tmp_path):
    source = tmp_path / "demo"
    make_demo(source)
    assert (source / "inputs" / "inputs.json").exists()
    assert (source / "reference" / "reference.json").exists()
    assert not list((source / "inputs").rglob("*semantic*"))
    assert not list((source / "inputs").rglob("*cluster*"))
    assert not (source / "inputs" / "reference.json").exists()


@pytest.mark.parametrize("corruption", ["missing", "duplicate"])
def test_incomplete_or_duplicate_reference_objects_are_rejected(tmp_path, corruption):
    source, output = tmp_path / "demo", tmp_path / "predicted"
    make_demo(source)
    predict(source / "inputs" / "inputs.json", output)
    path = source / "reference" / "reference.json"
    data = json.loads(path.read_text())
    row = next(row for row in data["images"] if row["instances"])
    if corruption == "missing":
        row["instances"].pop()
    else:
        row["instances"].append(row["instances"][0])
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="coverage|duplicate"):
        score_bundle(path, output / "predictions.json", track="both")


def test_cli_default_output_does_not_expose_per_image_reference_diagnostics(tmp_path):
    from bis_challenge.cli import main
    source, output, score = tmp_path / "demo", tmp_path / "predicted", tmp_path / "summary.json"
    make_demo(source)
    predict(source / "inputs" / "inputs.json", output)
    assert main(["score", "--reference", str(source / "reference" / "reference.json"),
                 "--predictions", str(output / "predictions.json"), "--output", str(score)]) == 0
    result = json.loads(score.read_text())
    assert not {"semantic_images", "instance_images", "domains"} & set(result)
    assert result["instance"]["score"] == 1
