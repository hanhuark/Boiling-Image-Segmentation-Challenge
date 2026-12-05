# Participant-kit specification

## Objective and modules

Provide a reproducible CPU scoring kit and synthetic, fully automatic starter
for the organizer-approved two-track competition. This is not a hosted
submission service, trained boiling model, or untrusted-code isolation service.

| Module | Responsibility | Depends on |
|---|---|---|
| geometry | Binary masks, ROI and ignore geometry | NumPy, SciPy |
| semantic | Foreground overlap, contour agreement, area errors | geometry |
| instance | Resolvable-object masks, COCO-style AP and count errors | geometry, pycocotools |
| aggregation | Equal mode/fluid/domain weighting; equal run weighting for image metrics | semantic, instance |
| interchange | Strict manifests and safe relative mask paths | geometry |
| starter | Synthetic examples and Otsu/component prediction | interchange |
| cli | Participant and organizer commands | all preceding modules |

Build order: geometry/semantic, instance, aggregation, interchange, starter/CLI,
then integrated documentation and CI.

## Scientific contract

- Two independently ranked tracks; pool and flow are domains in both.
- Semantic foreground includes resolvable bubbles and unresolved clusters.
- Instance evaluation clips to a valid region excluding buffered uncertainty and
  unresolved clusters; the target is resolvable objects, not hidden bubble count.
- The semantic score averages foreground IoU and contour F. Contours are a
  four-neighbor inner boundary, with Euclidean matching and explicit exclusions.
- Boundary tolerance is ceil(0.005 times ROI diagonal), at least one pixel.
- Instance AP pools detections within each declared imaging domain, using
  IoU thresholds 0.50:0.05:0.95, 101 interpolated recalls, and maxDets=500.
- Equal pool/flow weight, then equal fluids and imaging domains within mode.
  Image-level diagnostics average images within run, then runs within domain.
- Reference-empty images remain in domain AP; a domain with no scored reference
  instances is invalid for ranking. No undefined sentinel enters an average.
- Original-resolution masks; no ground-truth prompts or hidden-label inputs.

These choices are approved by Han Hu in the December 5, 2026 planning chat.

## Commands and verification

Install: `python -m pip install -e ".[dev]"`

Test: `python -m pytest`

CLI end-to-end acceptance: generate synthetic data, predict without reference
labels, score both tracks, and verify identical-mask scores equal one.

## Boundaries

- Keep private images, student rosters, email, proposals, credentials, weights,
  and real submission packages outside the public repository.
- Use synthetic fixtures for CI; a high synthetic score is not boiling validation.
- Do not describe a model recipe as a trained or benchmarked checkpoint.
- Pin dependencies and record reference-code provenance. Tests must cover
  absent/extra predictions, invalid paths, empty/full masks, ignored clusters,
  overlaps, duplicate detections, dense scenes, and domain weighting.
- New public rules must agree with the finalized manual and the executable kit.

## Code conventions

Use small typed functions, explicit array shapes, deterministic ordering and
`ValueError` for invalid inputs. Return numeric dictionaries suitable for JSON;
do not silently replace invalid/undefined scores with zero or one.

## Completion criteria

All focused tests and the end-to-end synthetic run pass locally and in CI;
the manual uses native Word equations and verified references; repository
content contains no private material or unresolved protocol placeholders.
