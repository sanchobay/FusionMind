"""Evaluation and verification commands."""

import argparse
import csv
from pathlib import Path

from .config import canonical_json, canonical_sha256
from .evaluator import evaluate, make_summary
from .protocol import verify_frozen, verify_gains_candidate, verify_replay_tuning
from .provenance import ProtocolError, verify_ancestry, verify_payloads
from .runtime import verification_environment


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
    checks.add_argument(
        "--summary",
        action="store_true",
        help="check payload/summary consistency; committed tune runs also require numerical replay",
    )
    checks.add_argument(
        "--ancestry",
        action="store_true",
        help="verify test-run tags, journal and tuning replay",
    )
    checks.add_argument(
        "--frozen",
        action="store_true",
        help="verify preregistration and frozen inputs/code",
    )
    checks.add_argument(
        "--gains-lock",
        type=Path,
        metavar="DRAFT",
        help="verify a draft against committed and replayed tuning evidence",
    )
    checks.add_argument(
        "--replay-tuning",
        action="store_true",
        help="recompute a committed tune run without writing evidence",
    )
    checks.add_argument(
        "--environment",
        action="store_true",
        help="print the canonical environment and preregistration pin without sampling",
    )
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
        elif args.environment:
            if args.run is not None:
                parser.error("verify --environment does not take a run directory")
            environment = verification_environment()
            print(canonical_json(environment).decode())
            print(
                f'verification_environment_sha256 = "{canonical_sha256(environment)}"'
            )
        elif args.frozen:
            verify_frozen(args.root)
            print(
                "Preregistration and frozen configuration checks passed where applicable."
            )
        elif args.gains_lock is not None:
            if args.run is not None:
                parser.error("verify --gains-lock takes only the draft lock path")
            verify_gains_candidate(args.root, args.gains_lock)
            print(
                "Gains draft matches committed tuning evidence and frozen-code numerical replay."
            )
        elif args.run is None:
            parser.error(
                "verify --summary, --ancestry and --replay-tuning require a run directory"
            )
        elif args.ancestry:
            verify_ancestry(args.root, args.run)
            print(
                "Test ancestry, attempt journal and tuning numerical replay verified."
            )
        elif args.replay_tuning:
            print(
                f"Frozen-code numerical replay verified: {verify_replay_tuning(args.root, args.run)}"
            )
        else:
            manifest = verify_payloads(args.run)
            if manifest["split"] == "tune":
                print(
                    f"Committed payload and frozen-code numerical replay verified: {verify_replay_tuning(args.root, args.run)}"
                )
                return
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
            print("Internal payload hashes and summary verified.")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
