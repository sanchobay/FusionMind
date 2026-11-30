"""Synthetic ADR-008 metric and statistics checks."""

from dataclasses import replace
from math import inf

import numpy as np
import pytest
from test_simulation import OpenLoop, episode

from fusionmind.metrics import EpisodeMetrics, measure, step_window
from fusionmind.parameters import ConfigError
from fusionmind.sim.runner import run_episode
from fusionmind.stats import (
    aggregate,
    compare,
    inverted_cdf,
    lower_median,
    paired_bootstrap,
)


def measured(r, y, *, w=None, **changes):
    inputs = episode(r, w=w, x0=r[0])
    trace = run_episode(inputs, OpenLoop(), dt=inputs.dt)
    trace = replace(trace, y_true=np.array(y, dtype=float), **changes)
    window = (
        step_window(inputs.setpoint, inputs.disturbance, minimum=1)
        if r[1] != r[0]
        else None
    )
    return measure(trace, inputs, window, epsilon=1e-9)


def test_t_met_01_04_05_07_true_output_left_riemann_and_applied_command():
    inputs = replace(episode([1, 4, 4], x0=1, u_init=0.5), dt=0.25)
    trace = run_episode(episode([1, 4, 4]), OpenLoop(), dt=1)
    trace = replace(
        trace,
        y_true=np.array([1.0, 1.0, 5.0]),
        y_meas=np.array([9.0, 9.0, 9.0]),
        u_applied=np.array([1.0, 3.0, 2.0]),
        u_cmd=np.array([1.0, 10.0, 2.0]),
        sat=np.array([False, True, False]),
        x_final=1000,
    )
    result = measure(trace, inputs, (1, 3), epsilon=1e-9)
    assert result.iae == 1.0
    assert result.control_tv == 3.5
    assert result.saturation_fraction == 1 / 3


@pytest.mark.parametrize(
    ("r", "y", "overshoot"),
    [
        ([0, 10, 10, 10], [0, 0, 12, 10], 20),
        ([10, 0, 0, 0], [10, 10, -2, 0], 20),
        ([0, 10, 10, 10], [0, 0, 9, 10], 0),
        ([0, 10, 10, 10], [0, 10, 10, 10], None),
    ],
)
def test_t_met_02_signed_overshoot(r, y, overshoot):
    assert measured(r, y).overshoot == overshoot


@pytest.mark.parametrize(
    ("y", "settling", "flag"),
    [
        ([0, 0, 9.9, 10, 10], 1, False),
        ([0, 0, 9.9, 9, 10], 3, False),
        ([0, 0, 9.9, 10, 9], 4, True),
        ([0, 10, 10, 10, 10], None, None),
    ],
)
def test_t_met_03_settling_from_step_and_censoring(y, settling, flag):
    result = measured([0, 10, 10, 10, 10], y)
    assert (result.settling_time, result.not_settled) == (settling, flag)


def test_t_met_08_window_and_disturbance_na():
    r = np.array([0, 0, 2, 2, 2, 3])
    assert step_window(r, [0] * 6, minimum=3) == (2, 5)
    assert step_window(r, [0, 0, 0, 0, 1, 0], minimum=2) == (2, 4)
    for w, length, stochastic in (
        ([0, 1, 0, 0, 0, 0], 1, False),
        ([0, 0, 1, 0, 0, 0], 1, False),
        ([0] * 6, 4, False),
        ([0] * 6, 1, True),
    ):
        with pytest.raises(ConfigError):
            step_window(r, w, minimum=length, stochastic=stochastic)
    result = measured([1, 1, 1], [1, 1, 1.5], w=[0, 0.5, 0])
    assert (result.overshoot, result.settling_time, result.not_settled) == (
        None,
        None,
        None,
    )


@pytest.mark.parametrize("field", ["y_true", "u_cmd", "u_applied", "x_final"])
def test_t_met_08_nonfinite_trajectory_is_failed(field):
    inputs = episode([1, 2, 2])
    trace = run_episode(inputs, OpenLoop(), dt=1)
    bad = float("nan") if field == "x_final" else np.array([1, inf, 2])
    result = measure(replace(trace, **{field: bad}), inputs, (1, 3), 1e-9)
    assert result.failure
    assert all(getattr(result, name) is None for name in EpisodeMetrics.names)


def row(value, *, family="a", status="ok"):
    return {"family": family, "iae": str(value), "status": status}


def test_t_sta_03_04_pairing_and_failures():
    failed = row("failed", status="failed")
    left = {
        ("0",): row(1),
        ("1",): failed,
        ("2",): row(3),
        ("3",): failed,
        ("4",): row("N/A"),
    }
    right = {
        ("0",): row(4),
        ("1",): row(3),
        ("2",): failed,
        ("3",): failed,
        ("4",): row(1),
    }
    comparison = compare(left, right, "iae", resamples=200, seed=13)
    assert comparison["median_delta"] == -3
    assert comparison["n"] == 4 and comparison["omitted_na"] == 1
    assert comparison["both_ok_median_delta"] == -3
    assert comparison["both_ok_ci95"] == [-3, -3]
    assert comparison["failures"] == {
        "left_only_failed": 1,
        "right_only_failed": 1,
        "both_failed": 1,
    }
    assert comparison["failure_list"] == [{"key": ["1"], "delta": "+inf"}]
    totals = aggregate(list(left.values()), "iae")
    assert totals == {
        "n": 4,
        "n_failed": 2,
        "failure_rate": 0.5,
        "n_na": 1,
        "lower_median": 3,
        "ok_lower_median": 1,
    }
    assert (
        compare({("0",): failed}, {("0",): failed}, "iae", resamples=20, seed=0)[
            "median_delta"
        ]
        == 0
    )


def test_t_sta_01_05_order_statistics_and_stratified_counts():
    assert lower_median([-inf, 0, 3, inf]) == 0
    assert inverted_cdf([-inf, 0, 3, inf], 0.025) == -inf
    assert inverted_cdf([-inf, 0, 3, inf], 0.975) == inf
    pairs = [("one", -inf), ("one", -inf), ("two", inf), ("two", inf)]
    # Preserving both stratum counts forces the lower median to -infinity in every draw.
    assert paired_bootstrap(pairs, resamples=80, seed=8) == ["-unbounded"] * 2
    variable = [("a", -3), ("a", 2), ("b", 1), ("b", 8)]
    assert paired_bootstrap(variable, resamples=50, seed=7) == paired_bootstrap(
        variable, resamples=50, seed=7
    )


def test_t_sta_02_synthetic_coverage_sanity():
    rng = np.random.default_rng(87)
    covered = 0
    for seed in range(48):
        pairs = [("a" if i < 24 else "b", v) for i, v in enumerate(rng.normal(size=48))]
        lower, upper = paired_bootstrap(pairs, resamples=160, seed=seed)
        covered += lower <= 0 <= upper
    assert covered >= 40


def test_applicable_step_metric_failures_remain_in_order_statistics():
    failed = {"family": "step", "overshoot": "failed", "status": "failed"}
    valid = {"family": "step", "overshoot": "2.0", "status": "ok"}
    not_applicable = {"family": "pulse", "overshoot": "N/A", "status": "failed"}
    left = {("1",): failed, ("2",): not_applicable}
    right = {("1",): valid, ("2",): not_applicable}

    aggregate_left = aggregate(list(left.values()), "overshoot")
    assert aggregate_left["n"] == aggregate_left["n_failed"] == 1
    assert aggregate_left["n_na"] == 1
    assert aggregate_left["lower_median"] == "+inf"
    result = compare(left, right, "overshoot", resamples=10, seed=17)
    assert result["n"] == result["omitted_na"] == 1
    assert result["median_delta"] == "+inf"
    assert result["ci95"] == ["+unbounded", "+unbounded"]
    assert result["failures"] == {
        "left_only_failed": 1,
        "right_only_failed": 0,
        "both_failed": 0,
    }
