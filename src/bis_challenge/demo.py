"""Synthetic interchange fixtures. No experimental images or physical claims."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .interchange import save_mask, write_json


def empty_output(path: Path) -> Path:
    path = Path(path)
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError("Output directory must be new or empty; existing files are preserved")
    path.mkdir(parents=True, exist_ok=True)
    return path


def _ellipse(box: tuple[int, int, int, int]) -> np.ndarray:
    image = Image.new("L", (128, 96))
    ImageDraw.Draw(image).ellipse(box, fill=255)
    return np.asarray(image) > 0


def make_demo(output: Path) -> None:
    output = empty_output(output)
    input_root, reference_root = output / "inputs", output / "reference"
    input_root.mkdir()
    reference_root.mkdir()
    inputs, references = [], []
    domains = [("pool", "water", "pool-water"), ("pool", "HFE", "pool-HFE"), ("flow", "PF", "flow-PF")]
    for domain_index, (mode, fluid, domain) in enumerate(domains):
        for group in range(2):
            for frame in range(2):
                image_id = f"example_{len(inputs):04d}"
                masks = [] if frame == 0 else [_ellipse((18 + group, 18, 34 + group, 34)), _ellipse((90, 60 - domain_index, 104, 74 - domain_index))]
                cluster = np.zeros((96, 128), bool) if frame == 0 else _ellipse((49, 45, 73, 57))
                foreground = cluster.copy()
                for mask in masks:
                    foreground |= mask
                pixels = np.full((96, 128), 12, np.uint8)
                pixels[foreground] = 220
                image_file = f"images/{image_id}.png"
                (input_root / "images").mkdir(exist_ok=True)
                Image.fromarray(pixels).save(input_root / image_file)
                inputs.append(dict(id=image_id, image=image_file, width=128, height=96, roi=[4, 4, 120, 88]))
                foreground_file = f"labels/{image_id}_semantic.png"
                cluster_file = f"labels/{image_id}_cluster.png"
                save_mask(reference_root / foreground_file, foreground)
                save_mask(reference_root / cluster_file, cluster)
                instance_files = []
                for number, mask in enumerate(masks):
                    filename = f"labels/{image_id}_object_{number:03d}.png"
                    save_mask(reference_root / filename, mask)
                    instance_files.append(filename)
                references.append(dict(id=image_id, width=128, height=96, roi=[4, 4, 120, 88],
                    mode=mode, fluid=fluid, domain=domain, group=f"illustrative-group-{group}",
                    semantic=foreground_file, cluster_ignore=cluster_file, instances=instance_files))
    write_json(input_root / "inputs.json", dict(schema_version="1.0", images=inputs))
    write_json(reference_root / "reference.json", dict(schema_version="1.0", data_origin="synthetic_illustration", images=references))
