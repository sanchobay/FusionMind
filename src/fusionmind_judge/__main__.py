"""Command line: ``python -m fusionmind_judge``.

    python -m fusionmind_judge certify --tuner exploratory_bayes --budget 20 --seed 1 --out FOLDER
    python -m fusionmind_judge verify FOLDER [--expect SEAL]
    python -m fusionmind_judge demo
    python -m fusionmind_judge check FILE.csv [--margin 0.5] [--certify FOLDER]
    python -m fusionmind_judge check --dev-analysis [--runs RUN_ID ...] [--tuning-from-design]

``certify`` runs one tuner on the practice cases through the open bench and writes
its files with a check certificate. ``verify`` re-checks a certified folder; the exit
code is 0 when everything matches and 1 otherwise. ``demo`` prints the three rigged
comparisons of the made-up demonstration and what the protocol says about each.
``check`` applies the judge's rules to a CSV of per-case errors (docs/CHECK-YOUR-OWN.md):
exit code 0 when the file is fair, 1 when a rule is broken, 2 when it cannot be read.
``--dev-analysis`` checks the dev-split logs in docs/dev-analysis/ (never evidence).
"""

from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

from fusionmind.parameters import ConfigError

from . import DEMO_LABEL, certificate, cheats
from . import check as judge
from .devdata import LABEL as DEV_LABEL
from .devdata import dev_analysis_csv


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
    own = sub.add_parser("check", help="check a CSV of per-case errors by the rules")
    own.add_argument("file", type=Path, nargs="?")
    own.add_argument("--margin", type=float, default=judge.MARGIN)
    own.add_argument("--certify", type=Path, metavar="FOLDER")
    own.add_argument(
        "--dev-analysis", action="store_true", help="check docs/dev-analysis/"
    )
    own.add_argument("--runs", nargs="+", metavar="RUN_ID")
    own.add_argument("--tuning-from-design", action="store_true")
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


def _check(args) -> int:
    try:
        if args.dev_analysis:
            text = dev_analysis_csv(
                run_ids=args.runs, tuning_from_design=args.tuning_from_design
            )
            print(DEV_LABEL)
            result = judge.check_text(text, "dev-analysis.csv", margin=args.margin)
        elif args.file is None:
            print("Give a CSV file or --dev-analysis.", file=sys.stderr)
            return 2
        else:
            result = judge.check_csv(args.file, margin=args.margin)
    except (judge.CsvError, KeyError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(result.verdict())
    for rule in result.rules:
        print(f"  {rule.name}: {rule.status}")
        for f in rule.findings:
            print(f"    {f.why}" + (f" ({f.lines})" if f.lines else ""))
        if rule.not_checked:
            print(f"    not checked: {rule.not_checked}")
    o = result.outcome
    if o is not None:
        a, b = result.methods
        print(
            f"Answer: {o.words} (rule {o.rule}: {o.reason}). Median {a} minus {b}: "
            f"{o.median}; 95% interval {o.interval}; margin {o.margin:g}; "
            f"{o.n} paired cases; failed only {a} {o.a_only_failed}, "
            f"only {b} {o.b_only_failed}, both {o.both_failed}."
        )
    if args.certify is not None and args.file is not None:
        folder, body = judge.certify_csv(args.file, args.certify, result=result)
        print(f"Certificate in {folder}; seal {body['certificate_sha256']}")
    return 0 if result.fair else 1


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    if args.command == "certify":
        return _certify(args)
    if args.command == "verify":
        return _verify(args)
    if args.command == "check":
        return _check(args)
    return _demo()


if __name__ == "__main__":
    sys.exit(main())
