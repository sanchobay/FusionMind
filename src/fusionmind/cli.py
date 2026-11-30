"""Evaluation and verification commands."""

import argparse
import csv
from pathlib import Path

from .config import canonical_json
from .evaluator import evaluate, make_summary
from .protocol import verify_frozen
from .provenance import ProtocolError, verify_ancestry, verify_payloads


def main():
    parser = argparse.ArgumentParser(prog="python -m fusionmind.cli")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("evaluate")
    run.add_argument("--suite", default="tier1-v1")
    run.add_argument("--split", choices=("dev", "tune", "test"), default="dev")
    run.add_argument("--rerun", action="store_true")
    run.add_argument("--deviation")
    verify = sub.add_parser("verify")
    verify.add_argument("run", nargs="?", type=Path)
    checks = verify.add_mutually_exclusive_group(required=True)
    checks.add_argument("--summary", action="store_true")
    checks.add_argument("--ancestry", action="store_true")
    checks.add_argument("--frozen", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "evaluate":
            print(
                evaluate(
                    args.root,
                    args.suite,
                    args.split,
                    rerun=args.rerun,
                    deviation=args.deviation,
                )
            )
        elif args.frozen:
            verify_frozen(args.root)
        elif args.run is None:
            parser.error("verify --summary and --ancestry require a run directory")
        elif args.ancestry:
            verify_ancestry(args.root, args.run)
        else:
            manifest = verify_payloads(args.run)
            with (args.run / "episodes.csv").open(
                encoding="utf-8", newline=""
            ) as stream:
                summary = make_summary(
                    list(csv.DictReader(stream)), manifest["summary_settings"]
                )
            if (
                canonical_json(summary) + b"\n"
                != (args.run / "summary.json").read_bytes()
            ):
                raise ProtocolError("summary does not match episodes.csv")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
