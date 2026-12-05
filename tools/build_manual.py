"""Build public Markdown and native-equation Word manuals from one source.

Authoring dependency: python-docx 1.2.0. Scoring does not depend on this tool.
Run from any directory: python tools/build_manual.py
"""

from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from manual_equations import equations
from manual_math import equation, node, run as math_run, seq, sub

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"

REFS = {
    "dataset": ("UARK-NED3. BoilingBench-CV, public dataset and data card. Zenodo record 22264378. Accessed December 5, 2026. Use the challenge release manifest to identify exact source files and checksums.", "https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV"),
    "zenodo": ("UARK-NED3. BoilingBench-CV. Zenodo. DOI: 10.5281/zenodo.22264378.", "https://doi.org/10.5281/zenodo.22264378"),
    "terms": ("Kirillov, Alexander, et al. ‘Panoptic Segmentation.’ CVPR, 2019. DOI: 10.1109/CVPR.2019.00963. Semantic labels and instance identity are distinct annotation targets.", "https://openaccess.thecvf.com/content_CVPR_2019/html/Kirillov_Panoptic_Segmentation_CVPR_2019_paper.html"),
    "overlap": ("Taha, Abdel Aziz, and Allan Hanbury. ‘Metrics for Evaluating 3D Medical Image Segmentation: Analysis, Selection, and Tool.’ BMC Medical Imaging 15 (2015): 29. DOI: 10.1186/s12880-015-0068-x. See equations 6–9 for overlap definitions.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4533825/"),
    "davis": ("Perazzi, Federico, et al. ‘A Benchmark Dataset and Evaluation Methodology for Video Object Segmentation.’ CVPR, 2016, 724–732. Region overlap and boundary agreement motivate complementary metrics. The challenge uses its own contour, exclusion, and tolerance rules.", "https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.html"),
    "daviscode": ("DAVIS 2017 evaluation code, metrics.py, commit ac7c43fca936f9722837b7fbd337d284ba37004b. Accessed December 5, 2026. This challenge independently implements a four-neighbor contour and Euclidean exclusion band, rather than reproducing DAVIS void preprocessing.", "https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py"),
    "coco": ("Lin, Tsung-Yi, et al. ‘Microsoft COCO: Common Objects in Context.’ ECCV, 2014, 740–755. DOI: 10.1007/978-3-319-10602-1_48. Modern AP implementation details are specified by the accompanying evaluator reference below.", "https://doi.org/10.1007/978-3-319-10602-1_48"),
    "cococode": ("COCO API, cocoeval.py, commit 8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9. Challenge runtime: pycocotools 2.0.11. Ten IoU thresholds and 101 recall samples follow COCO; maxDets=500 and explicit spatial clipping are challenge adaptations. The kit reads the precision tensor directly, avoiding summarize()’s hard-coded 100-detection primary summary.", "https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py"),
    "hierarchy": ("Maier-Hein, Lena, et al. ‘Metrics Reloaded: Recommendations for Image Analysis Validation.’ Nature Methods 21 (2024): 195–212. DOI: 10.1038/s41592-023-02151-z. Hierarchical evaluation is relevant to correlated frames; the equal mode/fluid/domain weights here are competition design choices.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11182665/"),
    "pitfalls": ("Reinke, Annika, et al. ‘Understanding Metric-Related Pitfalls in Image Analysis Validation.’ Nature Methods 21 (2024): 182–194. DOI: 10.1038/s41592-023-02150-0. Diagnostics and aggregation must preserve the intended target and sampling structure.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11181963/"),
    "otsu": ("Otsu, Nobuyuki. ‘A Threshold Selection Method from Gray-Level Histograms.’ IEEE Transactions on Systems, Man, and Cybernetics 9, no. 1 (1979): 62–66. DOI: 10.1109/TSMC.1979.4310076.", "https://doi.org/10.1109/TSMC.1979.4310076"),
    "deeplab": ("Chen, Liang-Chieh, et al. ‘Rethinking Atrous Convolution for Semantic Image Segmentation.’ arXiv:1706.05587, 2017. DOI: 10.48550/arXiv.1706.05587. This is DeepLabv3, not DeepLabv3+.", "https://arxiv.org/abs/1706.05587"),
    "torchvision": ("PyTorch. Torchvision 0.29, deeplabv3_mobilenet_v3_large model documentation. Accessed December 5, 2026. For initialization without a download, set both weights=None and weights_backbone=None.", "https://docs.pytorch.org/vision/0.29/models/generated/torchvision.models.segmentation.deeplabv3_mobilenet_v3_large.html"),
    "yolo": ("Ultralytics. Instance Segmentation documentation and licensing. Accessed December 5, 2026. Ultralytics software/model use is subject to its AGPL-3.0 or Enterprise terms; this repository’s MIT license does not replace them.", "https://docs.ultralytics.com/tasks/segment/"),
    "sam": ("Meta. SAM 3: Segment Anything with Concepts, official repository and custom license. Accessed December 5, 2026. Model access and use require compliance with the model’s own terms.", "https://github.com/facebookresearch/sam3"),
}

# Blocks: heading, paragraph (with optional citations), equation, and code.
BLOCKS = []
def h(text): BLOCKS.append(("h", text))
def p(text, *refs): BLOCKS.append(("p", text, refs))
def e(key): BLOCKS.append(("e", key))
def code(text): BLOCKS.append(("code", text))

h("1. Physical target and technical scope")
p("Boiling images contain projected vapor regions whose boundaries, overlap, and optical appearance change with working fluid, surface, flow condition, and imaging configuration. The challenge evaluates automatic extraction of these visible regions and resolvable bubble objects from individual pool-boiling and flow-boiling images. It does not infer hidden interfaces, three-dimensional bubble volume, heat flux, or a complete population of bubbles inside unresolved clusters.")
p("Two tracks are scored independently. The semantic track predicts all visible bubble foreground as one class. The instance track predicts a separate mask and confidence for each resolvable bubble. Participants may develop either or both outputs; there is no combined semantic–instance rank. Distinguishing class membership from object identity follows established segmentation terminology.", "terms")
p("This is protocol BISC-1.0, dated December 5, 2026. It specifies technical targets, resources, annotation rules, prediction interchange, metrics, and reproducibility requirements. Ron, Mehdi, and the ASME SHTC organizers handle registration, submission routing, eligibility procedures, event scheduling, presentation arrangements, fees, awards, and financial commitments. This document makes no commitment on those administrative matters.")

h("2. Development data and sealed evaluation")
p("BoilingBench-CV is the reference development resource, including its pool-boiling images and available annotated flow-boiling material. The Hugging Face data card and Zenodo record identify the public resource; raw exports are not automatically interchangeable with the challenge masks. The challenge release must provide harmonized binary masks, per-object masks, ROI coordinates, ignore regions, acquisition groups, domain labels, source attribution, and SHA-256 checksums. Dataset and source-model licenses remain applicable.", "dataset", "zenodo")
p("Pool and flow boiling are both included. The canonical pool-boiling component includes water and HFE-7100; annotated flow-boiling material extends the scope. Include the working fluids with suitable annotations in the approved release; a full fluid-by-mode factorial design is not required. An imaging domain is a fixed combination of boiling mode, working fluid, facility/test section, viewing geometry, illumination, and surface/imaging configuration. A change in any declared domain-defining configuration creates a separate domain; ordinary operating-condition variation within that configuration remains within the domain. Domain assignments are fixed in the reference manifest before scoring. Differences between domains do not isolate a fluid effect when other configuration factors also differ.")
p("The private evaluation material consists of unpublished pool- and flow-boiling acquisitions from the same facilities represented in the published data, as confirmed by the dataset owner. The holdout is therefore intended to test unseen acquisitions within known facilities and imaging domains. Performance must not be described as demonstrated transfer to new facilities, unseen fluids, or new optical systems.")
p("A group is a complete recording or acquisition run. All frames from one recording, including crops, alternate exports, and near-duplicate derivatives, belong to one partition. Public development, private qualification, and private final partitions must have disjoint acquisition groups. Before any score is released, organizers must audit file hashes and acquisition provenance; image-level random splitting alone is insufficient. Qualification and final groups must also be distinct.")
p("The held-out annotations are still being prepared. Their sample counts and exact composition are not claimed as finalized. The sealed reference manifest must contain both modes, every declared fluid/domain cell, at least one scored resolvable instance in each domain, and no image with more than 500 scored reference instances. It must identify each acquisition group and data origin. This is a dataset release gate, not a missing scoring rule. The present software has been verified with synthetic cases; a real-data release requires the annotation and provenance checks below.")

h("3. Labels, coordinates, and valid regions")
p("Coordinates use the original image grid: x increases to the right, y increases downward, and the upper-left pixel has coordinate (0,0). The rectangular region of interest (ROI) is [x,y,width,height], interpreted as a half-open pixel rectangle. Masks retain the full original image dimensions. Pixel areas are counts of native pixels; distances are Euclidean distances between pixel centers unless stated otherwise.")
p("An individual bubble is a visible projected region that an annotator can trace and identify as one resolvable object. A bubble_cluster is a visible vapor region containing unresolved touching, coalesced, or overlapping structures whose individual identities cannot be assigned reliably. Both labels contribute to semantic foreground. The ignore label marks genuinely ambiguous or unusable pixels, including uncertainty that cannot be resolved by adjudication; it is excluded from semantic scoring. Solid surfaces, text, borders, and irrelevant regions are outside the ROI or explicitly ignored. Visible-liquid/background pixels within the valid ROI remain negative examples.")
p("Let Rᵢ be the ROI pixel set, Uᵢ the semantic-uncertainty mask, and Cᵢ the unresolved-cluster mask. The semantic valid set is:")
e("valid_sem")
p("With ROI width wᵢ and height hᵢ in native pixels, the fixed boundary tolerance is:")
e("tolerance")
p("The 0.5% rule is an image-space scoring tolerance chosen for this challenge. It is not a measured annotation uncertainty or a common physical length across cameras. The instance valid set removes a Euclidean dilation of uncertainty and unresolved clusters:")
e("valid_inst")
p("Dilation includes all pixels whose center-to-center distance from Uᵢ ∪ Cᵢ is at most δᵢ. Reference and predicted instance masks are clipped identically to the instance valid set. Fully removed objects are ignored; remaining disconnected fragments retain one object identity. Empty masks before clipping are invalid. An image with no valid pixels in the applicable track is invalid and must be corrected before evaluation. Unresolved clusters use this spatial exclusion, not COCO crowd matching.")

h("4. Annotation and reference-quality requirements")
p("Annotators trace only visible projected foreground, without completing occluded shapes or estimating hidden bubble identities. For a resolvable overlap, each instance records its visible silhouette; uncertain boundaries are adjudicated or masked as ignore. Bubble identities need not persist between frames because tracking is outside the target. A boundary-crossing object is represented by its visible portion and is scored after the same ROI clipping as predictions.")
p("Each valid semantic-foreground pixel must belong to an individual-bubble mask or a bubble_cluster mask. Individual/cluster pixels must be subsets of semantic foreground outside uncertainty. Duplicate object masks, missing objects, unmarked clusters, empty original object masks, inconsistent image sizes, and mixed-group partitions fail reference QA. Distinct objects may share pixels only where the visible-image annotation convention explicitly supports an overlap; do not duplicate a whole object to represent uncertain identity.")
p("Every held-out image receives an independent second-person check. Disagreements on object identity, cluster assignment, or boundary placement are adjudicated before labels are sealed. Flag distinct reference objects that become identical after clipping for adjudication: the scorer preserves their identities and does not automatically merge them. Keep the original annotations, adjudicated masks, reviewer record, and conversion/version log privately. Retain legitimate bubble-free frames when available; do not manufacture negatives or remove them simply because they reduce a method’s precision. Domain AP retains reference-empty images.")
p("Publish development labels and the annotation convention consistently. Before sealing the holdout, freeze the domain/group manifest, check exact and near-duplicate leakage using provenance and visual review, inspect mask overlays, confirm both modes and all declared cells are represented, and run reference-integrity checks. Raw polygon files require a documented rasterization convention and visual inspection; this kit deliberately accepts explicit binary masks rather than silently guessing polygon semantics.")

h("5. Semantic metrics")
p("Let Mᵢᴾ and Mᵢᴳ denote the original predicted and reference semantic masks. Set Pᵢ = Mᵢᴾ ∩ Vₛ,ᵢ and Gᵢ = Mᵢᴳ ∩ Vₛ,ᵢ. True-positive, false-positive, and false-negative pixel counts are:")
e("pixel_counts")
p("Foreground intersection over union (IoU, or Jaccard index) is the overlap component. Dice is reported for comparison but is not an additional weighted component, because it is algebraically related to IoU for a single image.", "overlap")
e("iou")
e("dice")
p("Boundary F adds sensitivity to interface location. Its use alongside region overlap is motivated by DAVIS; the precise contour extraction, exclusions, and 0.5% tolerance here are challenge-specific.", "davis", "daviscode")
e("contour")
p("Here erode₄ uses the center and four axial neighbors with zero outside the image. Extract contours from the original full masks before ROI/ignore clipping. This avoids creating artificial boundaries along a clipped ROI or uncertainty region. Define the common contour support:")
e("support")
p("The ROI boundary ∂Rᵢ is the set of outermost ROI pixel centers; d(x,∂Rᵢ) is distance to the nearest ROI edge-pixel line. Distance to an empty ignore set is infinite. Restrict both original contours to this same support:")
e("boundaries")
e("boundary_precision")
e("boundary_recall")
p("The indicator is one when its condition is true and zero otherwise. Boundary precision and recall allow many-to-one spatial tolerance matches; they are not object matches. Their harmonic mean and the image-level semantic score are:")
e("semantic_score")
p("If both valid foreground masks are empty, IoU, Dice, and boundary F equal 1. If exactly one valid foreground mask is empty, all three equal 0. When both foreground masks are nonempty but neither has a contour in the common support, boundary F equals 1; when exactly one has a supported contour, it equals 0. If both contours exist but have no matches, F equals 0. These conventions make empty and fully filled cases deterministic. Foreground IoU retains the region penalty when boundary information is absent.")
p("Projected foreground area fraction is an image-plane diagnostic, not volumetric void fraction. Superscripts P and G identify prediction and ground truth:")
e("area")
e("error")
p("Report area-fraction mean absolute error and signed bias. Multiplication by 100 expresses these errors in percentage points. Do not convert projected area into vapor volume without an independently justified physical model.")

h("6. Balanced aggregation")
p("Evaluation gives equal total weight to pool and flow boiling, then equal weight to the represented fluids within each mode and equal weight to domains within each mode–fluid cell. This prevents the largest source dataset from determining the ranking. These weights are a challenge design choice. Correlated frames are handled explicitly for image-level metrics, consistent with recommendations to preserve sampling hierarchy.", "hierarchy", "pitfalls")
p("Let b be the mode containing domain d, F_b the number of represented fluids in mode b, and D_bf the number of domains for fluid f in mode b. Let G_d be the number of acquisition groups in domain d and n_dg the number of images in group g. Define:")
e("weights")
e("hierarchy")
p("The domain set D in these sums contains all declared imaging domains. The value x_dgi is an image-level metric for image i in group g of domain d. The operator M averages images within each acquisition group, groups within each domain, and domains using w_d. The semantic technical score and area diagnostics are:")
e("semantic_aggregate")
p("IoU, Dice, and boundary F are also reported using M. Both modes and all manifest-declared cells are required; a missing cell is a reference defect, not an invitation to renormalize an incomplete evaluation. This hierarchy applies to image-level metrics. Instance AP instead pools detections within each domain, as specified next.")

h("7. Instance metrics")
p("The primary instance score is mask average precision over IoU thresholds 0.50, 0.55, …, 0.95. It follows COCO-style confidence-ranked one-to-one matching and 101-point interpolated recall, with challenge-specific valid-region clipping and a 500-prediction cap. The implementation uses pycocotools 2.0.11; it does not substitute a simple mean of matched-mask IoUs.", "coco", "cococode")
p("After clipping to the instance valid region, denote a predicted object by P′ⱼ and a reference object by G′ₖ. Their mask IoU is:")
e("instance_iou")
p("Within each image and threshold τ, sort predictions by descending confidence and greedily match each prediction to the highest-IoU still-unmatched reference satisfying IoU ≥ τ. Each ordinary reference can match at most once. Unmatched predictions are false positives and unmatched references are false negatives. Duplicate predictions remain eligible false positives. Confidence ties preserve the submitted list order within each image; images use sorted identifier order, with stable confidence sorting in the COCO evaluator.")
p("Pool all detections and reference instances across images in one domain. At each ranked detection position k, calculate cumulative precision and recall, where N_G is the domain’s total scored reference count:")
e("pr")
e("interpolated")
e("ap_tau")
e("ap_domain")
p("In the native equation, T denotes {0.50,0.55,…,0.95}. A_I is the balanced instance technical score. AP50 and AP75 use the same domain pooling and weights at τ = 0.50 and 0.75. There is one foreground instance category and one all-size range; no COCO small/medium/large bins enter the score. The evaluator sets maxDets=500 and reads the precision tensor directly. A domain without scored reference instances is invalid; a domain with references and no retained predictions scores zero. False positives in reference-empty images remain part of that domain’s AP.")
p("The 500-prediction limit is checked before ignore/ROI clipping. Each confidence must be finite and in [0,1]. There is no organizer-applied confidence threshold: any thresholding, duplicate suppression, or proposal selection is part of the frozen method. AP is computed per domain, not per image or acquisition group; individual objects and images may consequently have unequal influence within a domain.")
p("For each image, nᵢᴾ and nᵢᴳ count the retained predicted and reference objects after clipping, including unmatched predictions. Counts refer to resolvable annotated objects only:")
e("count_error")
p("A secondary size diagnostic uses equivalent projected diameter for an object of clipped mask area a pixels². Evaluate absolute diameter error only for one-to-one matches at IoU 0.50, and report matched count and reference coverage alongside it:")
e("diameter")
p("Let L_d be the set of those matched pairs in domain d. The matched size mean absolute error is:")
e("size_mae")
p("Size MAE is null when no pairs are matched. Coverage is matched_count/reference_count, available directly from the detailed report. Diameters are in native pixels; cross-camera physical-size claims require calibration. Counts, size error, coverage, area errors, Dice, AP50, and AP75 are diagnostics and do not add weights to the primary score. Matched-only size error must not be interpreted without its coverage.")

h("8. Score interpretation and oral-assessment interface")
p("Each track reports a technical score on [0,100], retaining full precision internally and rounding only for display:")
e("technical_percent")
p("The accepted planning interface allocates 80 points to the sealed-test result and 20 points to explanation and defense. If organizers use that allocation, the mapping is:")
e("integration")
p("R_t is the separately assigned oral-assessment score in [0,20]. The scorer returns A_t and does not assign R_t or implement presentation procedures. Organizers own the oral rubric and event procedures. Technical evidence should support questions about data partitions, method choices, AI assistance, failure modes, and reproducibility. Ties in an identical technical result remain tied at the technical stage; this framework creates no unapproved administrative tie-break.")
p("Report domain-level results privately to support audit and failure analysis; public feedback should avoid exposing holdout identities, labels, or per-image reference counts. A confidence interval, if reported, must resample acquisition groups rather than treat adjacent frames as independent. For instance AP, recompute domain AP after each group resample. The released scorer produces point estimates and does not yet implement bootstrap intervals; uncertainty estimates are not a ranking component.")

h("9. Training resources and automatic inference")
p("Training may use the approved BoilingBench-CV challenge release, augmentation of approved training images, and disclosed general-purpose pretrained weights. Other boiling-specific images, labels, synthetic boiling datasets, or task-specific pretrained weights require shared organizer approval and equivalent access before use. General-purpose pretraining must be identified by model name, version, source, license, and weight checksum. Do not use private-test images, held-out labels, or leaked derivatives to train, select models, tune prompts, or choose thresholds.")
p("Training compute is disclosed rather than capped. Report hardware, training time, software/environment versions, random seeds, preprocessing, augmentation, split logic, optimizer and schedule, early stopping/model selection, external assets, and AI tools used. Human responsibility includes understanding and explaining the complete method and verifying generated code or analysis.")
p("Inference is offline and fully automatic on at most one GPU with 24 GB memory, 8 CPU cores, and 32 GB system RAM. The fixed wall-clock budget for N images is:")
e("runtime")
p("Measure from the external inference-process launch to completion of all prediction files, including imports, model loading, preprocessing, and postprocessing. No inference-time network access, per-image human correction, ground-truth prompts, or label-derived metadata is permitted. Fixed automatic prompts or automatically generated proposals are allowed if fully specified in the method. The same resource envelope and cap apply to each independently evaluated track. Private-runner engineering and access isolation remain organizer responsibilities; the scorer does not execute untrusted code.")
p("Resizing inside a model is allowed, but outputs must be mapped back to the original grid. ROI coordinates are public inputs; uncertainty and cluster-ignore masks are reference-only scoring information. The model receives images, dimensions, ROI, and opaque case identifiers, without reference labels or domain/group metadata. The runner must expose only the inputs directory, not its parent or the private reference directory.")

h("10. Baselines and model resources")
p("The repository includes an executable classical starter: grayscale Otsu thresholding with declared bright/dark polarity, followed by four-connected components. It retains the 500 largest components for instance output, assigns equal confidence 1, and retains the complete thresholded foreground for semantic output. This is an interpretable pipeline check, not a model validated for boiling; it cannot separate touching bubbles. Its logged prediction_body_seconds excludes process startup/import time and is not the official cold-start measurement.", "otsu")
p("For a learned semantic reference, use DeepLabv3 with a MobileNetV3-Large backbone as a resource-conscious recipe. Train on approved group-separated development labels and disclose all settings. Torchvision supplies this architecture; when constructing it without any pretrained downloads, both weights=None and weights_backbone=None are required. No trained checkpoint or measured boiling accuracy for this recipe is supplied here.", "deeplab", "torchvision")
p("For a learned instance reference, an Ultralytics segmentation model is a useful recipe if its software and weight licenses are acceptable to the team and organizers. Publish architecture/version, training settings, confidence handling, and nonmaximum suppression. A SAM 3 adaptation may be compared as an optional foundation-model approach, but it must run automatically within the same inference limits and its own access/license terms. No ground-truth boxes, clicks, or masks may be used as test-time prompts. Neither recipe is claimed to have been trained or benchmarked by this kit.", "yolo", "sam")
p("The original code here is MIT-licensed and the documentation is CC BY 4.0. Those licenses do not relicense BoilingBench-CV, upstream packages, or pretrained weights. All evaluated methods must cite and comply with the resources they actually use. A software license is not evidence of dataset redistribution rights.")

h("11. Prediction interchange and reproducibility")
p("The interchange uses schema_version 1.0. The participant input manifest has an images list; every entry contains exactly id, image, width, height, and roi. Paths are POSIX-style relative paths confined to the bundle. Prediction identifiers must match the expected set exactly; absent or extra cases invalidate the bundle instead of disappearing from an average.")
p("Semantic predictions provide one binary PNG per image. Instance predictions provide a list of at most 500 objects, each with a binary PNG mask and a confidence score. All masks are full-resolution, one-channel PNGs with values {0,1} or {0,255}. An empty image still needs a semantic mask and/or an explicit empty instances list, according to the entered track. A file bundle may contain both tracks. The detailed schema and runnable examples are in docs/interchange.md and the synthetic generator.")
p("The private reference manifest additionally records mode, fluid, domain, group, semantic mask, instance-mask paths, optional semantic_ignore and cluster_ignore masks, and explicit data_origin. Public development labels use the same annotation contract; private qualification/final references remain outside this repository. Freeze the scoring software commit, protocol version, dependency versions, and input/weight hashes for any reported evaluation. The JSON score report records protocol/software/dependency versions and data origin. See the README for runnable synthetic checks. Default reports contain aggregates; --details adds private case/domain diagnostics.")

BRIEF = [
    ("Boiling image segmentation challenge", []),
    ("Pool-boiling and flow-boiling images reveal projected vapor structures whose boundaries and overlap vary with working fluid, surface, and imaging configuration. This challenge asks students to develop automatic methods that recover visible bubble regions and resolvable individual bubbles. BoilingBench-CV provides the development foundation; unpublished acquisitions from the same facilities form the sealed evaluation material. Complete recordings remain in a single partition to limit leakage between correlated frames.", ["dataset"]),
    ("Two independently scored tracks are available. The semantic track segments all visible bubble foreground, including unresolved clusters, and uses an equal-weight average of foreground IoU and boundary F. The boundary tolerance is 0.5% of the ROI diagonal, rounded up to at least one native pixel. The instance track segments resolvable bubbles and uses COCO-style mask AP at IoU 0.50:0.05:0.95, with 101 recall levels and at most 500 predictions per image. Unresolved clusters are spatially ignored for individual-bubble evaluation.", ["davis", "cococode"]),
    ("Both tracks allocate 50% weight to pool boiling and 50% to flow boiling, with equal fluid and domain weights within each mode. Semantic metrics average frames within acquisition groups before averaging groups; instance AP pools detections within each domain. Projected-area error, resolvable-object count error, and matched size error provide supporting diagnostics. The tracks do not infer hidden bubble populations or demonstrate transfer to new facilities.", []),
    ("Methods must run automatically and offline within one 24-GB GPU, 8 CPU cores, and 32-GB RAM, with a cold-start budget of 300 + 5N seconds for N images. Approved development data and disclosed general-purpose pretrained weights are permitted; other boiling-specific resources require shared approval. The public kit supplies definitions, native-equation documentation, annotation guidance, a reference scorer, synthetic examples, and an executable classical starter. Learned baseline recipes are identified without claiming trained boiling performance.", []),
    ("The technical score can supply the accepted 80-point sealed-test component alongside a separately administered 20-point explanation and defense. Registration, submission procedures, presentation arrangements, scheduling, fees, awards, and funding are handled by Ron, Mehdi, and the ASME SHTC organizers. The technical framework is BISC-1.0, December 5, 2026.", []),
]


def new_document(title):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(1)
    section.left_margin = section.right_margin = Inches(1)
    for style in doc.styles:
        if style.type in {1, 2}:
            style.font.name = "Times New Roman"
            fonts = style.element.get_or_add_rPr().find(qn("w:rFonts"))
            if fonts is not None:
                for key in list(fonts.attrib):
                    if "Theme" in key: del fonts.attrib[key]
    normal = doc.styles["Normal"]
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.1
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [("Title", 18), ("Heading 1", 15)]:
        style = doc.styles[name]
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 0)
        style.paragraph_format.space_after = Pt(6)
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple"); field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    footer.style.font.size = Pt(10)
    doc.core_properties.title = title
    doc.core_properties.author = "Han Hu"
    doc.core_properties.subject = "BISC-1.0 technical framework"
    doc.add_paragraph(title, "Title")
    return doc


def add_note_reference(paragraph, number):
    run = paragraph.add_run()
    run.font.superscript = True
    reference = OxmlElement("w:footnoteReference")
    reference.set(qn("w:id"), str(number))
    run._r.append(reference)


def add_body_text(paragraph, text):
    """Render simple variable subscripts as editable inline math, not underscores."""
    position = 0
    for match in re.finditer(r"\b([A-Za-z])_([A-Za-z]+)\b", text):
        paragraph.add_run(text[position:match.start()])
        paragraph._p.append(equation(sub(match.group(1), match.group(2))))
        position = match.end()
    paragraph.add_run(text[position:])


def attach_notes(path, keys):
    """Attach native Word footnotes with source hyperlinks to an authored DOCX."""
    if not keys: return
    with ZipFile(path) as package:
        files = {item.filename: package.read(item.filename) for item in package.infolist()}
    notes = etree.Element(qn("w:footnotes"), nsmap={"w": W, "r": R})
    relationships = etree.Element("{" + PKG + "}Relationships")
    for identifier, kind in [(-1, "separator"), (0, "continuationSeparator")]:
        note = etree.SubElement(notes, qn("w:footnote"), {qn("w:type"): kind, qn("w:id"): str(identifier)})
        etree.SubElement(etree.SubElement(etree.SubElement(note, qn("w:p")), qn("w:r")), qn("w:" + kind))
    for number, key in enumerate(keys, 1):
        text, url = REFS[key]
        note = etree.SubElement(notes, qn("w:footnote"), {qn("w:id"): str(number)})
        paragraph = etree.SubElement(note, qn("w:p"))
        properties = etree.SubElement(paragraph, qn("w:pPr"))
        etree.SubElement(properties, qn("w:spacing"), {qn("w:after"): "60", qn("w:line"): "240", qn("w:lineRule"): "auto"})
        def note_run(parent, content=None, reference=False):
            run = etree.SubElement(parent, qn("w:r"))
            props = etree.SubElement(run, qn("w:rPr"))
            etree.SubElement(props, qn("w:rFonts"), {qn("w:ascii"): "Times New Roman", qn("w:hAnsi"): "Times New Roman"})
            etree.SubElement(props, qn("w:sz"), {qn("w:val"): "18"})
            if reference:
                etree.SubElement(props, qn("w:vertAlign"), {qn("w:val"): "superscript"})
                etree.SubElement(run, qn("w:footnoteRef"))
            else:
                etree.SubElement(run, qn("w:t"), {qn("xml:space"): "preserve"}).text = content
        note_run(paragraph, reference=True)
        note_run(paragraph, " " + text + " ")
        relation = "rId" + str(number)
        link = etree.SubElement(paragraph, qn("w:hyperlink"), {qn("r:id"): relation})
        note_run(link, "Source")
        etree.SubElement(relationships, "{" + PKG + "}Relationship", Id=relation, Type=R + "/hyperlink", Target=url, TargetMode="External")
    files["word/footnotes.xml"] = etree.tostring(notes, xml_declaration=True, encoding="UTF-8", standalone=True)
    files["word/_rels/footnotes.xml.rels"] = etree.tostring(relationships, xml_declaration=True, encoding="UTF-8", standalone=True)
    rels = etree.fromstring(files["word/_rels/document.xml.rels"])
    etree.SubElement(rels, "{" + PKG + "}Relationship", Id="rIdBiscFootnotes", Type=R + "/footnotes", Target="footnotes.xml")
    files["word/_rels/document.xml.rels"] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
    types = etree.fromstring(files["[Content_Types].xml"])
    etree.SubElement(types, "{" + CT + "}Override", PartName="/word/footnotes.xml", ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml")
    files["[Content_Types].xml"] = etree.tostring(types, xml_declaration=True, encoding="UTF-8", standalone=True)
    with ZipFile(path, "w", ZIP_DEFLATED) as package:
        for name, payload in files.items(): package.writestr(name, payload)


def build(title, blocks, basename):
    DOCS.mkdir(exist_ok=True)
    doc, markdown, note_keys = new_document(title), ["# " + title, ""], []
    eqs, number = equations(), 0
    for block in blocks:
        kind, text = block[:2]
        if kind == "h":
            doc.add_heading(text, 1)
            markdown.extend(["## " + text, ""])
        elif kind == "p":
            paragraph = doc.add_paragraph()
            add_body_text(paragraph, text)
            suffix = ""
            for key in block[2]:
                # Each supported source is cited at first substantive use.
                if key not in note_keys:
                    if suffix:
                        paragraph.add_run(",").font.superscript = True
                    note_keys.append(key)
                    add_note_reference(paragraph, len(note_keys))
                    suffix += "[^" + key + "]"
            markdown.extend([text + suffix, ""])
        elif kind == "e":
            number += 1
            latex, expression = eqs[text]
            # Keep an introductory paragraph and consecutive display equations
            # together when Word paginates the document.
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(8)
            paragraph.paragraph_format.keep_together = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph._p.append(node("oMathPara", equation(seq(expression, math_run("    (" + str(number) + ")", True)))))
            markdown.extend(["$$", latex, "$$", ""])
        elif kind == "code":
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.line_spacing = 1
            for index, line in enumerate(text.splitlines()):
                if index: paragraph.add_run().add_break()
                run = paragraph.add_run(line)
                run.font.name = "Consolas"; run.font.size = Pt(9)
            markdown.extend(["```sh", text, "```", ""])
    for key in note_keys:
        text, url = REFS[key]
        markdown.extend(["[^" + key + "]: " + text + " [Source](" + url + ").", ""])
    path = DOCS / (basename + ".docx")
    doc.save(path)
    attach_notes(path, note_keys)
    (DOCS / (basename + ".md")).write_text("\n".join(markdown), encoding="utf-8")
    print(f"Built {basename}: {number} native equations, {len(note_keys)} footnotes")


if __name__ == "__main__":
    build("Boiling image segmentation: technical framework", BLOCKS, "technical_framework")
    build(BRIEF[0][0], [("p", text, refs) for text, refs in BRIEF[1:]], "brief_statement")
