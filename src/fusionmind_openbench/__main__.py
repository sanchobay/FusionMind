"""Command line: `python -m fusionmind_openbench`."""

import argparse
import runpy
import sys
from pathlib import Path

from . import LABEL
from .registry import names
from .runner import refuse_unsafe, run_bench


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m fusionmind_openbench",
        description="Run tuners on the practice cases under one set of rules. "
        "Every output is labelled: " + LABEL,
    )
    parser.add_argument(
        "--list", action="store_true", help="show the registered tuners and stop"
    )
    parser.add_argument(
        "--tuner",
        action="extend",
        nargs="+",
        default=[],
        metavar="NAME",
        help="tuner to run; several names are run in the order given",
    )
    parser.add_argument(
        "--budget", type=int, metavar="N", help="number of candidates for each tuner"
    )
    parser.add_argument("--seed", type=int, help="seed handed to every tuner")
    parser.add_argument(
        "--out",
        type=Path,
        metavar="FOLDER",
        help="where to write; default: a new folder under the system temp directory",
    )
    parser.add_argument(
        "--plugin",
        action="append",
        type=Path,
        default=[],
        metavar="FILE",
        help="a Python file of yours that registers a tuner; the file is executed",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # The label has a non-ASCII dot.
    parser = build_parser()
    args = parser.parse_args(argv)
    print(LABEL)
    try:
        for path in args.plugin:
            runpy.run_path(str(path))
        if args.list:
            print("Registered tuners:", *names(), sep="\n  ")
            return 0
        if not args.tuner or args.budget is None or args.seed is None:
            parser.error("a run needs --tuner, --budget and --seed (or use --list)")
        if args.out is not None:
            refuse_unsafe(args.out.resolve())  # Refuse before any episode is run.
        report = run_bench(args.tuner, budget=args.budget, seed=args.seed)
        folder = report.write(args.out)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")
    print(report.to_text().removeprefix(LABEL + "\n"), end="")
    print(f"Written to {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
