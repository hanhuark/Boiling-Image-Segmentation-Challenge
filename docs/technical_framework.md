# Boiling image segmentation: technical framework

## 1. Physical target and technical scope

Boiling images contain projected vapor regions whose boundaries, overlap, and optical appearance change with working fluid, surface, flow condition, and imaging configuration. The challenge evaluates automatic extraction of these visible regions and resolvable bubble objects from individual pool-boiling and flow-boiling images. It does not infer hidden interfaces, three-dimensional bubble volume, heat flux, or a complete population of bubbles inside unresolved clusters.

Two tracks are scored independently. The semantic track predicts all visible bubble foreground as one class. The instance track predicts a separate mask and confidence for each resolvable bubble. Participants may develop either or both outputs; there is no combined semantic–instance rank. Distinguishing class membership from object identity follows established segmentation terminology.[^terms]

This is protocol BISC-1.0, dated December 5, 2026. It specifies technical targets, resources, annotation rules, prediction interchange, metrics, and reproducibility requirements. Ron, Mehdi, and the ASME SHTC organizers handle registration, submission routing, eligibility procedures, event scheduling, presentation arrangements, fees, awards, and financial commitments. This document makes no commitment on those administrative matters.

## 2. Development data and sealed evaluation

BoilingBench-CV is the reference development resource, including its pool-boiling images and available annotated flow-boiling material. The Hugging Face data card and Zenodo record identify the public resource; raw exports are not automatically interchangeable with the challenge masks. The challenge release must provide harmonized binary masks, per-object masks, ROI coordinates, ignore regions, acquisition groups, domain labels, source attribution, and SHA-256 checksums. Dataset and source-model licenses remain applicable.[^dataset][^zenodo]

Pool and flow boiling are both included. The canonical pool-boiling component includes water and HFE-7100; annotated flow-boiling material extends the scope. Include the working fluids with suitable annotations in the approved release; a full fluid-by-mode factorial design is not required. An imaging domain is a fixed combination of boiling mode, working fluid, facility/test section, viewing geometry, illumination, and surface/imaging configuration. A change in any declared domain-defining configuration creates a separate domain; ordinary operating-condition variation within that configuration remains within the domain. Domain assignments are fixed in the reference manifest before scoring. Differences between domains do not isolate a fluid effect when other configuration factors also differ.

The private evaluation material consists of unpublished pool- and flow-boiling acquisitions from the same facilities represented in the published data, as confirmed by the dataset owner. The holdout is therefore intended to test unseen acquisitions within known facilities and imaging domains. Performance must not be described as demonstrated transfer to new facilities, unseen fluids, or new optical systems.

A group is a complete recording or acquisition run. All frames from one recording, including crops, alternate exports, and near-duplicate derivatives, belong to one partition. Public development, private qualification, and private final partitions must have disjoint acquisition groups. Before any score is released, organizers must audit file hashes and acquisition provenance; image-level random splitting alone is insufficient. Qualification and final groups must also be distinct.

The held-out annotations are still being prepared. Their sample counts and exact composition are not claimed as finalized. The sealed reference manifest must contain both modes, every declared fluid/domain cell, at least one scored resolvable instance in each domain, and no image with more than 500 scored reference instances. It must identify each acquisition group and data origin. This is a dataset release gate, not a missing scoring rule. The present software has been verified with synthetic cases; a real-data release requires the annotation and provenance checks below.

## 3. Labels, coordinates, and valid regions

Coordinates use the original image grid: x increases to the right, y increases downward, and the upper-left pixel has coordinate (0,0). The rectangular region of interest (ROI) is [x,y,width,height], interpreted as a half-open pixel rectangle. Masks retain the full original image dimensions. Pixel areas are counts of native pixels; distances are Euclidean distances between pixel centers unless stated otherwise.

An individual bubble is a visible projected region that an annotator can trace and identify as one resolvable object. A bubble_cluster is a visible vapor region containing unresolved touching, coalesced, or overlapping structures whose individual identities cannot be assigned reliably. Both labels contribute to semantic foreground. The ignore label marks genuinely ambiguous or unusable pixels, including uncertainty that cannot be resolved by adjudication; it is excluded from semantic scoring. Solid surfaces, text, borders, and irrelevant regions are outside the ROI or explicitly ignored. Visible-liquid/background pixels within the valid ROI remain negative examples.

Let Rᵢ be the ROI pixel set, Uᵢ the semantic-uncertainty mask, and Cᵢ the unresolved-cluster mask. The semantic valid set is:

$$
V_{S,i}=R_i\setminus U_i
$$

With ROI width wᵢ and height hᵢ in native pixels, the fixed boundary tolerance is:

$$
\delta_i=\max\{1,\lceil0.005\sqrt{w_i^2+h_i^2}\rceil\}
$$

The 0.5% rule is an image-space scoring tolerance chosen for this challenge. It is not a measured annotation uncertainty or a common physical length across cameras. The instance valid set removes a Euclidean dilation of uncertainty and unresolved clusters:

$$
V_{I,i}=R_i\setminus\operatorname{dilate}_{\delta_i}(U_i\cup C_i)
$$

Dilation includes all pixels whose center-to-center distance from Uᵢ ∪ Cᵢ is at most δᵢ. Reference and predicted instance masks are clipped identically to the instance valid set. Fully removed objects are ignored; remaining disconnected fragments retain one object identity. Empty masks before clipping are invalid. An image with no valid pixels in the applicable track is invalid and must be corrected before evaluation. Unresolved clusters use this spatial exclusion, not COCO crowd matching.

## 4. Annotation and reference-quality requirements

Annotators trace only visible projected foreground, without completing occluded shapes or estimating hidden bubble identities. For a resolvable overlap, each instance records its visible silhouette; uncertain boundaries are adjudicated or masked as ignore. Bubble identities need not persist between frames because tracking is outside the target. A boundary-crossing object is represented by its visible portion and is scored after the same ROI clipping as predictions.

Each valid semantic-foreground pixel must belong to an individual-bubble mask or a bubble_cluster mask. Individual/cluster pixels must be subsets of semantic foreground outside uncertainty. Duplicate object masks, missing objects, unmarked clusters, empty original object masks, inconsistent image sizes, and mixed-group partitions fail reference QA. Distinct objects may share pixels only where the visible-image annotation convention explicitly supports an overlap; do not duplicate a whole object to represent uncertain identity.

Every held-out image receives an independent second-person check. Disagreements on object identity, cluster assignment, or boundary placement are adjudicated before labels are sealed. Flag distinct reference objects that become identical after clipping for adjudication: the scorer preserves their identities and does not automatically merge them. Keep the original annotations, adjudicated masks, reviewer record, and conversion/version log privately. Retain legitimate bubble-free frames when available; do not manufacture negatives or remove them simply because they reduce a method’s precision. Domain AP retains reference-empty images.

Publish development labels and the annotation convention consistently. Before sealing the holdout, freeze the domain/group manifest, check exact and near-duplicate leakage using provenance and visual review, inspect mask overlays, confirm both modes and all declared cells are represented, and run reference-integrity checks. Raw polygon files require a documented rasterization convention and visual inspection; this kit deliberately accepts explicit binary masks rather than silently guessing polygon semantics.

## 5. Semantic metrics

Let Mᵢᴾ and Mᵢᴳ denote the original predicted and reference semantic masks. Set Pᵢ = Mᵢᴾ ∩ Vₛ,ᵢ and Gᵢ = Mᵢᴳ ∩ Vₛ,ᵢ. True-positive, false-positive, and false-negative pixel counts are:

$$
TP_i=|P_i\cap G_i|,\quad FP_i=|P_i\setminus G_i|,\quad FN_i=|G_i\setminus P_i|
$$

Foreground intersection over union (IoU, or Jaccard index) is the overlap component. Dice is reported for comparison but is not an additional weighted component, because it is algebraically related to IoU for a single image.[^overlap]

$$
J_i=\frac{|P_i\cap G_i|}{|P_i\cup G_i|}=\frac{TP_i}{TP_i+FP_i+FN_i}
$$

$$
D_i=\frac{2TP_i}{2TP_i+FP_i+FN_i}=\frac{2J_i}{1+J_i}
$$

Boundary F adds sensitivity to interface location. Its use alongside region overlap is motivated by DAVIS; the precise contour extraction, exclusions, and 0.5% tolerance here are challenge-specific.[^davis][^daviscode]

$$
B(M)=M\setminus\operatorname{erode}_{4}(M)
$$

Here erode₄ uses the center and four axial neighbors with zero outside the image. Extract contours from the original full masks before ROI/ignore clipping. This avoids creating artificial boundaries along a clipped ROI or uncertainty region. Define the common contour support:

$$
K_i=\{x\in V_{S,i}:d(x,\partial R_i)>\delta_i,\ d(x,U_i)>\delta_i\}
$$

The ROI boundary ∂Rᵢ is the set of outermost ROI pixel centers; d(x,∂Rᵢ) is distance to the nearest ROI edge-pixel line. Distance to an empty ignore set is infinite. Restrict both original contours to this same support:

$$
B_P=B(M_i^P)\cap K_i,\qquad B_G=B(M_i^G)\cap K_i
$$

$$
p_B=\frac{\sum_{x\in B_P}{\bf1}[d(x,B_G)\le\delta_i]}{|B_P|}
$$

$$
r_B=\frac{\sum_{y\in B_G}{\bf1}[d(y,B_P)\le\delta_i]}{|B_G|}
$$

The indicator is one when its condition is true and zero otherwise. Boundary precision and recall allow many-to-one spatial tolerance matches; they are not object matches. Their harmonic mean and the image-level semantic score are:

$$
F_{B,i}=\frac{2p_Br_B}{p_B+r_B},\qquad s_{S,i}=\frac{J_i+F_{B,i}}{2}
$$

If both valid foreground masks are empty, IoU, Dice, and boundary F equal 1. If exactly one valid foreground mask is empty, all three equal 0. When both foreground masks are nonempty but neither has a contour in the common support, boundary F equals 1; when exactly one has a supported contour, it equals 0. If both contours exist but have no matches, F equals 0. These conventions make empty and fully filled cases deterministic. Foreground IoU retains the region penalty when boundary information is absent.

Projected foreground area fraction is an image-plane diagnostic, not volumetric void fraction. Superscripts P and G identify prediction and ground truth:

$$
\alpha_{A,i}^{P}=\frac{|P_i|}{|V_{S,i}|},\qquad\alpha_{A,i}^{G}=\frac{|G_i|}{|V_{S,i}|}
$$

$$
e_{\alpha,i}=\alpha_{A,i}^{P}-\alpha_{A,i}^{G}
$$

Report area-fraction mean absolute error and signed bias. Multiplication by 100 expresses these errors in percentage points. Do not convert projected area into vapor volume without an independently justified physical model.

## 6. Balanced aggregation

Evaluation gives equal total weight to pool and flow boiling, then equal weight to the represented fluids within each mode and equal weight to domains within each mode–fluid cell. This prevents the largest source dataset from determining the ranking. These weights are a challenge design choice. Correlated frames are handled explicitly for image-level metrics, consistent with recommendations to preserve sampling hierarchy.[^hierarchy][^pitfalls]

Let b be the mode containing domain d, F_b the number of represented fluids in mode b, and D_bf the number of domains for fluid f in mode b. Let G_d be the number of acquisition groups in domain d and n_dg the number of images in group g. Define:

$$
w_d=\frac1{2F_bD_{bf}},\qquad\sum_{d\in\mathcal D}w_d=1
$$

$$
\mathcal M(x)=\sum_{d\in\mathcal D}w_d\frac1{G_d}\sum_{g=1}^{G_d}\frac1{n_{dg}}\sum_{i=1}^{n_{dg}}x_{dgi}
$$

The domain set D in these sums contains all declared imaging domains. The value x_dgi is an image-level metric for image i in group g of domain d. The operator M averages images within each acquisition group, groups within each domain, and domains using w_d. The semantic technical score and area diagnostics are:

$$
A_S=\mathcal M(s_S),\quad\mathrm{MAE}_\alpha=\mathcal M(|e_\alpha|),\quad\mathrm{Bias}_\alpha=\mathcal M(e_\alpha)
$$

IoU, Dice, and boundary F are also reported using M. Both modes and all manifest-declared cells are required; a missing cell is a reference defect, not an invitation to renormalize an incomplete evaluation. This hierarchy applies to image-level metrics. Instance AP instead pools detections within each domain, as specified next.

## 7. Instance metrics

The primary instance score is mask average precision over IoU thresholds 0.50, 0.55, …, 0.95. It follows COCO-style confidence-ranked one-to-one matching and 101-point interpolated recall, with challenge-specific valid-region clipping and a 500-prediction cap. The implementation uses pycocotools 2.0.11; it does not substitute a simple mean of matched-mask IoUs.[^coco][^cococode]

After clipping to the instance valid region, denote a predicted object by P′ⱼ and a reference object by G′ₖ. Their mask IoU is:

$$
\operatorname{IoU}_{jk}=\frac{|P'_j\cap G'_k|}{|P'_j\cup G'_k|}
$$

Within each image and threshold τ, sort predictions by descending confidence and greedily match each prediction to the highest-IoU still-unmatched reference satisfying IoU ≥ τ. Each ordinary reference can match at most once. Unmatched predictions are false positives and unmatched references are false negatives. Duplicate predictions remain eligible false positives. Confidence ties preserve the submitted list order within each image; images use sorted identifier order, with stable confidence sorting in the COCO evaluator.

Pool all detections and reference instances across images in one domain. At each ranked detection position k, calculate cumulative precision and recall, where N_G is the domain’s total scored reference count:

$$
p_k=\frac{TP_k}{TP_k+FP_k},\qquad r_k=\frac{TP_k}{N_G}
$$

$$
p^*_{d,\tau}(r)=\max\big(\{p_k:r_k\ge r\}\cup\{0\}\big)
$$

$$
AP_{d,\tau}=\frac1{101}\sum_{q=0}^{100}p^*_{d,\tau}(q/100)
$$

$$
AP_d=\frac1{10}\sum_{\tau\in\{0.50,0.55,\ldots,0.95\}}AP_{d,\tau},\qquad A_I=\sum_{d\in\mathcal D}w_dAP_d
$$

In the native equation, T denotes {0.50,0.55,…,0.95}. A_I is the balanced instance technical score. AP50 and AP75 use the same domain pooling and weights at τ = 0.50 and 0.75. There is one foreground instance category and one all-size range; no COCO small/medium/large bins enter the score. The evaluator sets maxDets=500 and reads the precision tensor directly. A domain without scored reference instances is invalid; a domain with references and no retained predictions scores zero. False positives in reference-empty images remain part of that domain’s AP.

The 500-prediction limit is checked before ignore/ROI clipping. Each confidence must be finite and in [0,1]. There is no organizer-applied confidence threshold: any thresholding, duplicate suppression, or proposal selection is part of the frozen method. AP is computed per domain, not per image or acquisition group; individual objects and images may consequently have unequal influence within a domain.

For each image, nᵢᴾ and nᵢᴳ count the retained predicted and reference objects after clipping, including unmatched predictions. Counts refer to resolvable annotated objects only:

$$
e_{n,i}=n_i^P-n_i^G,\quad\mathrm{MAE}_n=\mathcal M(|e_n|),\quad\mathrm{Bias}_n=\mathcal M(e_n)
$$

A secondary size diagnostic uses equivalent projected diameter for an object of clipped mask area a pixels². Evaluate absolute diameter error only for one-to-one matches at IoU 0.50, and report matched count and reference coverage alongside it:

$$
d_{\rm eq}=2\sqrt{a/\pi},\qquad\operatorname{coverage}_{0.50}=N_{\rm matched}/N_G
$$

Let L_d be the set of those matched pairs in domain d. The matched size mean absolute error is:

$$
\mathrm{MAE}_{\rm size,d}=\frac1{|L_d|}\sum_{(j,k)\in L_d}|d_{{\rm eq},j}^P-d_{{\rm eq},k}^G|
$$

Size MAE is null when no pairs are matched. Coverage is matched_count/reference_count, available directly from the detailed report. Diameters are in native pixels; cross-camera physical-size claims require calibration. Counts, size error, coverage, area errors, Dice, AP50, and AP75 are diagnostics and do not add weights to the primary score. Matched-only size error must not be interpreted without its coverage.

## 8. Score interpretation and oral-assessment interface

Each track reports a technical score on [0,100], retaining full precision internally and rounding only for display:

$$
S_{t,\rm technical}=100A_t,\qquad t\in\{S,I\}
$$

The accepted planning interface allocates 80 points to the sealed-test result and 20 points to explanation and defense. If organizers use that allocation, the mapping is:

$$
S_{t,\rm final}=80A_t+R_t,\qquad0\le R_t\le20
$$

R_t is the separately assigned oral-assessment score in [0,20]. The scorer returns A_t and does not assign R_t or implement presentation procedures. Organizers own the oral rubric and event procedures. Technical evidence should support questions about data partitions, method choices, AI assistance, failure modes, and reproducibility. Ties in an identical technical result remain tied at the technical stage; this framework creates no unapproved administrative tie-break.

Report domain-level results privately to support audit and failure analysis; public feedback should avoid exposing holdout identities, labels, or per-image reference counts. A confidence interval, if reported, must resample acquisition groups rather than treat adjacent frames as independent. For instance AP, recompute domain AP after each group resample. The released scorer produces point estimates and does not yet implement bootstrap intervals; uncertainty estimates are not a ranking component.

## 9. Training resources and automatic inference

Training may use the approved BoilingBench-CV challenge release, augmentation of approved training images, and disclosed general-purpose pretrained weights. Other boiling-specific images, labels, synthetic boiling datasets, or task-specific pretrained weights require shared organizer approval and equivalent access before use. General-purpose pretraining must be identified by model name, version, source, license, and weight checksum. Do not use private-test images, held-out labels, or leaked derivatives to train, select models, tune prompts, or choose thresholds.

Training compute is disclosed rather than capped. Report hardware, training time, software/environment versions, random seeds, preprocessing, augmentation, split logic, optimizer and schedule, early stopping/model selection, external assets, and AI tools used. Human responsibility includes understanding and explaining the complete method and verifying generated code or analysis.

Inference is offline and fully automatic on at most one GPU with 24 GB memory, 8 CPU cores, and 32 GB system RAM. The fixed wall-clock budget for N images is:

$$
T_{\max}(N)=300+5N\quad\mathrm{s}
$$

Measure from the external inference-process launch to completion of all prediction files, including imports, model loading, preprocessing, and postprocessing. No inference-time network access, per-image human correction, ground-truth prompts, or label-derived metadata is permitted. Fixed automatic prompts or automatically generated proposals are allowed if fully specified in the method. The same resource envelope and cap apply to each independently evaluated track. Private-runner engineering and access isolation remain organizer responsibilities; the scorer does not execute untrusted code.

Resizing inside a model is allowed, but outputs must be mapped back to the original grid. ROI coordinates are public inputs; uncertainty and cluster-ignore masks are reference-only scoring information. The model receives images, dimensions, ROI, and opaque case identifiers, without reference labels or domain/group metadata. The runner must expose only the inputs directory, not its parent or the private reference directory.

## 10. Baselines and model resources

The repository includes an executable classical starter: grayscale Otsu thresholding with declared bright/dark polarity, followed by four-connected components. It retains the 500 largest components for instance output, assigns equal confidence 1, and retains the complete thresholded foreground for semantic output. This is an interpretable pipeline check, not a model validated for boiling; it cannot separate touching bubbles. Its logged prediction_body_seconds excludes process startup/import time and is not the official cold-start measurement.[^otsu]

For a learned semantic reference, use DeepLabv3 with a MobileNetV3-Large backbone as a resource-conscious recipe. Train on approved group-separated development labels and disclose all settings. Torchvision supplies this architecture; when constructing it without any pretrained downloads, both weights=None and weights_backbone=None are required. No trained checkpoint or measured boiling accuracy for this recipe is supplied here.[^deeplab][^torchvision]

For a learned instance reference, an Ultralytics segmentation model is a useful recipe if its software and weight licenses are acceptable to the team and organizers. Publish architecture/version, training settings, confidence handling, and nonmaximum suppression. A SAM 3 adaptation may be compared as an optional foundation-model approach, but it must run automatically within the same inference limits and its own access/license terms. No ground-truth boxes, clicks, or masks may be used as test-time prompts. Neither recipe is claimed to have been trained or benchmarked by this kit.[^yolo][^sam]

The original code here is MIT-licensed and the documentation is CC BY 4.0. Those licenses do not relicense BoilingBench-CV, upstream packages, or pretrained weights. All evaluated methods must cite and comply with the resources they actually use. A software license is not evidence of dataset redistribution rights.

## 11. Prediction interchange and reproducibility

The interchange uses schema_version 1.0. The participant input manifest has an images list; every entry contains exactly id, image, width, height, and roi. Paths are POSIX-style relative paths confined to the bundle. Prediction identifiers must match the expected set exactly; absent or extra cases invalidate the bundle instead of disappearing from an average.

Semantic predictions provide one binary PNG per image. Instance predictions provide a list of at most 500 objects, each with a binary PNG mask and a confidence score. All masks are full-resolution, one-channel PNGs with values {0,1} or {0,255}. An empty image still needs a semantic mask and/or an explicit empty instances list, according to the entered track. A file bundle may contain both tracks. The detailed schema and runnable examples are in docs/interchange.md and the synthetic generator.

The private reference manifest additionally records mode, fluid, domain, group, semantic mask, instance-mask paths, optional semantic_ignore and cluster_ignore masks, and explicit data_origin. Public development labels use the same annotation contract; private qualification/final references remain outside this repository. Freeze the scoring software commit, protocol version, dependency versions, and input/weight hashes for any reported evaluation. The JSON score report records protocol/software/dependency versions and data origin. See the README for runnable synthetic checks. Default reports contain aggregates; --details adds private case/domain diagnostics.

[^terms]: Kirillov, Alexander, et al. ‘Panoptic Segmentation.’ CVPR, 2019. DOI: 10.1109/CVPR.2019.00963. Semantic labels and instance identity are distinct annotation targets. [Source](https://openaccess.thecvf.com/content_CVPR_2019/html/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.html).

[^dataset]: UARK-NED3. BoilingBench-CV, public dataset and data card. Zenodo record 22264378. Accessed December 5, 2026. Use the challenge release manifest to identify exact source files and checksums. [Source](https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV).

[^zenodo]: UARK-NED3. BoilingBench-CV. Zenodo. DOI: 10.5281/zenodo.22264378. [Source](https://doi.org/10.5281/zenodo.22264378).

[^overlap]: Taha, Abdel Aziz, and Allan Hanbury. ‘Metrics for Evaluating 3D Medical Image Segmentation: Analysis, Selection, and Tool.’ BMC Medical Imaging 15 (2015): 29. DOI: 10.1186/s12880-015-0068-x. See equations 6–9 for overlap definitions. [Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC4533825/).

[^davis]: Perazzi, Federico, et al. ‘A Benchmark Dataset and Evaluation Methodology for Video Object Segmentation.’ CVPR, 2016, 724–732. Region overlap and boundary agreement motivate complementary metrics. The challenge uses its own contour, exclusion, and tolerance rules. [Source](https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.html).

[^daviscode]: DAVIS 2017 evaluation code, metrics.py, commit ac7c43fca936f9722837b7fbd337d284ba37004b. Accessed December 5, 2026. This challenge independently implements a four-neighbor contour and Euclidean exclusion band, rather than reproducing DAVIS void preprocessing. [Source](https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py).

[^hierarchy]: Maier-Hein, Lena, et al. ‘Metrics Reloaded: Recommendations for Image Analysis Validation.’ Nature Methods 21 (2024): 195–212. DOI: 10.1038/s41592-023-02151-z. Hierarchical evaluation is relevant to correlated frames; the equal mode/fluid/domain weights here are competition design choices. [Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC11182665/).

[^pitfalls]: Reinke, Annika, et al. ‘Understanding Metric-Related Pitfalls in Image Analysis Validation.’ Nature Methods 21 (2024): 182–194. DOI: 10.1038/s41592-023-02150-0. Diagnostics and aggregation must preserve the intended target and sampling structure. [Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC11181963/).

[^coco]: Lin, Tsung-Yi, et al. ‘Microsoft COCO: Common Objects in Context.’ ECCV, 2014, 740–755. DOI: 10.1007/978-3-319-10602-1_48. Modern AP implementation details are specified by the accompanying evaluator reference below. [Source](https://doi.org/10.1007/978-3-319-10602-1_48).

[^cococode]: COCO API, cocoeval.py, commit 8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9. Challenge runtime: pycocotools 2.0.11. Ten IoU thresholds and 101 recall samples follow COCO; maxDets=500 and explicit spatial clipping are challenge adaptations. The kit reads the precision tensor directly, avoiding summarize()’s hard-coded 100-detection primary summary. [Source](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py).

[^otsu]: Otsu, Nobuyuki. ‘A Threshold Selection Method from Gray-Level Histograms.’ IEEE Transactions on Systems, Man, and Cybernetics 9, no. 1 (1979): 62–66. DOI: 10.1109/TSMC.1979.4310076. [Source](https://doi.org/10.1109/TSMC.1979.4310076).

[^deeplab]: Chen, Liang-Chieh, et al. ‘Rethinking Atrous Convolution for Semantic Image Segmentation.’ arXiv:1706.05587, 2017. DOI: 10.48550/arXiv.1706.05587. This is DeepLabv3, not DeepLabv3+. [Source](https://arxiv.org/abs/1706.05587).

[^torchvision]: PyTorch. Torchvision 0.29, deeplabv3_mobilenet_v3_large model documentation. Accessed December 5, 2026. For initialization without a download, set both weights=None and weights_backbone=None. [Source](https://docs.pytorch.org/vision/0.29/models/generated/torchvision.models.segmentation.deeplabv3_mobilenet_v3_large.html).

[^yolo]: Ultralytics. Instance Segmentation documentation and licensing. Accessed December 5, 2026. Ultralytics software/model use is subject to its AGPL-3.0 or Enterprise terms; this repository’s MIT license does not replace them. [Source](https://docs.ultralytics.com/tasks/segment/).

[^sam]: Meta. SAM 3: Segment Anything with Concepts, official repository and custom license. Accessed December 5, 2026. Model access and use require compliance with the model’s own terms. [Source](https://github.com/facebookresearch/sam3).
