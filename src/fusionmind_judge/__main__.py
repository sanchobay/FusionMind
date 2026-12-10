"""Command line: ``python -m fusionmind_judge``.

    python -m fusionmind_judge certify --tuner exploratory_bayes --budget 20 --seed 1 --out FOLDER
    python -m fusionmind_judge verify FOLDER [--expect SEAL]
    python -m fusionmind_judge demo

``certify`` runs one tuner on the practice cases through the open bench and writes
its files with a check certificate. ``verify`` re-checks a certified folder; the exit
code is 0 when everything matches and 1 otherwise. ``demo`` prints the three rigged
comparisons of the made-up demonstration and what the protocol says about each.
"""

from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

from fusionmind.parameters import ConfigError

from . import DEMO_LABEL, certificate, cheats


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m fusionmind_judge")
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser(
        "certify", help="run a tuner on practice cases and certify the run"
    )
    make.add_argument("--tuner", required=True, metavar="NAME")
    make.add_argument("--budget", required=True, type=int, metavar="N")
    make.add_argument("--seed", required=True, type=int)
    make.add_argument("--out", type=Path, metavar="FOLDER")
    make.add_argument(
        "--plugin",
        action="append",
        type=Path,
        default=[],
        metavar="FILE",
        help="a Python file of yours that registers a tuner; the file is executed",
    )
    check = sub.add_parser("verify", help="re-check a certified folder")
    check.add_argument("folder", type=Path)
    check.add_argument(
        "--expect", metavar="SEAL", help="the certificate seal you were given"
    )
    sub.add_parser(
        "demo", help="print the made-up demonstration of three rigged comparisons"
    )
    return parser


def _certify(args) -> int:
    for path in args.plugin:
        runpy.run_path(str(path))
    try:
        folder, body = certificate.certify(
            args.tuner, budget=args.budget, seed=args.seed, out=args.out
        )
    except (ValueError, OSError, ConfigError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(body["label"])
    print(f"Certified {body['method']}: {len(body['files'])} files in {folder}")
    print(f"Certificate seal: {body['certificate_sha256']}")
    return 0


def _verify(args) -> int:
    check = certificate.verify(args.folder, expected=args.expect)
    print("PASS" if check.ok else "FAIL")
    for line in check.lines():
        print(" ", line)
    return 0 if check.ok else 1


def _demo() -> int:
    print(DEMO_LABEL)
    verdict = cheats.honest()
    for cheat in cheats.CHEATS:
        t = cheats.trial(cheat.rigged, cheat)
        print(f"\n{cheat.title}")
        print(
            f"  Rigged comparison: Method A error {t.claim.error_a:.3f}, "
            f"Method B {t.claim.error_b:.3f} ({t.claim.gap_percent:+.1f}% for A)"
        )
        for broken in t.broken:
            print(f"  Caught: {broken.rule.name}. {broken.why}")
    print(
        f"\nThe protocol's own comparison ({verdict.budget} tries each, "
        f"{verdict.cases} separate check cases, one fixed seed): {verdict.words}."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    if args.command == "certify":
        return _certify(args)
    if args.command == "verify":
        return _verify(args)
    return _demo()


if __name__ == "__main__":
    sys.exit(main())
