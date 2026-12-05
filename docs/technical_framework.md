# Boiling image segmentation: technical framework

## 1. Competition purpose and tracks

The challenge evaluates automatic measurements of visible bubble regions in pool-boiling and flow-boiling images. Working fluid, surface structure, flow conditions, and camera arrangement can change the appearance of these regions. Students develop methods that identify bubble pixels and, where boundaries are distinguishable, individual bubbles.

The semantic segmentation track labels all visible bubble pixels as one foreground class. It includes clusters whose individual bubbles cannot be distinguished. The instance segmentation track assigns a separate mask and confidence score to each identifiable bubble. Teams can enter either or both tracks, with separate technical rankings. These definitions follow the distinction between pixel classification and individual-object segmentation.[^terms]

The measurements are two-dimensional projections. The challenge does not estimate hidden bubble populations, three-dimensional vapor volume, or heat flux from the masks.

This document defines the technical rules for BISC-1.0, dated December 5, 2026. Ron, Mehdi, and the ASME SHTC organizers handle registration, submission procedures, presentations, scheduling, fees, awards, and funding.

## 2. Development and private test data

BoilingBench-CV provides the development data. Its published material includes annotated pool-boiling and flow-boiling images. The canonical pool-boiling data include water and HFE-7100. The approved competition release includes the working fluids with suitable annotations. Each fluid can appear in either or both boiling modes.[^dataset][^zenodo]

The competition release uses consistent masks and metadata across the source datasets. It includes a foreground mask, individual-bubble masks, the region of interest, and any excluded pixels for each image. Its file list identifies the source, recording, imaging domain, and SHA-256 checksum. A checksum identifies a file by its contents. Original dataset licenses and attribution requirements continue to apply.

An imaging domain groups images with the same boiling mode, fluid, facility or test section, surface configuration, camera view, and illumination. A change in one of these configurations creates a separate domain. Ordinary variation in operating conditions can remain within a domain. Differences between domains can reflect several changes at once and therefore do not isolate the effect of fluid alone.

Private testing uses unpublished acquisitions from the same facilities as the published datasets. The intended assessment is performance on unseen acquisitions within the declared imaging domains. It provides no direct test of transfer to a new facility or optical system.

A recording is the unit used to separate development and test data. All frames, crops, and alternate exports from one recording stay in one partition. Development, qualification, and final-test recordings are distinct. Organizers check recording provenance, file hashes, and visually similar images to identify leakage across partitions. Randomly separating adjacent frames is insufficient.

The private annotations are being prepared. Before evaluation, each declared domain needs reference images and at least one individual bubble retained after exclusions. Both pool and flow boiling are represented. Each evaluated image contains at most 500 retained reference bubbles. The final file list documents the image counts, domains, recordings, and data origins. Annotation checks and testing on real boiling images remain part of preparation.

## 3. Annotation labels and image coordinates

Annotators trace visible bubble regions on the original image grid. An individual bubble has a visible boundary that can be assigned to one object. A cluster contains visible vapor whose individual bubble identities are unclear. The label bubble_cluster identifies these regions. Both individual bubbles and clusters contribute to semantic foreground. Ambiguous or unusable pixels receive an ignore label.

Annotations describe visible portions only. They do not complete occluded shapes. A bubble crossing the image or ROI boundary retains its visible portion. Separate identities between frames are unnecessary because this round evaluates segmentation, without tracking. Distinct objects share labeled pixels only where the visible-image annotation convention supports an overlap.

Image coordinates start at the upper-left pixel, (0,0). The x coordinate increases to the right and y increases downward. The region of interest, or ROI, is [x,y,width,height]. It includes columns x through x + width − 1 and rows y through y + height − 1. Masks retain the original image dimensions. Areas are measured in pixels squared and distances in native pixels.

Solid surfaces, image borders, text, and irrelevant areas lie outside the ROI or receive an ignore label. Liquid and other background pixels within the evaluation region remain negative examples.

Each held-out image receives an independent second-person review of its annotations. Reviewers resolve missing bubbles, uncertain identities, cluster assignments, and boundary disagreements before the private labels are finalized. Every foreground pixel outside the ignore region belongs to an individual-bubble mask or a cluster mask. Those masks lie within semantic foreground. Duplicate and empty object masks are invalid.

Reference checks include image dimensions, ROI bounds, mask overlays, recording assignments, and consistent conversion of polygons to pixels. Objects that become identical after exclusions receive additional review. The scorer retains their separate identities. Organizers keep original annotations, review decisions, and conversion details privately. Legitimate bubble-free frames remain in the data when available.

## 4. Pixels included in evaluation

Let $R_{i}$ be the ROI, $U_{i}$ the ignored pixels, and $C_{i}$ the unresolved-cluster pixels for image i. These are sets of pixel locations within the native image grid Ωᵢ. The symbol ∩ denotes their intersection, and ∪ denotes their union. A superscript c denotes the complement, meaning pixels in Ωᵢ outside the indicated set. Vertical bars count elements of a set or give the absolute value of a scalar. Semantic evaluation uses ROI pixels outside the ignore region:

$$
V_{S,i}=R_i\cap U_i^{\mathrm c}
$$

The boundary tolerance is 0.5% of the ROI diagonal, rounded upward to an integer and limited to a minimum of one pixel. The ROI width and height are $w_{i}$ and $h_{i}$:

$$
\delta_i=\max\{1,\lceil0.005\sqrt{w_i^2+h_i^2}\rceil\}
$$

The ceiling brackets round the value upward. This tolerance is a competition choice in image coordinates. It represents neither a measured annotation uncertainty nor a common physical distance across cameras.

Instance evaluation excludes ignored pixels and unresolved clusters, together with a surrounding band of width δᵢ. The dilation operator adds pixels within Euclidean distance δᵢ of either region. The remaining evaluation pixels are:

$$
V_{I,i}=R_i\cap[\operatorname{dilate}_{\delta_i}(U_i\cup C_i)]^{\mathrm c}
$$

The same exclusions are applied to predicted and reference instance masks. A fully excluded object is ignored. If an object is split into several pieces by an exclusion, the pieces retain one identity. An instance mask that is already empty before exclusions is invalid. Images with no evaluation pixels require correction before scoring. Cluster exclusions use this spatial rule, without COCO crowd matching.

## 5. Semantic segmentation score

Let Mᵢᴾ and Mᵢᴳ be the original predicted and reference foreground masks. $P_{i}$ and $G_{i}$ contain their foreground pixels within the semantic evaluation region. True positives are pixels labeled as foreground in both masks. False positives are predicted foreground pixels absent from the reference. False negatives are reference foreground pixels missed by the prediction:

$$
TP_i=|P_i\cap G_i|,\quad FP_i=|P_i\cap G_i^{\mathrm c}|,\quad FN_i=|G_i\cap P_i^{\mathrm c}|
$$

Foreground intersection over union, or IoU, measures overlap. It is also called the Jaccard index. Dice measures the same overlap through a different normalization. Dice is reported as a diagnostic, while IoU contributes to the competition score.[^overlap]

$$
J_i=\frac{|P_i\cap G_i|}{|P_i\cup G_i|}=\frac{TP_i}{TP_i+FP_i+FN_i}
$$

$$
D_i=\frac{2TP_i}{2TP_i+FP_i+FN_i}=\frac{2J_i}{1+J_i}
$$

The Dice–IoU relation applies to an individual image. It does not guarantee identical rankings after separate averages across images.

Boundary F measures how closely the predicted interface follows the reference. Combining region overlap with boundary agreement follows the motivation of DAVIS. The public DAVIS 2017 evaluator uses tolerance-based contour matching. The contour extraction, excluded regions, and 0.5% ROI tolerance below are specific to this challenge.[^davis][^daviscode]

For a binary mask M, its inner contour contains foreground pixels removed by four-neighbor erosion:

$$
B(M)=M\cap[\operatorname{erode}_{4}(M)]^{\mathrm c}
$$

The erosion checks the four axial neighbors and treats pixels outside the image as zero. Extract contours from the original masks before excluding ROI or ignored pixels. This avoids adding artificial contours along the edges of excluded regions.

Boundary scoring also excludes contour pixels near the ROI edge or ignored pixels. Let d(x,A) be the Euclidean distance from pixel x to the nearest pixel in set A. Distance to an empty set is infinite. The ROI boundary ∂Rᵢ consists of its outermost rows and columns of pixel centers. The set $K_{i}$ contains eligible contour locations:

$$
K_i=\{x\in V_{S,i}:d(x,\partial R_i)>\delta_i,\ d(x,U_i)>\delta_i\}
$$

The predicted and reference contours are restricted to these locations:

$$
B_P=B(M_i^P)\cap K_i,\qquad B_G=B(M_i^G)\cap K_i
$$

Boundary precision is the fraction of predicted contour pixels within δᵢ of a reference contour pixel. Boundary recall is the corresponding fraction of reference contour pixels near a prediction. For nonempty contour sets:

$$
p_B=\frac{\sum_{x\in B_P}{\bf1}[d(x,B_G)\le\delta_i]}{|B_P|}
$$

$$
r_B=\frac{\sum_{y\in B_G}{\bf1}[d(y,B_P)\le\delta_i]}{|B_G|}
$$

The indicator is 1 when the condition is true and 0 otherwise. Several contour pixels can match the same nearby pixel. These are spatial tolerance matches, without individual-object assignment. Boundary F is the harmonic mean of precision and recall. Each image receives the average of IoU and boundary F:

$$
F_{B,i}=\frac{2p_Br_B}{p_B+r_B},\qquad s_{S,i}=\frac{J_i+F_{B,i}}{2}
$$

Empty masks use explicit conventions. If both foreground masks are empty within the evaluation region, IoU, Dice, and boundary F equal 1. If only one is empty, all three equal 0. For two nonempty foreground masks, boundary F equals 1 if neither contour has eligible pixels. It equals 0 if only one contour has eligible pixels, or if two eligible contours have no matches. In the empty cases, precision and recall receive the same value as boundary F. IoU continues to measure region disagreement when no contour is eligible.

Projected bubble area fraction is the fraction of evaluation pixels occupied by foreground. Superscripts P and G identify prediction and reference:

$$
\alpha_{A,i}^{P}=\frac{|P_i|}{|V_{S,i}|},\qquad\alpha_{A,i}^{G}=\frac{|G_i|}{|V_{S,i}|}
$$

$$
e_{\alpha,i}=\alpha_{A,i}^{P}-\alpha_{A,i}^{G}
$$

The signed error is positive for overprediction and negative for underprediction. Its mean absolute value measures error magnitude. Multiplication by 100 expresses area-fraction errors in percentage points. Projected area fraction is distinct from three-dimensional vapor volume fraction.

## 6. Combining results across fluids and recordings

Pool and flow boiling each receive 50% of the score. Within each mode, the represented fluids receive equal weight. Within each fluid, the imaging domains receive equal weight. This prevents a larger source dataset from dominating the ranking. The weights are competition choices. Published validation guidance supports accounting for correlated samples and the sampling hierarchy.[^hierarchy][^pitfalls]

For a domain d in mode b and fluid f, $F_{b}$ is the number of represented fluids in mode b. $D_{bf}$ is the number of domains for that fluid and mode. The domain weight is:

$$
w_d=\frac1{2F_bD_{bf}},\qquad\sum_{d\in\mathcal D}w_d=1
$$

Image-level metrics first average images within a recording, then recordings within a domain. Let $G_{d}$ be the number of recordings in domain d, $n_{dg}$ the number of images in recording g, and $x_{dgi}$ an image-level metric. The domain set D contains all declared imaging domains. The complete averaging operation is:

$$
\mathcal M(x)=\sum_{d\in\mathcal D}w_d\frac1{G_d}\sum_{g=1}^{G_d}\frac1{n_{dg}}\sum_{i=1}^{n_{dg}}x_{dgi}
$$

The semantic track score, area-fraction mean absolute error, and signed bias follow:

$$
A_S=\mathcal M(s_S),\quad\mathrm{MAE}_\alpha=\mathcal M(|e_\alpha|),\quad\mathrm{Bias}_\alpha=\mathcal M(e_\alpha)
$$

The same averaging operation applies to IoU, Dice, boundary F, and count errors. Every declared domain is included. Missing domains indicate an incomplete test dataset. Instance AP follows a different operation within a domain, described next.

## 7. Instance segmentation score and diagnostics

The instance track uses mask average precision, or AP, at ten IoU thresholds from 0.50 to 0.95 in steps of 0.05. The COCO evaluator supplies confidence-ranked, one-to-one object matching and precision at 101 recall levels. This challenge increases the prediction limit to 500 objects per image and applies the exclusions defined in Section 4.[^coco][^cococode]

After exclusions, P′ⱼ is a predicted bubble mask and G′ₖ is a reference bubble mask. Their overlap is:

$$
\operatorname{IoU}_{jk}=\frac{|P'_j\cap G'_k|}{|P'_j\cup G'_k|}
$$

At each IoU threshold τ, predictions in one image are processed from highest to lowest confidence. Each prediction matches the available reference with the highest IoU at or above τ. A reference matches at most once. Unmatched predictions are false positives, and unmatched references are false negatives. Duplicate predictions can therefore reduce precision. Equal-confidence predictions retain their submitted order within an image. The evaluator processes image identifiers in sorted order and uses stable confidence sorting.

For each domain, combine detections from all its images into one confidence ranking. At detection position k, $TP_{k}$ and $FP_{k}$ are cumulative object counts, and $N_{G}$ is the total number of retained reference bubbles in that domain. Precision and recall are:

$$
p_k=\frac{TP_k}{TP_k+FP_k},\qquad r_k=\frac{TP_k}{N_G}
$$

Interpolated precision at recall r is the highest precision attained at any recall at least r. It is zero if that recall is never reached:

$$
p^*_{d,\tau}(r)=\max\big(\{p_k:r_k\ge r\}\cup\{0\}\big)
$$

AP at one IoU threshold averages interpolated precision at recall levels 0, 0.01, …, 1:

$$
AP_{d,\tau}=\frac1{101}\sum_{q=0}^{100}p^*_{d,\tau}(q/100)
$$

Average the ten threshold-specific AP values to obtain domain AP. Then combine domain AP values with the weights in Section 6:

$$
AP_d=\frac1{10}\sum_{\tau\in\{0.50,0.55,\ldots,0.95\}}AP_{d,\tau},\qquad A_I=\sum_{d\in\mathcal D}w_dAP_d
$$

T denotes the ten IoU thresholds. $A_{I}$ is the instance track score. AP50 and AP75 report the same calculation at IoU 0.50 and 0.75. All bubble sizes form one category for the main score. The scorer uses pycocotools 2.0.11 and extracts precision for maxDets=500 directly from the evaluator. COCO’s default primary summary uses 100 detections and is not used here.

A domain with reference bubbles and no retained predictions scores zero. A domain with no retained reference bubbles is invalid for AP. Predictions in a bubble-free image remain possible false positives in its domain. The 500-proposal limit is checked before exclusions. Every confidence is a finite number in [0,1]. Teams select any confidence cutoff and duplicate suppression as part of their method. The scorer adds no such cutoff.

AP combines detections within each domain. It is not the average of AP values for individual images or recordings. Consequently, images and objects can have unequal influence within a domain.

Count errors describe the number of identifiable bubbles. After exclusions, nᵢᴾ counts all retained predictions, including unmatched ones, and nᵢᴳ counts retained reference bubbles:

$$
e_{n,i}=n_i^P-n_i^G,\quad\mathrm{MAE}_n=\mathcal M(|e_n|),\quad\mathrm{Bias}_n=\mathcal M(e_n)
$$

Equivalent projected diameter is the diameter of a circle with the same clipped mask area a. For pairs matched at IoU 0.50, also report the matched fraction of reference bubbles:

$$
d_{\rm eq}=2\sqrt{a/\pi},\qquad\operatorname{coverage}_{0.50}=N_{\rm matched}/N_G
$$

Let $L_{d}$ contain those matched pairs in domain d. The mean absolute diameter error is:

$$
\mathrm{MAE}_{\rm size,d}=\frac1{|L_d|}\sum_{(j,k)\in L_d}|d_{{\rm eq},j}^P-d_{{\rm eq},k}^G|
$$

Diameters and their errors are in native pixels. Physical size comparisons across cameras require calibration. Size MAE is undefined when no pairs match and is reported as null. It is interpreted alongside the matched fraction, since missed bubbles contribute no matched size error. The detailed report provides matched_count and reference_count for calculating that fraction.

Area error, count error, size error, matched fraction, Dice, AP50, and AP75 are supporting diagnostics. They do not add further terms to the primary track scores.

## 8. Technical scores and presentation assessment

Each primary track score $A_{t}$ lies between 0 and 1. Its technical percentage is:

$$
S_{t,\rm technical}=100A_t,\qquad t\in\{S,I\}
$$

The accepted plan assigns 80 points to the private-test result and 20 to explanation and defense. The corresponding total is:

$$
S_{t,\rm final}=80A_t+R_t,\qquad0\le R_t\le20
$$

$R_{t}$ is the separately assigned presentation score from 0 to 20. The scorer returns $A_{t}$. Ron, Mehdi, and the organizers define the presentation rubric and procedures. Technical questions can address data separation, method choices, AI assistance, reproducibility, and failure cases. Identical technical results remain tied at that stage. Scores retain full precision for comparison and are rounded only for display.

Detailed test reports stay private because they contain case identifiers and reference measurements. Public feedback uses reviewed summary results. The current scorer provides scores without confidence intervals. If organizers add confidence intervals, they resample complete recordings and recompute the relevant scores. This accounts for correlations among frames from one recording. Confidence intervals do not affect ranking.

## 9. Training data and inference limits

Training can use the approved BoilingBench-CV competition release, augmentations of those images, and disclosed general-purpose pretrained weights. Other boiling-specific images, labels, synthetic datasets, or pretrained weights require shared organizer approval and equivalent access for all teams. Disclosures identify each pretrained model, version, source, license, and weight checksum. Private test images and labels are excluded from training, model selection, prompt tuning, and threshold selection.

Training compute has no fixed cap. Teams report hardware, training time, software versions, seeds, data splits, preprocessing, augmentation, and model selection. The report also gives the optimizer, learning-rate schedule, external resources, and AI assistance. Students retain responsibility for checking and explaining their method.

Inference runs automatically and offline with at most one 24-GB GPU, 8 CPU cores, and 32-GB system RAM. For N images, the total allowed time is:

$$
T_{\max}(N)=(300+5N)\,\mathrm{s}
$$

N is the number of images. Timing starts when the inference process launches and ends when all output files are written. It includes imports, model loading, preprocessing, and postprocessing. The same limits apply separately to each track.

Inference uses no network access, per-image human correction, or reference-derived prompts. A fixed prompt or automatic prompt-generation method is allowed when fully specified. Resized model outputs are mapped back to the original grid. The supplied inputs contain images, dimensions, ROI coordinates, and case identifiers. Reference labels, excluded regions, domains, and recording metadata remain hidden.

Organizers provide an isolated offline environment for running methods. Only the input directory is exposed to the method. The reference labels and their parent directory remain inaccessible. The scoring software reads prediction files and does not execute or isolate student programs.

## 10. Baselines and model resources

The included classical baseline applies Otsu thresholding to a grayscale image, then identifies four-connected foreground components. Users select bright or dark foreground. The semantic output retains all thresholded foreground. The instance output retains the 500 largest components, each with confidence 1. This method demonstrates the software workflow and cannot separate touching bubbles. Its recorded prediction_body_seconds excludes process startup and is not the official timing measurement.[^otsu]

DeepLabv3 with a MobileNetV3-Large backbone is a suggested learned semantic baseline. Torchvision provides this combination. Construction without pretrained downloads uses weights=None and weights_backbone=None. Training uses the approved development data split by recording, with all settings disclosed. This package supplies no trained boiling checkpoint or measured boiling accuracy for the model.[^deeplab][^mobilenet][^torchvision]

An Ultralytics segmentation model is a suggested learned instance baseline. Its architecture, version, training settings, confidence handling, and duplicate suppression are reported. SAM 3 provides an optional foundation-model comparison. Its test-time prompts are fixed or generated automatically. Ground-truth clicks, boxes, and masks are excluded. Both approaches use the same inference limits and retain their own software and model licenses.[^yolo][^sampaper][^sam]

Original competition code is licensed under MIT and the documentation under CC BY 4.0. Third-party datasets, packages, and model weights retain their own terms. Teams cite the resources they use and check the applicable licenses.

## 11. Input files, predictions, and reproducibility

The input and output format uses schema_version 1.0. Each input image entry contains exactly id, image, width, height, and roi. Paths are relative to the supplied directory. Prediction identifiers match the complete input set. Missing or extra images invalidate the output, rather than being omitted from the average.

Semantic output contains one foreground PNG for every image. Instance output contains a list of masks and confidence scores for every image, including an empty list when no bubbles are predicted. Each mask has the full original image dimensions and binary values {0,1} or {0,255}. The same output can contain both tracks. File examples and detailed checks are in docs/interchange.md.

The reference file adds the mode, fluid, domain, recording group, foreground mask, individual masks, and optional ignore and cluster masks. It also identifies whether the data are public development, private qualification, private final, or synthetic examples. Organizers retain private reference files outside the public repository.

Reported evaluations identify the scoring commit, protocol version, dependency versions, and data and weight checksums. Default score files contain summaries. The --details option adds private per-image and per-domain measurements. The README provides runnable synthetic examples. Their scores verify software behavior only. The annotations and actual inference hardware still need checks before a real-data evaluation.

[^terms]: Kirillov, A., et al. (2019). Panoptic Segmentation. CVPR. DOI: 10.1109/CVPR.2019.00963. [Source](https://openaccess.thecvf.com/content_CVPR_2019/html/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.html).

[^dataset]: UARK-NED3. BoilingBench-CV dataset card and files. Accessed December 5, 2026. [Source](https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV).

[^zenodo]: BoilingBench-CV. Zenodo record 22264378. DOI: 10.5281/zenodo.22264378. [Source](https://doi.org/10.5281/zenodo.22264378).

[^overlap]: Taha, A. A., and Hanbury, A. (2015). Metrics for evaluating 3D medical image segmentation: analysis, selection, and tool. BMC Medical Imaging, 15, 29. DOI: 10.1186/s12880-015-0068-x. [Source](https://doi.org/10.1186/s12880-015-0068-x).

[^davis]: Perazzi, F., et al. (2016). A Benchmark Dataset and Evaluation Methodology for Video Object Segmentation. CVPR, 724–732. [Source](https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.html).

[^daviscode]: DAVIS 2017 evaluation software. metrics.py, commit ac7c43fca936f9722837b7fbd337d284ba37004b. Accessed December 5, 2026. [Source](https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py).

[^hierarchy]: Maier-Hein, L., et al. (2024). Metrics reloaded: recommendations for image analysis validation. Nature Methods, 21, 195–212. DOI: 10.1038/s41592-023-02151-z. [Source](https://doi.org/10.1038/s41592-023-02151-z).

[^pitfalls]: Reinke, A., et al. (2024). Understanding metric-related pitfalls in image analysis validation. Nature Methods, 21, 182–194. DOI: 10.1038/s41592-023-02150-0. [Source](https://doi.org/10.1038/s41592-023-02150-0).

[^coco]: Lin, T.-Y., et al. (2014). Microsoft COCO: Common Objects in Context. ECCV, 740–755. DOI: 10.1007/978-3-319-10602-1_48. [Source](https://doi.org/10.1007/978-3-319-10602-1_48).

[^cococode]: COCO API. cocoeval.py, commit 8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9. Challenge runtime uses pycocotools 2.0.11. Accessed December 5, 2026. [Source](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py).

[^otsu]: Otsu, N. (1979). A Threshold Selection Method from Gray-Level Histograms. IEEE Transactions on Systems, Man, and Cybernetics, 9(1), 62–66. DOI: 10.1109/TSMC.1979.4310076. [Source](https://doi.org/10.1109/TSMC.1979.4310076).

[^deeplab]: Chen, L.-C., et al. (2017). Rethinking Atrous Convolution for Semantic Image Segmentation. arXiv:1706.05587. DOI: 10.48550/arXiv.1706.05587. [Source](https://arxiv.org/abs/1706.05587).

[^mobilenet]: Howard, A., et al. (2019). Searching for MobileNetV3. ICCV, 1314–1324. DOI: 10.1109/ICCV.2019.00140. [Source](https://arxiv.org/abs/1905.02244).

[^torchvision]: PyTorch. Torchvision 0.29 documentation for deeplabv3_mobilenet_v3_large. Accessed December 5, 2026. [Source](https://docs.pytorch.org/vision/0.29/models/generated/torchvision.models.segmentation.deeplabv3_mobilenet_v3_large.html).

[^yolo]: Ultralytics. Instance Segmentation documentation. Accessed December 5, 2026. [Source](https://docs.ultralytics.com/tasks/segment/).

[^sampaper]: Carion, N., et al. (2025). SAM 3: Segment Anything with Concepts. arXiv:2511.16719, version 2 revised March 28, 2026. DOI: 10.48550/arXiv.2511.16719. [Source](https://arxiv.org/abs/2511.16719v2).

[^sam]: Meta. Official SAM 3 repository and model license. Accessed December 5, 2026. [Source](https://github.com/facebookresearch/sam3).
