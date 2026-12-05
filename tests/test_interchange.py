import json

import numpy as np
import pytest
from PIL import Image

from bis_challenge.interchange import load_input_manifest, load_mask, load_reference_manifest, safe_path


@pytest.mark.parametrize("path", ["../secret.png", "/absolute.png", "C:\\secret.png", "folder\\mask.png", "https://example.com/mask.png", "", "CON.png", "masks/NUL.png", "COM1.png", "masks/a.png "])
def test_mask_paths_cannot_escape_or_use_host_specific_syntax(tmp_path, path):
    with pytest.raises(ValueError):
        safe_path(tmp_path, path)


def test_valid_nested_relative_path(tmp_path):
    assert safe_path(tmp_path, "masks/a.png") == tmp_path / "masks" / "a.png"


def test_8bit_binary_png_and_boolean_png_have_equivalent_masks(tmp_path):
    expected = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    for scale in [1, 255]:
        path = tmp_path / f"m{scale}.png"
        Image.fromarray(expected * scale).save(path)
        assert np.array_equal(load_mask(path, (2, 2)), expected.astype(bool))


def test_nonbinary_mask_rejected(tmp_path):
    path = tmp_path / "bad.png"
    Image.fromarray(np.array([[0, 127], [255, 0]], np.uint8)).save(path)
    with pytest.raises(ValueError, match="binary"):
        load_mask(path, (2, 2))


def test_dimension_mismatch_rejected_before_loading_pixels(tmp_path):
    path = tmp_path / "mask.png"
    Image.fromarray(np.zeros((8, 8), np.uint8)).save(path)
    with pytest.raises(ValueError, match="dimensions"):
        load_mask(path, (2, 2))


def test_input_manifest_rejects_accidental_ground_truth_disclosure(tmp_path):
    path = tmp_path / "input.json"
    image = dict(id="a", image="a.png", width=32, height=32, roi=[0, 0, 32, 32], semantic="secret.png")
    path.write_text(json.dumps(dict(schema_version="1.0", images=[image])))
    with pytest.raises(ValueError, match="unexpected"):
        load_input_manifest(path)


def test_input_manifest_validates_roi_and_unique_ids(tmp_path):
    path = tmp_path / "input.json"
    image = dict(id="a", image="a.png", width=32, height=32, roi=[0, 0, 32, 32])
    path.write_text(json.dumps(dict(schema_version="1.0", images=[image, image])))
    with pytest.raises(ValueError, match="duplicate"):
        load_input_manifest(path)


def test_reference_rejects_non_string_object_path_with_clear_error(tmp_path):
    path = tmp_path / "reference.json"
    row = dict(id="a", width=16, height=16, roi=[0, 0, 16, 16],
               mode="pool", fluid="water", domain="a", group="a", semantic="a.png", instances=[{}])
    path.write_text(json.dumps(dict(schema_version="1.0", data_origin="synthetic_illustration", images=[row])))
    with pytest.raises(ValueError, match="relative paths"):
        load_reference_manifest(path)
