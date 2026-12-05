# Annotation checklist

The normative definitions and equations are in the
[technical framework](technical_framework.md), sections 2–4.
This checklist is for image annotation and reference release QA.

1. Record source facility/configuration, working fluid, mode, complete recording
   ID, source filename/frame index, dimensions, and provenance privately.
   Assign one fixed domain and acquisition group. Keep a whole recording and
   its crops/exports in one partition.
2. Define the native-grid rectangular ROI. Trace visible foreground only.
   Do not infer hidden shapes, liquid-film thickness, or three-dimensional size.
3. Use an individual mask for each resolvable bubble. Use `bubble_cluster` for
   visible vapor whose individual identities cannot be resolved. Use `ignore`
   for ambiguous/unusable pixels. Do not use cluster merely because drawing
   individual resolvable objects takes longer.
4. Form semantic foreground from the union of visible individual and cluster
   regions. Every foreground pixel outside semantic uncertainty is covered
   by at least one of those labels. Review omissions and duplicate identities.
5. Have a second person inspect every held-out image and overlay. Adjudicate
   inconsistent boundaries/identities and clipped objects with identical scored
   geometry. Keep the original, review record, and adjudicated version privately.
6. Export full-resolution binary PNGs. Keep individual identities if spatial
   clipping creates several fragments. The scorer, not the annotator, applies
   the buffered instance-ignore rule. Avoid manually applying the buffer twice.
7. Retain legitimate bubble-free frames where available. Verify that each
   declared domain also has scored reference objects and that no evaluated
   image exceeds 500 scored reference instances.
8. Audit group leakage, exact/near duplicates, source rights, label completeness,
   ROI dimensions, overlays, and source-to-mask conversions. Freeze the reference
   manifest and checksums before scoring. Run the reference scorer on controlled
   predictions and inspect the detailed report privately.

The holdout uses unpublished acquisitions from the same facilities as the
published development material. This supports an unseen-acquisition evaluation
within known facilities. It provides no direct test of transfer to a new facility.
The holdout is under preparation and is never stored in this public repository.
