# Competition references and download links

The list contains every reference cited in the technical framework. PDF links identify the published paper, conference version, author manuscript, or preprint. Software and dataset references link to their source pages. Checked December 5, 2026. Some publishers or download servers may restrict automated access.

## Papers

1. Kirillov, A., et al. (2019). Panoptic Segmentation. CVPR. DOI: 10.1109/CVPR.2019.00963.

Definitions of semantic and instance segmentation.

[Article or source page](https://openaccess.thecvf.com/content_CVPR_2019/html/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.html). [Conference PDF](https://openaccess.thecvf.com/content_CVPR_2019/papers/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.pdf)

2. Taha, A. A., and Hanbury, A. (2015). Metrics for evaluating 3D medical image segmentation: analysis, selection, and tool. BMC Medical Imaging, 15, 29. DOI: 10.1186/s12880-015-0068-x.

Pixel confusion counts, Dice, and Jaccard formulas, equations 6–9.

[Article or source page](https://doi.org/10.1186/s12880-015-0068-x). [Published PDF](https://link.springer.com/content/pdf/10.1186/s12880-015-0068-x.pdf)

3. Perazzi, F., et al. (2016). A Benchmark Dataset and Evaluation Methodology for Video Object Segmentation. CVPR, 724–732.

Region and contour metrics, Section 4.1, printed page 727.

[Article or source page](https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.html). [Conference PDF](https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.pdf)

4. Lin, T.-Y., et al. (2014). Microsoft COCO: Common Objects in Context. ECCV, 740–755. DOI: 10.1007/978-3-319-10602-1_48.

Dataset and instance-segmentation background. The software reference below specifies modern AP.

[Article or source page](https://doi.org/10.1007/978-3-319-10602-1_48). [Author manuscript PDF](https://arxiv.org/pdf/1405.0312)

5. Maier-Hein, L., et al. (2024). Metrics reloaded: recommendations for image analysis validation. Nature Methods, 21, 195–212. DOI: 10.1038/s41592-023-02151-z.

Metric selection and sample hierarchy, including Extended Data Table 1. The challenge weights are separate design choices.

[Article or source page](https://doi.org/10.1038/s41592-023-02151-z). [Author-hosted published PDF](https://www.mauricioreyes.me/Publications/MaierNatureMethods2024.pdf)

6. Reinke, A., et al. (2024). Understanding metric-related pitfalls in image analysis validation. Nature Methods, 21, 182–194. DOI: 10.1038/s41592-023-02150-0.

Metric selection, aggregation, empty cases, and interpretation.

[Article or source page](https://doi.org/10.1038/s41592-023-02150-0). [Author manuscript PDF](https://arxiv.org/pdf/2302.01790v4)

7. Otsu, N. (1979). A Threshold Selection Method from Gray-Level Histograms. IEEE Transactions on Systems, Man, and Cybernetics, 9(1), 62–66. DOI: 10.1109/TSMC.1979.4310076.

Classical baseline threshold selection, equations 18–19.

[Article or source page](https://doi.org/10.1109/TSMC.1979.4310076). [University-hosted scan](https://skynet.ecn.purdue.edu/~ace/vip/A_Threshold_Selection_Method_from_Gray-Level_Histograms_otsu.pdf)

8. Chen, L.-C., et al. (2017). Rethinking Atrous Convolution for Semantic Image Segmentation. arXiv:1706.05587. DOI: 10.48550/arXiv.1706.05587.

DeepLabv3 semantic model. This is not the DeepLabv3+ paper.

[Article or source page](https://arxiv.org/abs/1706.05587). [Preprint PDF](https://arxiv.org/pdf/1706.05587)

9. Howard, A., et al. (2019). Searching for MobileNetV3. ICCV, 1314–1324. DOI: 10.1109/ICCV.2019.00140.

MobileNetV3 backbone. Torchvision documents its combination with DeepLabv3.

[Article or source page](https://arxiv.org/abs/1905.02244). [Author manuscript PDF](https://arxiv.org/pdf/1905.02244)

10. Carion, N., et al. (2025). SAM 3: Segment Anything with Concepts. arXiv:2511.16719, version 2 revised March 28, 2026. DOI: 10.48550/arXiv.2511.16719.

Optional foundation-model comparison. Use the repository for current access and license terms.

[Article or source page](https://arxiv.org/abs/2511.16719v2). [Preprint PDF](https://arxiv.org/pdf/2511.16719v2)

## Software and implementations

11. DAVIS 2017 evaluation software. metrics.py, commit ac7c43fca936f9722837b7fbd337d284ba37004b. Accessed December 5, 2026.

Boundary F implementation. Challenge contour and exclusion rules differ explicitly.

[Article or source page](https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py). [Raw source file](https://raw.githubusercontent.com/davisvideochallenge/davis2017-evaluation/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py)

12. COCO API. cocoeval.py, commit 8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9. Challenge runtime uses pycocotools 2.0.11. Accessed December 5, 2026.

Object matching, interpolated precision, 101 recall levels, and ten IoU thresholds.

[Article or source page](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py). [Raw source file](https://raw.githubusercontent.com/cocodataset/cocoapi/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py)

13. PyTorch. Torchvision 0.29 documentation for deeplabv3_mobilenet_v3_large. Accessed December 5, 2026.

Exact semantic-baseline architecture and pretrained-weight arguments.

[Article or source page](https://docs.pytorch.org/vision/0.29/models/generated/torchvision.models.segmentation.deeplabv3_mobilenet_v3_large.html)

14. Ultralytics. Instance Segmentation documentation. Accessed December 5, 2026.

YOLO instance-segmentation interface and links to applicable licenses.

[Article or source page](https://docs.ultralytics.com/tasks/segment/)

15. Meta. Official SAM 3 repository and model license. Accessed December 5, 2026.

Model code, checkpoints, access requirements, and license.

[Article or source page](https://github.com/facebookresearch/sam3)

## Development data

16. UARK-NED3. BoilingBench-CV dataset card and files. Accessed December 5, 2026.

Development-data source, file contents, and attribution.

[Article or source page](https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV)

17. BoilingBench-CV. Zenodo record 22264378. DOI: 10.5281/zenodo.22264378.

Dataset archival identifier supplied with BoilingBench-CV. The DOI page was not retrievable in the December 5 source check. The identifier is cross-linked by the Hugging Face card.

[Article or source page](https://doi.org/10.5281/zenodo.22264378)
