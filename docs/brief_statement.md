# Boiling image segmentation challenge

Students develop automatic methods to identify visible bubble regions in pool-boiling and flow-boiling images across the available working fluids. BoilingBench-CV provides development data. Private testing uses unpublished acquisitions from the same facilities. Entire recordings stay within one data partition to prevent leakage between correlated frames.[^dataset]

Two tracks receive separate technical rankings. Semantic segmentation identifies all bubble foreground, including unresolved clusters. Its score averages foreground IoU and boundary F. The boundary tolerance is 0.5% of the ROI diagonal, rounded up to at least one native pixel. Instance segmentation identifies separate, resolvable bubbles. Its score uses COCO-style mask AP at ten IoU thresholds from 0.50 to 0.95, with 101 recall levels and at most 500 predictions per image. Unresolved clusters are excluded from individual-bubble scoring.[^davis][^cococode]

Pool and flow boiling each receive 50% weight. Within each mode, fluids receive equal weight, followed by equal domain weights within each fluid. Semantic metrics average frames within recordings and then recordings within domains. Instance AP combines detections across all images in each domain. Projected-area error, bubble count error, and matched size error provide supporting diagnostics.

Inference runs automatically and offline with at most one 24-GB GPU, 8 CPU cores, and 32-GB RAM. The total time limit, including startup, is (300 + 5N) seconds for N images. Approved development data and disclosed general-purpose pretrained weights are allowed. Other boiling-specific resources require shared approval. The public repository provides definitions, annotation guidance, a reference scorer, synthetic examples, and a classical baseline. Learned baseline models are suggested without claiming trained boiling performance.

The private-test result contributes 80 points, with 20 points assigned separately to explanation and defense. Ron, Mehdi, and the ASME SHTC organizers handle presentation procedures and administrative arrangements. The technical protocol is BISC-1.0, December 5, 2026.

[^dataset]: UARK-NED3. BoilingBench-CV dataset card and files. Accessed December 5, 2026. [Source](https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV).

[^davis]: Perazzi, F., et al. (2016). A Benchmark Dataset and Evaluation Methodology for Video Object Segmentation. CVPR, 724–732. [Source](https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.html).

[^cococode]: COCO API. cocoeval.py, commit 8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9. Challenge runtime uses pycocotools 2.0.11. Accessed December 5, 2026. [Source](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py).
