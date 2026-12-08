"""Command line of the illustration run.

``python -m fusionmind_exploratory --out <folder> [--budget 48] [--seed 1]``

The label is printed before anything else: exploratory · dev split · not evidence.
"""

import argparse
import sys
from pathlib import Path

from . import LABEL
from .illustrate import FILES, run


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # The label holds a non-ASCII dot.
    # Flushed at once, so that the label stays ahead when the streams share a pipe.
    print(LABEL, flush=True)
    parser = argparse.ArgumentParser(
        prog="python -m fusionmind_exploratory",
        description="Short illustration run on the practice cases. Not evidence.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="output folder (default: a new folder under the system temp directory)",
    )
    parser.add_argument(
        "--budget", type=int, default=48, help="number of evaluations of the search"
    )
    parser.add_argument("--seed", type=int, default=1, help="seed of the search")
    parser.add_argument(
        "--root",
        type=Path,
        help="repository with the configuration files (default: the one of this package)",
    )
    args = parser.parse_args(argv)
    try:
        folder = run(args.out, budget=args.budget, seed=args.seed, root=args.root)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"Wrote {', '.join(FILES)} to {folder}")
    print("These files illustrate practice cases only. They are not evidence.")


if __name__ == "__main__":
    main()
