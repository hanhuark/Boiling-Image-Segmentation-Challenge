# File interchange and offline prediction interface

This is the technical file contract for BISC-1.0, schema version `1.0`.
Administrative submission routing is provided separately by the SHTC organizers.
The [technical framework](technical_framework.md) defines targets and metrics.

## Participant inputs

An inference adapter takes `--input path/to/inputs.json --output path/to/results`.
The output directory must be new or empty. It writes `predictions.json` and the
referenced mask files. The included `bisc predict` command is one implementation.
Each track must finish within the external cold-start budget `300 + 5N` seconds.

```json
{
  "schema_version": "1.0",
  "images": [
    {"id": "case_0001", "image": "images/case_0001.png",
     "width": 640, "height": 480, "roi": [0, 0, 640, 480]}
  ]
}
```

The input image fields are exactly `id`, `image`, `width`, `height`, and `roi`.
IDs are nonempty strings of at most 128 characters and are unique. Images are
processed independently; no labels or domain/group metadata are provided.
`roi` is integer `[x, y, width, height]`, with a nonnegative origin, positive
dimensions, and half-open bounds entirely inside the image. The source image
size must agree with the manifest. The starter converts images to grayscale;
other methods may use the supplied channels.

## Predictions

```json
{
  "schema_version": "1.0",
  "images": [
    {"id": "case_0001", "semantic": "masks/case_0001_fg.png",
     "instances": [
       {"mask": "masks/case_0001_object_001.png", "score": 0.93}
     ]}
  ]
}
```

- Semantic entry: include `semantic` for every image.
- Instance entry: include `instances` for every image, using `[]` when none
  are predicted. Each object contains exactly `mask` and `score`.
- Either output may include both tracks. The requested track determines which
  fields are mandatory; unknown fields are rejected.
- The image-ID set must exactly match the input/reference set. Missing or extra
  images are errors; a missing prediction is never dropped from the mean.
- Confidence is a finite JSON number in `[0,1]`, not a Boolean. At most 500
  instance proposals are allowed per image **before** ROI/ignore clipping.
  The scorer applies no confidence cutoff or duplicate suppression.
- An original instance mask must contain at least one positive pixel. A mask
  removed entirely by reference-only clipping is ignored, not a false positive.
  Remaining fragments retain the original object identity.

All masks are one-channel binary PNGs (`1`, `L`, or indexed `P` mode), with
values restricted to `{0,1}` or `{0,255}`. For indexed images, mask values refer
to pixel indices, not rendered palette colors. Use mode `L` for clarity.
Dimensions must match the full original image, not the cropped ROI. Positive
means foreground. Resize predictions back to the original grid before export.

All paths are POSIX-style relative paths inside their own bundle root.
Absolute paths, traversal, backslashes, Windows device names, and trailing
dots/spaces are prohibited. JSON manifests are limited to 64 MiB. Keep private
labels in a separate directory and expose only the input bundle to inference.
Path checks do not substitute for an isolated private execution environment.

## Organizer references

```json
{
  "schema_version": "1.0",
  "data_origin": "synthetic_illustration",
  "images": [
    {"id": "case_0001", "width": 640, "height": 480,
     "roi": [0, 0, 640, 480], "mode": "pool", "fluid": "water",
     "domain": "illustrative_pool", "group": "illustrative_run_01",
     "semantic": "labels/case_0001_fg.png",
     "instances": ["labels/case_0001_object_001.png"],
     "semantic_ignore": "labels/case_0001_uncertain.png",
     "cluster_ignore": "labels/case_0001_cluster.png"}
  ]
}
```

This JSON illustrates structure only; its labels and metadata are synthetic.
Required reference fields are all those shown except `semantic_ignore` and
`cluster_ignore`, which may be omitted. `mode` is `pool` or `flow`. The grouping
fields are nonempty strings. The accepted origin values are
`public_development`, `private_qualification`, `private_final`, and
`synthetic_illustration`. Missing optional masks mean no such ignored pixels.
Reference masks and paths must satisfy the same geometry rules as predictions.

For instance scoring, the kit checks foreground completeness, foreground
containment, duplicate reference paths/geometry, nonempty original objects,
and the 500-object reference cap. Each domain must contain scored reference
objects. Reference-empty images remain in AP; both modes must be present.
Manual acquisition, annotation, and leakage audits remain necessary: passing
file validation does not establish provenance or annotation accuracy.

## Reports and access

`bisc score --reference ... --predictions ... --track both --output score.json`
returns aggregate semantic/instance scores on `[0,1]`, diagnostic metrics,
protocol/software/dependency versions, and data origin. Multiply a primary
`score` by 100 for a technical percentage, or by 80 for the technical component
of the separately administered 80/20 assessment.

The optional `--details` report also contains image identifiers, reference
counts, group/domain assignments, area fractions, and matched-object errors.
It is for private organizer analysis. Do not publish private detailed reports.
Default aggregate output still needs organizer review before release.
Existing output files are not overwritten. Errors return a nonzero process exit
status. Evaluation scores files; it neither launches nor isolates entrant code.

The API `score_bundle()` returns the full detailed report to its caller. If
building an external service, explicitly filter that object before any public
response; the CLI performs this filtering by default.
