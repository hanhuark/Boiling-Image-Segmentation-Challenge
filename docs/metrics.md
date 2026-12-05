# Metric implementation guide

The complete definitions, native Word equations, source references, and edge
conventions are in [the technical framework](technical_framework.md), sections
3 and 5–8. This page maps the specification to implementation.

| Quantity | Implementation | Important convention |
|---|---|---|
| Valid pixels and tolerance | `geometry.py` | Native grid. ceil(0.005 ROI diagonal), minimum 1 pixel |
| Semantic score | `semantic.py` | (foreground IoU + boundary F)/2. Dice is diagnostic. |
| Contour | `geometry.py` | Four-neighbor inner contour, extracted before clipping |
| Boundary support | `geometry.py` | Exclude points within tolerance of ROI edge-pixel lines or uncertainty |
| Instance preprocessing/AP | `instance.py` | Exclude uncertainty, clusters, and their surrounding band. Use ordinary COCO matching. |
| Domain AP | `instance.py` | Ten IoUs, 101 recall levels, 500 detections/image, one class/all sizes |
| Equal image/group hierarchy | `aggregation.py` | Images within run, runs within domain |
| Balanced domain weights | `aggregation.py` | Equal modes, then fluids, then domains |
| File/report handling | `evaluation.py`, `cli.py` | Complete image-ID set. Default reports contain summaries. |

Scored instances are resolvable objects, not the total hidden bubble population.
AP combines detections **within a domain**. It is not averaged over image or recording AP.
The 500 cap is checked before ignore clipping. False positives on empty-reference
images count. A zero-reference domain is invalid. Count errors include every
retained prediction and do not require a confidence threshold.

The independently written contour implementation is inspired by DAVIS, with
explicit challenge adaptations. Instance matching uses pinned `pycocotools`
rather than a reimplementation. Code provenance and licenses are recorded in
[THIRD_PARTY_NOTICES](../THIRD_PARTY_NOTICES.md).

## Rebuilding the documentation

Scoring requires only the dependencies in `pyproject.toml`. Documentation
authoring additionally needs `python-docx==1.2.0` and `lxml`:

```sh
python tools/build_manual.py
```

This writes matching Markdown and editable Word manuals in `docs/`.
The equation source is `tools/manual_equations.py`. `tools/manual_math.py`
constructs editable Office Math. After document edits, regenerate PDFs from the
Word files and visually check every page. Authoring
and PDF rendering are separate from the scoring CI.
