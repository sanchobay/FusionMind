"""Run the WIS-19 dev analysis and write CSV/JSON logs.

Design (all keys on the dev split, step family = the proposed primary family):
- tuning batches: dev samples ``[b * n_tune, (b + 1) * n_tune)`` for b in ``batches``;
- evaluation set: dev samples ``eval_offset .. eval_offset + n_eval - 1``, disjoint
  from every tuning batch;
- grid (deterministic) and cross-entropy (several seeds) with the proposed budget,
  bounds and settings; each tuned gain set is run on the same evaluation set, so the
  per-case IAEs are paired.
"""

import csv
import json
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

from . import LABEL
from .decision import (
    BOOTSTRAP_RESAMPLES,
    BOOTSTRAP_SEED,
    FAILURE_CAP,
    MARGIN,
    decide_from_iae,
    failure_cap_count,
)
from .devruns import (
    BUDGET,
    CEM_SEED,
    CEM_SETTINGS,
    GRID_AXES,
    N_TUNE,
    dev_cases,
    dev_suite,
    environment,
    evaluate,
    ratio_and_epsilon,
    tune,
)

DEFAULT_SEEDS = tuple(CEM_SEED + offset for offset in range(20))


def _quartiles(values) -> dict:
    if not values:
        return {"n": 0}
    array = np.asarray(values, dtype=float)
    q1, median, q3 = np.percentile(array, [25, 50, 75])
    return {
        "n": int(array.size),
        "min": float(array.min()),
        "q1": float(q1),
        "median": float(median),
        "q3": float(q3),
        "iqr": float(q3 - q1),
        "max": float(array.max()),
        "mean": float(array.mean()),
        "sd": float(array.std(ddof=1)) if array.size > 1 else 0.0,
    }


def _pair_stats(c_iae, b_iae, margin: float) -> dict:
    deltas = [
        c - b
        for c, b in zip(c_iae, b_iae, strict=True)
        if c is not None and b is not None
    ]
    absolute = np.abs(np.asarray(deltas, dtype=float))
    return {
        "both_ok_deltas": _quartiles(deltas),
        "share_abs_below_margin": float(np.mean(absolute < margin)) if deltas else None,
        "share_below_minus_margin": float(np.mean(np.asarray(deltas) < -margin))
        if deltas
        else None,
        "share_above_plus_margin": float(np.mean(np.asarray(deltas) > margin))
        if deltas
        else None,
    }


def _comparison(label, c_run, b_run, c_iae, b_iae, *, resamples, seed, margin) -> dict:
    summary = decide_from_iae(
        c_iae, b_iae, resamples=resamples, seed=seed, margin=margin
    )
    return {
        "comparison": label,
        "c_run": c_run,
        "b_run": b_run,
        "n": summary.n,
        "c_only_failed": summary.c_only,
        "b_only_failed": summary.b_only,
        "both_failed": summary.both,
        "median_delta": summary.median_delta,
        "ci95_low": summary.ci95[0] if summary.ci95 else None,
        "ci95_high": summary.ci95[1] if summary.ci95 else None,
        "outcome": summary.decision.outcome,
        "rule": summary.decision.rule,
        "reason": summary.decision.reason,
        **_pair_stats(c_iae, b_iae, margin),
    }


def run_analysis(
    out: Path,
    *,
    seeds=DEFAULT_SEEDS,
    batches=range(5),
    n_tune: int = N_TUNE,
    n_eval: int = 400,
    eval_offset: int = 10_000,
    budget: int = BUDGET,
    grid_axes=GRID_AXES,
    cem_settings=None,
    resamples: int = BOOTSTRAP_RESAMPLES,
    bootstrap_seed: int = BOOTSTRAP_SEED,
    margin: float = MARGIN,
    command: str = "",
) -> dict:
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    batches = list(batches)
    if eval_offset < (max(batches) + 1) * n_tune:
        raise ValueError("evaluation samples must not overlap the tuning batches")
    out.mkdir(parents=True, exist_ok=True)
    suite = dev_suite()
    ratio, epsilon = ratio_and_epsilon(suite)
    settings = {"ratio": ratio, "epsilon": epsilon, "budget": budget}
    eval_cases = dev_cases(suite, range(eval_offset, eval_offset + n_eval))

    plan = [("grid", None, batch) for batch in batches]
    plan += [("cem", seed, batches[0]) for seed in seeds]
    plan += [("cem", seeds[0], batch) for batch in batches[1:]]
    runs, iae = [], {}
    for method, seed, batch in plan:
        cases = dev_cases(suite, range(batch * n_tune, (batch + 1) * n_tune))
        run = tune(
            method,
            cases,
            batch=batch,
            seed=seed,
            grid_axes=grid_axes,
            cem_settings=cem_settings,
            **settings,
        )
        run_id = f"{method}-b{batch}" + ("" if seed is None else f"-s{seed}")
        values = evaluate(run.gains, eval_cases, ratio=ratio, epsilon=epsilon)
        iae[run_id] = values
        ok = [value for value in values if value is not None]
        runs.append(
            {
                "run_id": run_id,
                **{k: v for k, v in asdict(run).items() if k != "gains"},
                **asdict(run.gains),
                "eval_n": len(values),
                "eval_failed": len(values) - len(ok),
                "eval_iae": _quartiles(ok),
            }
        )

    grid0 = f"grid-b{batches[0]}"
    cem0 = f"cem-b{batches[0]}-s{seeds[0]}"
    options = {"resamples": resamples, "seed": bootstrap_seed, "margin": margin}
    comparisons = [
        _comparison(
            "C(seed) - B2, batch 0",
            f"cem-b{batches[0]}-s{seed}",
            grid0,
            iae[f"cem-b{batches[0]}-s{seed}"],
            iae[grid0],
            **options,
        )
        for seed in seeds
    ]
    comparisons += [
        _comparison(
            "C - B2, same tuning batch",
            f"cem-b{batch}-s{seeds[0]}",
            f"grid-b{batch}",
            iae[f"cem-b{batch}-s{seeds[0]}"],
            iae[f"grid-b{batch}"],
            **options,
        )
        for batch in batches[1:]
    ]
    comparisons += [
        _comparison(
            "C(seed) - C(first seed): same method, seed only",
            f"cem-b{batches[0]}-s{seed}",
            cem0,
            iae[f"cem-b{batches[0]}-s{seed}"],
            iae[cem0],
            **options,
        )
        for seed in seeds[1:]
    ]
    comparisons += [
        _comparison(
            "B2(batch) - B2(batch 0): same method, tuning batch only",
            f"grid-b{batch}",
            grid0,
            iae[f"grid-b{batch}"],
            iae[grid0],
            **options,
        )
        for batch in batches[1:]
    ]

    seed_runs = [
        run for run in runs if run["method"] == "cem" and run["batch"] == batches[0]
    ]
    pooled = [v for values in iae.values() for v in values if v is not None]
    spread = {
        "cem_over_seeds": {
            key: _quartiles([run[key] for run in seed_runs])
            for key in ("Kp", "Ki", "Kd", "score", "seconds", "failed_candidates")
        }
        | {
            "eval_median_iae": _quartiles(
                [run["eval_iae"]["median"] for run in seed_runs]
            )
        },
        "grid_over_batches": {
            key: _quartiles([run[key] for run in runs if run["method"] == "grid"])
            for key in ("Kp", "Ki", "Kd", "score", "seconds")
        },
    }
    summary = {
        "label": LABEL,
        "started": started,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "command": command,
        "environment": environment(),
        "design": {
            "split": "dev",
            "family": "step",
            "tuning_batches": {b: [b * n_tune, (b + 1) * n_tune - 1] for b in batches},
            "evaluation_samples": [eval_offset, eval_offset + n_eval - 1],
            "budget": budget,
            "grid_axes": list(grid_axes),
            "cem": cem_settings or CEM_SETTINGS,
            "cem_seeds": list(seeds),
            "margin": margin,
            "failure_cap": FAILURE_CAP,
            "failure_cap_count_for_n_eval": failure_cap_count(n_eval),
            "bootstrap_resamples": resamples,
            "bootstrap_seed": bootstrap_seed,
            "percentiles": "numpy.percentile, linear interpolation",
        },
        "pooled_eval_iae_all_runs": _quartiles(pooled),
        "pooled_eval_failures": sum(r["eval_failed"] for r in runs),
        "pooled_eval_episodes": sum(r["eval_n"] for r in runs),
        "pooled_tuning_failed_candidates": sum(r["failed_candidates"] for r in runs),
        "pooled_tuning_candidates": sum(r["candidates"] for r in runs),
        "pooled_tuning_failed_episodes": sum(r["failed_episodes"] for r in runs),
        "pooled_tuning_episodes": sum(r["episodes"] for r in runs),
        "spread": spread,
        "runs": runs,
        "comparisons": comparisons,
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    _write_csv(out / "runs.csv", [_flat(run) for run in runs])
    _write_csv(out / "comparisons.csv", [_flat(row) for row in comparisons])
    with (out / "eval_episodes.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow([f"# {LABEL}"])
        writer.writerow(["run_id", "dev_sample", "iae", "status"])
        for run_id, values in iae.items():
            for index, value in enumerate(values):
                writer.writerow(
                    [
                        run_id,
                        eval_offset + index,
                        "" if value is None else repr(value),
                        "failed" if value is None else "ok",
                    ]
                )
    return summary


def _flat(row: dict, prefix: str = "") -> dict:
    flat = {}
    for key, value in row.items():
        if isinstance(value, dict):
            flat.update(_flat(value, f"{prefix}{key}."))
        else:
            flat[f"{prefix}{key}"] = value
    return flat


def _write_csv(path: Path, rows: list[dict]) -> None:
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as handle:
        handle.write(f"# {LABEL}\n")
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
