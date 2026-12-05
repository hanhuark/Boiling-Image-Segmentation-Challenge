# Boiling Image Segmentation Challenge

Student competition resources for automatic semantic and instance segmentation
of pool-boiling and flow-boiling images across the available working fluids.
Teams may enter either or both tracks. The tracks have separate technical
rankings. Awards and event procedures are determined by the organizers.

The public development foundation is
[BoilingBench-CV](https://huggingface.co/datasets/UARK-NED3/BoilingBench-CV).
Its [Zenodo record](https://doi.org/10.5281/zenodo.22264378) provides the cited
dataset identifier. Dataset files retain their own licenses and attributions.
This repository does not redistribute the dataset or model checkpoints.

## Technical scope

This repository supplies technical definitions and software. Registration,
submission routing, eligibility procedures, fees, awards, scheduling, and event
arrangements are handled by Ron, Mehdi, and the ASME SHTC organizers.

Private qualification/final images and annotations are outside this repository.
They will come from unpublished acquisitions at the same facilities as the
development data. Complete recordings stay in a single data partition.
This tests unseen images within known imaging domains, not new-facility transfer.

## Technical documents

- [Detailed framework, equations, and references](docs/technical_framework.md)
  ([editable Word](docs/technical_framework.docx), [PDF](docs/technical_framework.pdf)).
- [Brief competition statement](docs/brief_statement.md)
  ([Word](docs/brief_statement.docx), [PDF](docs/brief_statement.pdf)).
- [Annotation checklist](docs/annotation.md), [file contract](docs/interchange.md),
  and [metric implementation map](docs/metrics.md).
- [Committee resource list](docs/committee_resources.md) of vision challenges
  and the Open Polymer Challenge.
- [References and download links](docs/reference_downloads.md)
  ([Word list](docs/reference_downloads.docx)).
- [Equation-by-equation source review](docs/formula_review.md).

Protocol: **BISC-1.0**, December 5, 2026. The held-out annotations and the
harmonized real-data release still need annotation and provenance checks.
The synthetic examples below verify software behavior only.

## Quick start

Python 3.10 or newer is required. A fresh virtual environment is recommended.

```sh
python -m pip install -e ".[dev]"
python -m pytest
python -m bis_challenge.cli make-demo --output outputs/demo
python -m bis_challenge.cli predict --input outputs/demo/inputs/inputs.json --output outputs/predictions
python -m bis_challenge.cli score --reference outputs/demo/reference/reference.json --predictions outputs/predictions/predictions.json --track both --output outputs/score.json
```

The example is explicitly synthetic. A perfect example score verifies the
file format and scoring software. It does not measure boiling accuracy.
The Otsu/component starter is deliberately simple and does not separate touching
bubbles. No trained boiling checkpoint or accuracy claim is included.

### Main scores

- **Semantic:** equal-weight foreground IoU and boundary F. The tolerance is
  `ceil(0.005 * ROI diagonal)`, at least one native pixel. Area MAE/bias are
  separate diagnostics.
- **Instance:** COCO-style mask AP at IoU 0.50:0.05:0.95, 101 recall levels and
  500 detections/image, pooled within each imaging domain. Counts refer only to
  resolvable objects. Unresolved clusters remain semantic foreground but are
  spatially ignored for individual-bubble scoring.
- **Averaging:** 50% pool and 50% flow. Within a mode, fluids receive equal
  weight, then domains within a fluid. Image-level metrics average frames
  within recordings and recordings within
  domain. Instance AP is domain-pooled, not an average of per-run AP.

The two tracks are reported separately. Administrative/oral assessment is not
computed by this scorer.

### Data separation

The example creates sibling `inputs/` and `reference/` directories. A private
inference environment exposes **only inputs**, never reference labels or their
parent bundle. Directory separation is not a sandbox: this kit scores files
and does not execute or isolate untrusted entrant code.

Use `bisc --help` after installation for the same commands through the console
entry point. Existing result directories/files are not silently overwritten.

## Repository scope

- Participant rules, metric definitions, annotation guidance, and references.
- Submission format and an offline prediction interface.
- Reference scoring, synthetic examples, and a transparent classical starter.
- Automated tests and reproducible commands for the published implementation.

## Maintainer and licensing

Maintainer: [Han Hu](https://ned3.uark.edu/), University of Arkansas.

Original source code and synthetic fixtures: [MIT](LICENSE).
Documentation: [CC BY 4.0](LICENSE-DOCS.md).
Third-party data, software, papers, and pretrained weights retain their own terms.

Do not submit competition entries or private test material through public issues
or pull requests. Issues are for questions about published rules and software.
