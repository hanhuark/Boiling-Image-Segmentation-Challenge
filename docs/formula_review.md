# Formula review, December 5, 2026

All 28 numbered equations were checked against the scoring implementation and
their applicable primary sources. The notation revisions preserve the scores.
No scoring code changed.

The former backslash-like sign represented **set difference**, not division.
The revised equations use intersection with a complement. In equation 1,
`R intersect U-complement` means ROI pixels outside the ignored region.
The complement is taken within the full native image grid. Ordinary divisions
continue to use stacked fractions in the Word equations.

## Equation-by-equation result

| Equation | Quantity | Verification and origin |
|---|---|---|
| 1 | Semantic evaluation pixels | ROI intersect complement of ignored pixels. Challenge definition. |
| 2 | Boundary tolerance | Minimum-one ceiling of 0.005 times ROI diagonal. Challenge choice, not a published DAVIS default. |
| 3 | Instance evaluation pixels | ROI intersect complement of buffered uncertainty and clusters. Challenge definition. |
| 4 | TP, FP, FN pixel counts | Standard binary set counts. Taha and Hanbury, equation 1. |
| 5 | Foreground IoU | Taha and Hanbury, equation 7. |
| 6 | Dice and its relation to IoU | Taha and Hanbury, equations 6 and 9. Also verified algebraically. |
| 7 | Four-neighbor inner contour | Foreground minus its erosion, expressed through a complement. Explicit challenge geometry. |
| 8 | Eligible contour locations | ROI edge and uncertainty exclusions using strict distance greater than tolerance. Challenge choice. |
| 9 | Evaluated contours | Original-mask contours intersect eligible locations. Challenge definition. |
| 10 | Boundary precision | Fraction of predicted contour pixels near a reference contour. DAVIS 2017 tolerance-matching principle, adapted to the declared geometry. |
| 11 | Boundary recall | Corresponding fraction of reference contour pixels near a prediction. Same source and adaptations. |
| 12 | Boundary F and semantic image score | Standard harmonic mean of precision and recall. Equal weighting with IoU is a challenge choice. |
| 13 | Projected foreground area fractions | Foreground pixel count divided by evaluation pixel count. Direct image-plane area ratio. |
| 14 | Signed area-fraction error | Prediction minus reference. Diagnostic definition. |
| 15 | Domain weights | Equal mode, then fluid, then domain weights. Sum equals one for complete declared data. Challenge choice. |
| 16 | Image/recording/domain average | Explicit nested means. Metrics Reloaded motivates accounting for sampling hierarchy, without prescribing these exact weights. |
| 17 | Semantic score, area MAE, area bias | Apply the declared averaging operation to image scores, absolute errors, and signed errors. |
| 18 | Instance mask IoU | Ordinary intersection over union after exclusions. COCO segmentation matching. |
| 19 | Object precision and recall | Cumulative TP divided by detections, and cumulative TP divided by reference count. COCO accumulate(). |
| 20 | Interpolated precision | Maximum precision at recall at least r. COCO precision envelope. Unattained recall gives zero. |
| 21 | AP at one IoU | Mean over 101 recall levels. COCO accumulate() and recall parameters. |
| 22 | Domain AP and instance track score | Mean over ten COCO IoU thresholds. Balanced combination of domains is a challenge choice. |
| 23 | Count error, MAE, and bias | Retained predicted objects minus retained references. Standard error summaries with the challenge averaging operation. |
| 24 | Equivalent diameter and matched fraction | Diameter follows from circle area. Matched fraction is matches divided by retained reference count. |
| 25 | Matched diameter MAE | Mean absolute diameter difference over one-to-one matches at IoU 0.50. Diagnostic definition. |
| 26 | Technical percentage | Unit-interval score multiplied by 100. |
| 27 | 80/20 assessment | 80 times the unit-interval test score plus a presentation score from 0 to 20. Approved competition choice. |
| 28 | Total inference time | `(300 + 5N) seconds`. Parentheses apply the unit to the entire expression. Approved resource policy. |

## Source checks and differences

**Overlap metrics.** [Taha and Hanbury (2015), equations 1 and 6–9](https://doi.org/10.1186/s12880-015-0068-x)
provide the binary counts and overlap formulas. The article contains a prose
sentence that reverses the ordering of Jaccard and Dice. Its printed equations
give the correct relation: Dice is at least IoU for values between zero and one.
The challenge follows those equations. The monotonic relation holds per image
and does not guarantee identical rankings after separate averages.

**Boundary metrics.** [Perazzi et al. (2016), Section 4.1, printed page 727](https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Perazzi_A_Benchmark_Dataset_CVPR_2016_paper.pdf)
motivates contour precision, recall, and F. The
[DAVIS 2017 f_measure() implementation](https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py)
uses morphological tolerance matching. BISC separately specifies a four-neighbor
inner contour, a 0.5% ROI-diagonal tolerance, exclusions near ROI/ignore edges,
and empty-case conventions. It is an adaptation, not an exact reproduction.
The precision/recall fractions apply to nonempty contour sets. The stated
empty-case conventions resolve zero denominators.

**Instance AP.** [COCO evaluateImg(), accumulate(), and Params](https://github.com/cocodataset/cocoapi/blob/8c9bcc3cf640524c4c20a9c40e89cb6a2f2fa0e9/PythonAPI/pycocotools/cocoeval.py)
specify object assignment, the precision envelope, 101 recall levels, and ten
IoU thresholds. BISC uses 500 detections per image and explicit spatial
exclusions. It reads the precision tensor directly, avoiding the default
100-detection summary. AP combines all detections within each domain.

**Sampling hierarchy.** [Metrics Reloaded, Figure 1, semantic-segmentation discussion, and Extended Data Table 1](https://www.mauricioreyes.me/Publications/MaierNatureMethods2024.pdf)
supports accounting for correlated samples and sampling hierarchy. Equal
pool/flow and fluid/domain weights are competition choices, not published
universal constants.

## Numerical and implementation checks

The 79-test reference suite passes. An independent calculation also checked
100 semantic cases using explicit sets and Euclidean distances. A separate
one-object example with mask IoU 0.60 gives AP 0.30 across the ten IoU thresholds.
These checks concern metric implementation, not measured boiling accuracy.

Area fractions and their errors are dimensionless. Multiplying an area-fraction
error by 100 gives percentage points. Equivalent diameter and its MAE are in
native pixels. A matched size error is null when no pairs match. Fully excluded
objects are omitted, while false positives on reference-empty images remain in
domain AP. A domain without retained reference bubbles is invalid for AP.

All paper, code, and dataset links are collected in the
[reference download list](reference_downloads.md).
