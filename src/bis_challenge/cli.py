"""Reproducible participant/organizer commands; administrative routing is external."""

import argparse
import json
from pathlib import Path

from .baseline import predict
from .demo import make_demo
from .evaluation import score_bundle
from .interchange import write_json


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Boiling Image Segmentation Challenge reference kit")
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("make-demo", help="Generate synthetic examples, not experimental evidence")
    demo.add_argument("--output", type=Path, required=True)
    baseline = commands.add_parser("predict", help="Run the automatic Otsu/component CPU starter")
    baseline.add_argument("--input", type=Path, required=True)
    baseline.add_argument("--output", type=Path, required=True)
    baseline.add_argument("--polarity", choices=["bright", "dark"], default="bright")
    score = commands.add_parser("score", help="Score existing prediction files; never execute entrant code")
    score.add_argument("--reference", type=Path, required=True)
    score.add_argument("--predictions", type=Path, required=True)
    score.add_argument("--track", choices=["semantic", "instance", "both"], default="both")
    score.add_argument("--output", type=Path, required=True)
    score.add_argument("--details", action="store_true", help="Write organizer-only per-image reference diagnostics")
    args = parser.parse_args(argv)
    try:
        if args.command == "make-demo":
            make_demo(args.output)
            print("Created synthetic examples; these are not boiling measurements.")
        elif args.command == "predict":
            print(json.dumps(predict(args.input, args.output, args.polarity), indent=2))
        else:
            if args.output.exists():
                raise ValueError("Score output already exists; choose a new output path")
            result = score_bundle(args.reference, args.predictions, args.track)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            if args.details:
                write_json(args.output, result)
            else:
                write_json(args.output, {key: value for key, value in result.items()
                    if key not in {"semantic_images", "instance_images", "domains"}})
            print(json.dumps({key: result[key] for key in ["protocol_version", "data_origin", "semantic", "instance"] if key in result}, indent=2))
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
