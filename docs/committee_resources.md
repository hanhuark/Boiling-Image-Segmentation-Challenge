# Challenge examples for the committee

This selective resource list records examples examined during planning
(December 4–5, 2026). It is not a systematic review. Historical challenge rules
are design references, not rules adopted automatically by this competition.
The normative boiling protocol is [BISC-1.0](technical_framework.md).

| Example and official source | Design question it helps the committee examine |
|---|---|
| [A02025 Medical Image Segmentation](https://www.kaggle.com/competitions/a0-2025-medical-image-segmentation/overview) | A compact student-facing example supplied by Han. Detailed evaluation content was not accessible in the source review. Dice-only evaluation remains user-reported and has not been independently verified. |
| [Cityscapes](https://www.cityscapes-dataset.com/benchmarks/) | How semantic, instance, and size-aware evaluation answer different questions. |
| [COCO evaluation code](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py) | Confidence-ranked mask AP, detection caps, duplicate objects, and explicit aggregation. |
| [DAVIS evaluation](https://github.com/davisvideochallenge/davis2017-evaluation) | Complementary region overlap and boundary agreement, including empty/void conventions. |
| [Cell Tracking Challenge](https://celltrackingchallenge.net/evaluation-methodology/) | Separate object detection, mask delineation, and temporal identity. Frame segmentation does not establish tracking quality. |
| [CoNIC 2022](https://conic-challenge.grand-challenge.org/Evaluation/) | Separate instance segmentation from quantitative composition/count estimation. Define the averaging order. |
| [KiTS23](https://kits-challenge.org/kits23/) | Complementary region/surface metrics and independent reproduction of leading methods. |
| [FLARE22](https://flare22.grand-challenge.org/) | Accuracy alongside inference resources and container-based evaluation. |
| [NeurIPS22 CellSeg metrics](https://neurips22-cellseg.grand-challenge.org/metrics/) and [rules](https://neurips22-cellseg.grand-challenge.org/rules/) | Automatic inference, hardware limits, and clear runtime accounting. |
| [Open Polymer Challenge](https://open-polymer-challenge.github.io/) | A non-vision precedent for public resources, baseline access, private evaluation, and community participation. It does not determine a boiling-image metric. |

The main choices transferred into BISC-1.0 are region plus boundary scoring for
semantic masks, a distinct instance AP track, explicit ignored regions,
balanced domain weights, reproducible inference, and engineering diagnostics.
The formulas and adaptations are stated directly in the technical framework.
Container execution, presentation procedures, and event administration require
organizer implementation. This repository provides the scoring software.
