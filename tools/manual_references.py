"""Verified bibliographic records and reader download links, December 5, 2026."""

REFERENCE_DATA = {
    "terms": dict(
        citation="Kirillov, A., et al. (2019). Panoptic Segmentation. CVPR. DOI: 10.1109/CVPR.2019.00963.",
        url="https://openaccess.thecvf.com/content_CVPR_2019/html/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.html",
        download="https://openaccess.thecvf.com/content_CVPR_2019/papers/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.pdf",
        label="Conference PDF", kind="Paper", purpose="Definitions of semantic and instance segmentation."),
    "overlap": dict(
        citation="Taha, A. A., and Hanbury, A. (2015). Metrics for evaluating 3D medical image segmentation: analysis, selection, and tool. BMC Medical Imaging, 15, 29. DOI: 10.1186/s12880-015-0068-x.",
        url="https://doi.org/10.1186/s12880-015-0068-x",
        download="https://link.springer.com/content/pdf/10.1186/s12880-015-0068-x.pdf",
        label="Published PDF", kind="Paper", purpose="Pixel confusion counts, Dice, and Jaccard formulas, equations 6–9."),
    "davis": dict(
        citation="Perazzi, F., et al. (2016). A Benchmark Dataset and Evaluation Methodology for Video Object Segmentation. CVPR, 724–732.",
        url="https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.html",
        download="https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.pdf",
        label="Conference PDF", kind="Paper", purpose="Region and contour metrics, Section 4.1, printed page 727."),
    "coco": dict(
        citation="Lin, T.-Y., et al. (2014). Microsoft COCO: Common Objects in Context. ECCV, 740–755. DOI: 10.1007/978-3-319-10602-1_48.",
        url="https://doi.org/10.1007/978-3-319-10602-1_48",
        download="https://arxiv.org/pdf/1405.0312",
        label="Author manuscript PDF", kind="Paper", purpose="Dataset and instance-segmentation background. The software reference below specifies modern AP."),
    "hierarchy": dict(
        citation="Maier-Hein, L., et al. (2024). Metrics reloaded: recommendations for image analysis validation. Nature Methods, 21, 195–212. DOI: 10.1038/s41592-023-02151-z.",
        url="https://doi.org/10.1038/s41592-023-02151-z",
        download="https://www.mauricioreyes.me/Publications/MaierNatureMethods2024.pdf",
        label="Author-hosted published PDF", kind="Paper", purpose="Metric selection and sample hierarchy, including Extended Data Table 1. The challenge weights are separate design choices."),
    "pitfalls": dict(
        citation="Reinke, A., et al. (2024). Understanding metric-related pitfalls in image analysis validation. Nature Methods, 21, 182–194. DOI: 10.1038/s41592-023-02150-0.",
        url="https://doi.org/10.1038/s41592-023-02150-0",
        download="https://arxiv.org/pdf/2302.01790v4",
        label="Author manuscript PDF", kind="Paper", purpose="Metric selection, aggregation, empty cases, and interpretation."),
    "otsu": dict(
        citation="Otsu, N. (1979). A Threshold Selection Method from Gray-Level Histograms. IEEE Transactions on Systems, Man, and Cybernetics, 9(1), 62–66. DOI: 10.1109/TSMC.1979.4310076.",
        url="https://doi.org/10.1109/TSMC.1979.4310076",
        download="https://skynet.ecn.purdue.edu/~ace/vip/A_Threshold_Selection_Method_from_Gray-Level_Histograms_otsu.pdf",
        label="University-hosted scan", kind="Paper", purpose="Classical baseline threshold selection, equations 18–19."),
    "deeplab": dict(
        citation="Chen, L.-C., et al. (2017). Rethinking Atrous Convolution for Semantic Image Segmentation. arXiv:1706.05587. DOI: 10.48550/arXiv.1706.05587.",
        url="https://arxiv.org/abs/1706.05587",
        download="https://arxiv.org/pdf/1706.05587",
        label="Preprint PDF", kind="Paper", purpose="DeepLabv3 semantic model. This is not the DeepLabv3+ paper."),
    "mobilenet": dict(
        citation="Howard, A., et al. (2019). Searching for MobileNetV3. ICCV, 1314–1324. DOI: 10.1109/ICCV.2019.00140.",
        url="https://arxiv.org/abs/1905.02244",
        download="https://arxiv.org/pdf/1905.02244",
        label="Author manuscript PDF", kind="Paper", purpose="MobileNetV3 backbone. Torchvision documents its combination with DeepLabv3."),
    "sampaper": dict(
        citation="Carion, N., et al. (2025). SAM 3: Segment Anything with Concepts. arXiv:2511.16719, version 2 revised March 28, 2026. DOI: 10.48550/arXiv.2511.16719.",
        url="https://arxiv.org/abs/2511.16719v2",
        download="https://arxiv.org/pdf/2511.16719v2",
        label="Preprint PDF", kind="Paper", purpose="Optional foundation-model comparison. Use the repository for current access and license terms."),
    "daviscode": dict(
        citation="DAVIS 2017 evaluation software. metrics.py, commit ac7c43fca936f9722837b7fbd337d284ba37004b. Accessed December 5, 2026.",
        url="https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py",
        download="https://raw.githubusercontent.com/davisvideochallenge/davis2017-evaluation/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py",
        label="Raw source file", kind="Software", purpose="Boundary F implementation. Challenge contour and exclusion rules differ explicitly."),
    "cococode": dict(
        citation="COCO API. cocoeval.py, commit 8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9. Challenge runtime uses pycocotools 2.0.11. Accessed December 5, 2026.",
        url="https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py",
        download="https://raw.githubusercontent.com/cocodataset/cocoapi/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py",
        label="Raw source file", kind="Software", purpose="Object matching, interpolated precision, 101 recall levels, and ten IoU thresholds."),
    "torchvision": dict(
        citation="PyTorch. Torchvision 0.29 documentation for deeplabv3_mobilenet_v3_large. Accessed December 5, 2026.",
        url="https://docs.pytorch.org/vision/0.29/models/generated/torchvision.models.segmentation.deeplabv3_mobilenet_v3_large.html",
        kind="Software", purpose="Exact semantic-baseline architecture and pretrained-weight arguments."),
    "yolo": dict(
        citation="Ultralytics. Instance Segmentation documentation. Accessed December 5, 2026.",
        url="https://docs.ultralytics.com/tasks/segment/", kind="Software", purpose="YOLO instance-segmentation interface and links to applicable licenses."),
    "sam": dict(
        citation="Meta. Official SAM 3 repository and model license. Accessed December 5, 2026.",
        url="https://github.com/facebookresearch/sam3", kind="Software", purpose="Model code, checkpoints, access requirements, and license."),
    "dataset": dict(
        citation="UARK-NED3. BoilingBench-CV dataset card and files. Accessed December 5, 2026.",
        url="https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV", kind="Data", purpose="Development-data source, file contents, and attribution."),
    "zenodo": dict(
        citation="BoilingBench-CV. Zenodo record 22264378. DOI: 10.5281/zenodo.22264378.",
        url="https://doi.org/10.5281/zenodo.22264378", kind="Data", purpose="Dataset archival identifier supplied with BoilingBench-CV. The DOI page was not retrievable in the December 5 source check. The identifier is cross-linked by the Hugging Face card."),
}

REFS = {key: (value["citation"], value["url"]) for key, value in REFERENCE_DATA.items()}
