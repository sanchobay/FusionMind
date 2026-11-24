"""Lower-median summaries and family-stratified paired bootstrap (ADR-008)."""

from collections import defaultdict
from math import ceil, inf, isfinite

import numpy as np


def lower_median(values):
    ordered = sorted(values)
    return ordered[(len(ordered) - 1) // 2] if ordered else None


def inverted_cdf(values, q):
    ordered = sorted(values)
    return ordered[max(0, ceil(len(ordered) * q) - 1)]


def paired_bootstrap(pairs, *, resamples, seed):
    """Pairs contain (family, delta); each replicate retains every family count."""
    if not pairs:
        return None
    strata = defaultdict(list)
    for family, delta in pairs:
        strata[family].append(delta)
    groups = [np.asarray(strata[key]) for key in sorted(strata)]
    rng = np.random.default_rng(seed)
    replicates = [
        lower_median(
            np.concatenate(
                [group[rng.integers(len(group), size=len(group))] for group in groups]
            )
        )
        for _ in range(resamples)
    ]
    return [bound(inverted_cdf(replicates, q), interval=True) for q in (0.025, 0.975)]


def bound(value, *, interval=False):
    if value is None:
        return None
    if isfinite(value):
        return float(value)
    return ("-" if value < 0 else "+") + ("unbounded" if interval else "inf")


def aggregate(rows, metric):
    applicable = [row for row in rows if row[metric] != "N/A"]
    successful = [row for row in applicable if row["status"] == "ok"]
    values = [float(row[metric]) for row in successful]
    n_failed = len(applicable) - len(successful)
    result = {
        "n": len(applicable),
        "n_failed": n_failed,
        "failure_rate": n_failed / len(applicable) if applicable else None,
        "lower_median": bound(lower_median(values + [inf] * n_failed)),
        "ok_lower_median": bound(lower_median(values)),
        "n_na": len(rows) - len(applicable),
    }
    if metric == "settling_time":
        result["not_settled_fraction"] = (
            sum(row["not_settled"] == "true" for row in successful) / len(values)
            if values
            else None
        )
    return result


def compare(left, right, metric, *, resamples, seed):
    if left.keys() != right.keys():
        raise ValueError("paired controllers must have identical episode keys")
    pairs, both_ok, failures = [], [], []
    counts = dict.fromkeys(("left_only_failed", "right_only_failed", "both_failed"), 0)
    omissions = 0
    for key in sorted(left):
        lhs, rhs = left[key], right[key]
        if "N/A" in (lhs[metric], rhs[metric]):
            omissions += 1
            continue
        l_failed, r_failed = lhs["status"] == "failed", rhs["status"] == "failed"
        if l_failed and r_failed:
            counts["both_failed"] += 1
        elif l_failed:
            counts["left_only_failed"] += 1
        elif r_failed:
            counts["right_only_failed"] += 1
        if l_failed and r_failed:
            delta = 0.0
        elif l_failed:
            delta = inf
        elif r_failed:
            delta = -inf
        else:
            delta = float(lhs[metric]) - float(rhs[metric])
            both_ok.append((lhs["family"], delta))
        pairs.append((lhs["family"], delta))
        if delta > 0:
            failures.append({"key": list(key), "delta": bound(delta)})
    return {
        "n": len(pairs),
        "omitted_na": omissions,
        "failures": counts,
        "median_delta": bound(lower_median([delta for _, delta in pairs])),
        "ci95": paired_bootstrap(pairs, resamples=resamples, seed=seed),
        "both_ok_median_delta": bound(lower_median([delta for _, delta in both_ok])),
        "both_ok_ci95": paired_bootstrap(both_ok, resamples=resamples, seed=seed),
        "failure_list": failures,
    }
