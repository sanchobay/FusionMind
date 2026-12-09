"""WIS-19: four-outcome rule (proposed ADR-007 Part B) and dev-only analysis runs.

Dev split and synthetic numbers only: dev split · preliminary · not the preregistered test.
"""

from math import inf, nan

import pytest

from fusionmind.sim.inputs import DEV_SPLIT_ID
from fusionmind_devanalysis.analysis import run_analysis
from fusionmind_devanalysis.decision import (
    CEM_BETTER,
    FAILURE_CAP,
    GRID_BETTER,
    MARGIN,
    NO_PRACTICAL_DIFFERENCE,
    OUTCOMES,
    PRIMARY_N,
    UNCLEAR,
    decide,
    decide_from_iae,
    failure_cap_count,
    paired_deltas,
)
from fusionmind_devanalysis.devruns import (
    dev_cases,
    dev_suite,
    evaluate,
    ratio_and_epsilon,
    tune,
)

OK = {"c_only": 0, "b_only": 0, "both": 0}


def test_constants_follow_the_proposal():
    assert (MARGIN, FAILURE_CAP, PRIMARY_N) == (0.5, 0.05, 400)
    assert OUTCOMES == (CEM_BETTER, GRID_BETTER, NO_PRACTICAL_DIFFERENCE, UNCLEAR)
    # "If c+j > 20 or b+j > 20 of 400 ... Exactly 20 passes."
    assert failure_cap_count(PRIMARY_N) == 20
    assert failure_cap_count(32) == 1
    assert failure_cap_count(19) == 0


@pytest.mark.parametrize(
    ("lower", "upper", "outcome", "rule"),
    [
        (-2.0, -0.5000001, CEM_BETTER, 3),
        (-2.0, -0.5, UNCLEAR, 6),  # endpoint exactly on the margin
        (0.5000001, 2.0, GRID_BETTER, 4),
        (0.5, 2.0, UNCLEAR, 6),
        (-0.49, 0.49, NO_PRACTICAL_DIFFERENCE, 5),
        (-0.5, 0.4, UNCLEAR, 6),
        (-0.4, 0.5, UNCLEAR, 6),
        (0.0, 0.0, NO_PRACTICAL_DIFFERENCE, 5),  # equality
        (-0.6, 0.6, UNCLEAR, 6),  # interval wider than both margins
        (-0.9, -0.1, UNCLEAR, 6),  # favours C but crosses -margin
    ],
)
def test_margin_boundaries(lower, upper, outcome, rule):
    decision = decide(lower, upper, **OK)
    assert (decision.outcome, decision.rule) == (outcome, rule)


def test_sign_negative_delta_favours_cross_entropy():
    assert decide(-1.2, -0.8, **OK).outcome == CEM_BETTER
    assert decide(0.8, 1.2, **OK).outcome == GRID_BETTER


@pytest.mark.parametrize("failures", [20, 21])
def test_failure_cap_is_inclusive_at_twenty_of_four_hundred(failures):
    cem_only = decide(-1.0, -0.8, c_only=failures, b_only=failures, both=0)
    shared = decide(-1.0, -0.8, c_only=0, b_only=0, both=failures)
    if failures == 20:
        assert cem_only.outcome == shared.outcome == CEM_BETTER
    else:
        assert cem_only.outcome == shared.outcome == UNCLEAR
        assert cem_only.rule == shared.rule == 1
        assert cem_only.over_cap == shared.over_cap == ("cross-entropy", "grid")


def test_cap_names_only_the_controller_over_it_and_precedes_the_interval():
    decision = decide(None, None, c_only=0, b_only=21, both=0)
    assert (decision.outcome, decision.rule, decision.over_cap) == (
        UNCLEAR,
        1,
        ("grid",),
    )
    assert decide(-1.0, -0.8, c_only=1, b_only=0, both=20).over_cap == (
        "cross-entropy",
    )


def test_iae_winner_with_more_exclusive_failures_is_unclear():
    assert decide(-1.0, -0.8, c_only=3, b_only=2, both=0).outcome == UNCLEAR
    assert decide(0.8, 1.0, c_only=2, b_only=3, both=0).outcome == UNCLEAR
    # Equal exclusive counts satisfy the safeguard.
    assert decide(-1.0, -0.8, c_only=3, b_only=3, both=5).outcome == CEM_BETTER


@pytest.mark.parametrize(
    "bad", [None, nan, inf, -inf, "+unbounded", "-unbounded", True]
)
def test_missing_nan_or_unbounded_endpoint_is_unclear(bad):
    assert decide(bad, 0.1, **OK).rule == 2
    assert decide(-0.1, bad, **OK).outcome == UNCLEAR


@pytest.mark.parametrize(
    "kwargs",
    [
        {"c_only": -1, "b_only": 0, "both": 0},
        {"c_only": 300, "b_only": 101, "both": 0},
        {"c_only": 0, "b_only": 0, "both": 0, "n": 0},
        {"c_only": 0, "b_only": 0, "both": 0, "margin": 0},
        {"c_only": 0, "b_only": 0, "both": 0, "cap": 1.0},
    ],
)
def test_invalid_inputs_raise(kwargs):
    with pytest.raises(ValueError):
        decide(-0.1, 0.1, **kwargs)


def test_reversed_interval_and_non_integer_counts_raise():
    with pytest.raises(ValueError):
        decide(0.3, -0.3, **OK)
    with pytest.raises(TypeError):
        decide(-0.1, 0.1, c_only=1.0, b_only=0, both=0)
    with pytest.raises(TypeError):
        decide(-0.1, 0.1, c_only=True, b_only=0, both=0)


def test_paired_encoding_counts_failures():
    deltas, c, b, j = paired_deltas([1.0, None, 2.0, nan], [0.5, 1.0, None, None])
    assert deltas == [0.5, inf, -inf, 0.0]
    assert (c, b, j) == (1, 1, 1)
    with pytest.raises(ValueError):
        paired_deltas([1.0], [])


def test_decide_from_iae_sign_and_empty():
    grid = [5.0 + 0.01 * i for i in range(40)]
    better = decide_from_iae([g - 1.0 for g in grid], grid, resamples=199)
    worse = decide_from_iae(grid, [g - 1.0 for g in grid], resamples=199)
    same = decide_from_iae(grid, grid, resamples=199)
    assert (
        better.decision.outcome == CEM_BETTER
        and better.median_delta == pytest.approx(-1.0)
    )
    assert worse.decision.outcome == GRID_BETTER
    assert same.decision.outcome == NO_PRACTICAL_DIFFERENCE
    assert decide_from_iae([], []).decision.outcome == UNCLEAR


def test_decide_from_iae_one_sided_failures_give_unbounded_interval():
    # Over half the pairs are C-only failures: the median and its CI are +inf.
    c = [None] * 3 + [1.0] * 2
    summary = decide_from_iae(c, [1.0] * 5, resamples=99)
    assert summary.median_delta == "+inf"
    assert summary.decision.rule == 1  # 3 of 5 exceeds the 5% cap first


@pytest.fixture(scope="module")
def suite():
    return dev_suite()


def test_dev_cases_use_only_the_dev_split(suite):
    cases = dev_cases(suite, range(3))
    assert {case.inputs.key.split_id for case in cases} == {DEV_SPLIT_ID}
    assert [case.inputs.key.sample_index for case in cases] == [0, 1, 2]


def test_dev_tuning_is_reproducible_and_grid_is_deterministic(suite):
    ratio, epsilon = ratio_and_epsilon(suite)
    cases = dev_cases(suite, range(4))
    options = {"ratio": ratio, "epsilon": epsilon, "batch": 0, "budget": 8}
    grid = [tune("grid", cases, grid_axes=(2, 2, 2), **options) for _ in range(2)]
    assert grid[0].gains == grid[1].gains and grid[0].candidates == 8
    cem = {"population_size": 4, "elite_count": 2, "sigma0": 0.25, "sigma_min": 0.02}
    runs = [tune("cem", cases, seed=7, cem_settings=cem, **options) for _ in range(2)]
    assert runs[0].gains == runs[1].gains and runs[0].score == runs[1].score
    values = evaluate(runs[0].gains, cases, ratio=ratio, epsilon=epsilon)
    assert len(values) == 4 and all(value is not None for value in values)
    assert sum(values) / 4 == pytest.approx(runs[0].score)


def test_small_analysis_writes_labelled_logs(tmp_path):
    summary = run_analysis(
        tmp_path,
        seeds=(1, 2),
        batches=range(2),
        n_tune=2,
        n_eval=4,
        eval_offset=100,
        budget=8,
        grid_axes=(2, 2, 2),
        cem_settings={
            "population_size": 4,
            "elite_count": 2,
            "sigma0": 0.25,
            "sigma_min": 0.02,
        },
        resamples=19,
    )
    assert summary["label"] == "dev split · preliminary · not the preregistered test"
    assert len(summary["runs"]) == 5 and len(summary["comparisons"]) == 5
    for name in ("summary.json", "runs.csv", "comparisons.csv", "eval_episodes.csv"):
        text = (tmp_path / name).read_text(encoding="utf-8")
        assert "not the preregistered test" in text
    with pytest.raises(ValueError, match="overlap"):
        run_analysis(tmp_path, batches=range(2), n_tune=2, eval_offset=3)
