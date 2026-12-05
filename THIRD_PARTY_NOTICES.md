# Reference behavior and third-party resources

Original challenge code and synthetic fixtures use the MIT license. Dependencies
are installed separately and retain their licenses. No paper, dataset, learned
checkpoint, or third-party source tree is redistributed here.

- COCO-style ordinary-object matching and 101-point AP are supplied by
  `pycocotools==2.0.11` ([distribution](https://pypi.org/project/pycocotools/2.0.11/),
  [maintained source](https://github.com/ppwwyyxx/cocoapi)). The upstream
  [COCO API](https://github.com/cocodataset/cocoapi/tree/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9)
  and its [license](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/license.txt)
  identify the reference lineage. The challenge changes the cap to 500, clips
  explicit spatial ignores, pools within domain, and extracts the correct
  precision tensor slice instead of calling the default `summarize()`.
- Region/contour evaluation is inspired by
  [DAVIS](https://github.com/davisvideochallenge/davis2017-evaluation/tree/ac7c43fca936f9722837b7fbd337d284ba37004b).
  Its BSD-3-Clause source is not copied into this repository. This independently
  written implementation specifies a four-neighbor inner contour, an ROI-based
  tolerance and explicit exclusion bands; it is not a byte-identical DAVIS scorer.
- NumPy, SciPy and Pillow supply array, geometry and image-I/O operations.
  Tests use pytest. Their distribution notices remain with those packages.
- BoilingBench-CV and its upstream sources retain their dataset terms. The MIT
  code license does not relicense them. See the dataset card and rights manifest.
- Optional learned-model resources (torchvision, Ultralytics, SAM3) have separate
  code/checkpoint terms. No compatibility or redistribution rights are implied
  by mentioning an architecture or citing its paper.
