"""WIS-19 dev analysis: dev split · preliminary · not the preregistered test.

Usage (from the repository root):
    python scripts/dev_analysis/run_dev_analysis.py --out docs/dev-analysis
"""

import argparse
import sys
from pathlib import Path

from fusionmind_devanalysis.analysis import DEFAULT_SEEDS, run_analysis


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path("docs/dev-analysis"))
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--batches", type=int, default=5)
    parser.add_argument("--n-eval", type=int, default=400)
    args = parser.parse_args(argv)
    summary = run_analysis(
        args.out,
        seeds=tuple(args.seeds),
        batches=range(args.batches),
        n_eval=args.n_eval,
        command=" ".join(["python", *sys.argv]),
    )
    for row in summary["comparisons"]:
        print(row["comparison"], row["c_run"], row["outcome"], row["median_delta"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
