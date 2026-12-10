"""Adapter: the dev-split analysis logs (``docs/dev-analysis/``) as a CSV for :mod:`.check`.

``runs.csv`` gives method, run ID, seed and budget (``candidates``) of each search;
``eval_episodes.csv`` gives the per-case IAE of every run on the 400 evaluation cases
(dev samples 10000-10399). Every evaluation row becomes a ``check`` row.

The logs do not list the tuning cases per run. ``DEV-ANALYSIS.md`` section 3 states the
design: tuning batch ``b`` is dev samples ``32*b`` to ``32*b + 31``. With
``tuning_from_design=True`` those cases are added as ``tune`` rows, so the judge can check
that no evaluation case was a tuning case. That part comes from the written design, not
from the logs.

Dev split only: preliminary, never evidence (ADR-007 Part A item 10).
"""

from __future__ import annotations

import csv
from collections.abc import Sequence
from pathlib import Path

LABEL = "dev split · preliminary · not evidence"
BATCH_SIZE = (
    32  # DEV-ANALYSIS.md section 3: "tuning batch n_T = 32", batches 0-31, 32-63, ...
)
DEFAULT_FOLDER = Path(__file__).resolve().parents[2] / "docs" / "dev-analysis"


def _table(path: Path) -> list[dict[str, str]]:
    lines = [
        line
        for line in path.read_text(encoding="utf-8").splitlines()
        if not line.startswith("#")
    ]
    return list(csv.DictReader(lines))


def dev_analysis_csv(
    folder: Path | str = DEFAULT_FOLDER,
    *,
    run_ids: Sequence[str] | None = None,
    tuning_from_design: bool = False,
) -> str:
    """The chosen runs (all by default, in the given order) as CSV text for check_text."""
    folder = Path(folder)
    runs = {row["run_id"]: row for row in _table(folder / "runs.csv")}
    chosen = list(runs) if run_ids is None else list(run_ids)
    unknown = [r for r in chosen if r not in runs]
    if unknown:
        raise KeyError(f"not in runs.csv: {', '.join(unknown)}")
    episodes: dict[str, list[dict[str, str]]] = {}
    for row in _table(folder / "eval_episodes.csv"):
        episodes.setdefault(row["run_id"], []).append(row)
    out = [
        f"# {LABEL}",
        "method,run_id,seed,budget_used,split,case_id,error",
    ]
    for run_id in chosen:
        run = runs[run_id]
        head = f"{run['method']},{run_id},{run['seed']},{run['candidates']}"
        if tuning_from_design:
            first = BATCH_SIZE * int(run["batch"])
            out += [f"{head},tune,{c}," for c in range(first, first + BATCH_SIZE)]
        for e in episodes.get(run_id, []):
            error = e["iae"] if e["status"] == "ok" else "failed"
            out.append(f"{head},check,{e['dev_sample']},{error}")
    return "\n".join(out) + "\n"
