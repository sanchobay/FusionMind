"""Synthetic dev-only checks for proposed ADR-006 Amendment 2 A2–A6/A10."""

import csv
from dataclasses import replace
from math import inf, nextafter
from pathlib import Path

import numpy as np
import pytest

from fusionmind.config import canonical_json
from fusionmind.controllers.pid import PID
from fusionmind.metrics import EpisodeMetrics
from fusionmind.parameters import ConfigError
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import load_suite
from fusionmind.sim.inputs import EpisodeInputs, EpisodeKey
from fusionmind.tuning import common
from fusionmind.tuning.common import (
    CandidateBudget,
    CandidateResult,
    GainBounds,
    Gains,
    ObjectiveEpisode,
    PIDObjective,
)
from fusionmind.tuning.grid import GridSearch

PROJECT = Path(__file__).resolve().parents[1]
BOUNDS = GainBounds(Gains(0.25, 0, 0), Gains(0.75, 0.25, 0.5))


@pytest.fixture
def dev_suite():
    return load_suite(
        PROJECT / "configs/suites/tier1-v1.toml",
        PROJECT / "configs/parameters/tier1.toml",
    )


@pytest.fixture
def dev_batch(dev_suite):
    suite = dev_suite
    step, pulse = suite.families
    cases = []
    for family, sample in ((pulse, 2), (step, 0), (pulse, 1)):
        key = EpisodeKey(suite.version, suite.split_id("dev"), family.index, sample)
        inputs = sample_episode(family.scenario, key, suite_seed=suite.suite_seed)
        cases.append(ObjectiveEpisode(inputs, suite))
    return cases, suite.epsilon.value, step.scenario.parameters["N"].value


class SyntheticObjective:
    episode_count = 1

    def __init__(self, score, inputs):
        self.score = score
        self.inputs = inputs
        self.calls = []

    def __call__(self, gains, *, runner):
        self.calls.append(gains)
        runner(self.inputs, PID(gains.pid_config(10)), dt=self.inputs.dt)
        return CandidateResult(self.score(gains), self.episode_count)


def test_t_tun_09_grid_is_linear_inclusive_and_lexicographic():
    grid = GridSearch(3, 2, 4)
    points = list(grid.candidates(BOUNDS, 24))
    assert len(points) == len(set(points)) == 24
    assert points == sorted(points)
    assert points[0] == BOUNDS.lower and points[-1] == BOUNDS.upper
    assert [point.Kp for point in points[::8]] == [0.25, 0.5, 0.75]
    assert [point.Ki for point in points[::4]] == [0, 0.25] * 3
    assert [point.Kd for point in points[:4]] == pytest.approx([0, 1 / 6, 1 / 3, 0.5])
    for point in points:
        config = point.pid_config(10)
        assert (config.Kp, config.Ki, config.Kd) == (point.Kp, point.Ki, point.Kd)


@pytest.mark.parametrize(
    "bounds",
    [
        ((0, 0, 0), (1, 1, 1)),
        ((0.2, -0.1, 0), (1, 1, 1)),
        ((0.2, 0, 0), (1, inf, 1)),
        ((0.2, 0, 0), (1, float("nan"), 1)),
        ((0.25, 0, 0), (0.2, 1, 1)),
        ((0.2, 0, 0), (1, 1, 0)),
    ],
)
def test_t_tun_09_invalid_gain_bounds_rejected(bounds):
    with pytest.raises(ConfigError):
        GainBounds(*(Gains(*endpoint) for endpoint in bounds))


def test_t_tun_09_invalid_grid_budget_does_not_call_objective(dev_batch):
    objective = SyntheticObjective(lambda gains: 0, dev_batch[0][0].inputs)
    with pytest.raises(ConfigError, match="product"):
        GridSearch(2, 2, 2).tune(objective, BOUNDS, 9)
    with pytest.raises(ConfigError, match="at least two"):
        GridSearch(1, 2, 2)
    narrow = GainBounds(BOUNDS.lower, Gains(nextafter(0.25, inf), 0.25, 0.5))
    with pytest.raises(ConfigError, match="distinct"):
        GridSearch(3, 2, 2).tune(objective, narrow, 12)
    assert objective.calls == []


def test_b2_reuses_ordered_dev_batch_and_counts_budget_exactly(dev_batch, monkeypatch):
    cases, epsilon, ratio = dev_batch
    ordered = tuple(case.inputs for case in cases)
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    cases.reverse()  # The objective snapshots order at construction.
    actual = common.run_episode
    calls = []

    def recording(inputs, controller, *, dt):
        calls.append((inputs, controller.config))
        return actual(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", recording)
    result = GridSearch(2, 2, 2).tune(objective, BOUNDS, 8)
    assert result.budget_used == 8
    assert result.episodes_used == len(calls) == 24
    assert tuple(inputs for inputs, _ in calls) == ordered * 8
    assert len({id(inputs) for inputs, _ in calls}) == 3
    assert tuple(config for _, config in calls) == tuple(
        record.gains.pid_config(ratio) for record in result.candidates for _ in ordered
    )
    [summary] = result.summary().values()
    assert summary["budget_used"] == 8 and summary["episodes_used"] == 24


def test_objective_is_mean_iae_from_true_output(dev_batch, monkeypatch):
    cases, epsilon, ratio = dev_batch
    actual = common.run_episode
    offsets = {case.inputs.key: float(i) for i, case in enumerate(cases, start=1)}

    def measured(inputs, controller, *, dt):
        trace = actual(inputs, controller, dt=dt)
        offset = offsets[inputs.key]
        return replace(
            trace,
            y_true=inputs.setpoint + offset,
            y_meas=np.zeros(len(inputs.setpoint)),
            x_final=1000.0,
        )

    monkeypatch.setattr(common, "run_episode", measured)
    result = PIDObjective(cases, epsilon=epsilon, ratio=ratio)(BOUNDS.lower)
    expected = sum(
        case.inputs.dt * len(case.inputs.setpoint) * offsets[case.inputs.key]
        for case in cases
    ) / len(cases)
    assert result == CandidateResult(expected, 3)


def test_dev_pid_grid_repeats_identical_diagnostics(dev_batch):
    cases, epsilon, ratio = dev_batch
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    grid = GridSearch(2, 2, 2)
    first = grid.tune(objective, BOUNDS, 8)
    second = grid.tune(objective, BOUNDS, 8)
    assert all(record.result.failure_count == 0 for record in first.candidates)
    assert first == second
    assert first.candidate_log_csv() == second.candidate_log_csv()


def test_b2_counts_raising_and_nonfinite_episodes_without_short_circuit(
    dev_batch, monkeypatch
):
    cases, epsilon, ratio = dev_batch
    actual = common.run_episode
    first, second, last = [case.inputs.key for case in cases]
    seen = []

    def failing(inputs, controller, *, dt):
        seen.append(inputs.key)
        if controller.config.Kp == BOUNDS.lower.Kp and inputs.key == first:
            raise ArithmeticError("injected failure")
        trace = actual(inputs, controller, dt=dt)
        if controller.config.Kp == BOUNDS.lower.Kp and inputs.key == second:
            return replace(trace, x_final=float("nan"))
        return trace

    monkeypatch.setattr(common, "run_episode", failing)
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    result = GridSearch(2, 2, 2).tune(objective, BOUNDS, 8)
    assert seen == [first, second, last] * 8
    assert result.budget_used == 8 and result.episodes_used == 24
    failed = [
        record.result for record in result.candidates if record.result.failure_count
    ]
    assert len(failed) == 4
    assert all(
        item.score == inf
        and item.failure_count == 2
        and item.episodes_used == 3
        and "ArithmeticError: injected failure" in item.first_failure
        for item in failed
    )
    assert result.selected.gains.Kp == BOUNDS.upper.Kp
    rows = list(csv.DictReader(result.candidate_log_csv().decode().splitlines()))
    assert len(rows) == 8
    assert [row["candidate_index"] for row in rows] == [str(i) for i in range(8)]
    assert all(row["tuner"] == "B2" for row in rows)
    assert all(row["J"] == "+inf" and row["failure_count"] == "2" for row in rows[:4])


def test_b2_finds_evaluated_optimum_of_synthetic_objective_deterministically(dev_batch):
    optimum = Gains(0.5, 0.25, 0.25)
    objective = SyntheticObjective(
        lambda g: (
            (g.Kp - optimum.Kp) ** 2
            + (g.Ki - optimum.Ki) ** 2
            + (g.Kd - optimum.Kd) ** 2
        ),
        dev_batch[0][0].inputs,
    )
    grid = GridSearch(3, 2, 3)
    first = grid.tune(objective, BOUNDS, 18, seed=100)
    second = grid.tune(objective, BOUNDS, 18, seed=200)
    assert first.selected.gains == optimum and first.selected.result.score == 0
    assert first.selection_is_finite and first.require_finite_selection() == optimum
    assert any(first.selected is record for record in first.candidates)
    assert first == second
    assert first.candidate_log_csv() == second.candidate_log_csv()
    assert canonical_json(first.summary()) == canonical_json(second.summary())
    expected = [record.gains for record in first.candidates]
    assert objective.calls == expected * 2


def test_shared_budget_tie_rule_and_budget_overrun_guard(dev_batch):
    objective = SyntheticObjective(lambda gains: 5.0, dev_batch[0][0].inputs)
    budget = CandidateBudget("B2", objective, 2)
    with pytest.raises(ConfigError, match="not fully used"):
        budget.finish()
    budget.evaluate(BOUNDS.upper)
    budget.evaluate(BOUNDS.lower)
    with pytest.raises(ConfigError, match="exhausted"):
        budget.evaluate(BOUNDS.upper)
    result = budget.finish()
    assert result.selected.candidate_index == 1
    assert result.selected.gains == BOUNDS.lower
    assert objective.calls == [BOUNDS.upper, BOUNDS.lower]


def test_all_failed_grid_preserves_budget_and_serializes_diagnostic_infinity(
    dev_batch, monkeypatch
):
    cases, epsilon, ratio = dev_batch

    def failing(inputs, controller, *, dt):
        raise RuntimeError("synthetic episode failure")

    monkeypatch.setattr(common, "run_episode", failing)
    result = GridSearch(2, 2, 2).tune(
        PIDObjective(cases, epsilon=epsilon, ratio=ratio), BOUNDS, 8
    )
    assert result.budget_used == 8 and result.episodes_used == 24
    assert result.selected.gains == BOUNDS.lower
    assert result.selected.result.failure_count == 3
    assert result.selected.result.score == inf
    assert b'"J":"+inf"' in canonical_json(result.summary())
    assert not result.selection_is_finite
    assert result.summary()["B2"]["selection_is_finite"] is False
    with pytest.raises(ConfigError, match="non-finite selection"):
        result.require_finite_selection()


@pytest.mark.parametrize("protected_id", [1, 2, 7])
def test_preliminary_objective_rejects_protected_keys(
    dev_batch, dev_suite, protected_id
):
    cases, epsilon, ratio = dev_batch
    inputs: EpisodeInputs = cases[0].inputs
    protected = ObjectiveEpisode(
        replace(inputs, key=replace(inputs.key, split_id=protected_id)), dev_suite
    )
    with pytest.raises(ConfigError, match="only dev"):
        PIDObjective([*cases, protected], epsilon=epsilon, ratio=ratio)


def test_invalid_pid_candidate_aborts_before_simulation(dev_batch, monkeypatch):
    cases, epsilon, ratio = dev_batch
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)

    def forbidden(*args, **kwargs):
        pytest.fail("invalid PID reached the runner")

    monkeypatch.setattr(common, "run_episode", forbidden)
    with pytest.raises(ConfigError, match="derived PID time constants"):
        objective(Gains(1e-300, 1, 1e100))


def test_budget_detects_short_batch_even_when_objective_reports_expected_count(
    dev_batch, monkeypatch
):
    case = dev_batch[0][0]
    actual = common.run_episode
    observed = []

    def recording(inputs, controller, *, dt):
        observed.append(inputs.key)
        return actual(inputs, controller, dt=dt)

    class IncompleteObjective:
        episode_count = 2

        def __call__(self, gains, *, runner):
            runner(case.inputs, PID(gains.pid_config(10)), dt=case.inputs.dt)
            return CandidateResult(1, 2)  # Incorrectly claims the full batch ran.

    monkeypatch.setattr(common, "run_episode", recording)
    budget = CandidateBudget("B2", IncompleteObjective(), 1)
    with pytest.raises(ConfigError, match="full ordered batch"):
        budget.evaluate(BOUNDS.lower)
    assert observed == [case.inputs.key]
    with pytest.raises(ConfigError, match="not fully used"):
        budget.finish()


def test_objective_result_counts_calls_separately_from_declared_batch_size(dev_batch):
    cases, epsilon, ratio = dev_batch

    class IncorrectBatchSize(PIDObjective):
        @property
        def episode_count(self):
            return 3

    objective = IncorrectBatchSize(cases[:1], epsilon=epsilon, ratio=ratio)
    candidate = objective(BOUNDS.lower)
    assert candidate.episodes_used == 1 and objective.episode_count == 3
    with pytest.raises(ConfigError, match="full ordered batch"):
        CandidateBudget("B2", objective, 1).evaluate(BOUNDS.lower)


def test_grid_interior_is_bit_exact_to_proposed_a2_expression():
    lo, hi = 0.19, 0.975
    bounds = GainBounds(Gains(lo, 0.01, 0.19), Gains(hi, 0.8, 0.975))
    counts = (10, 7, 10)
    points = list(GridSearch(*counts).candidates(bounds, 700))
    for axis, endpoint, count in zip(
        ("Kp", "Ki", "Kd"), ((lo, hi), (0.01, 0.8), (0.19, 0.975)), counts, strict=True
    ):
        lower, upper = endpoint
        expected = [
            lower,
            *(lower + i * (upper - lower) / (count - 1) for i in range(1, count - 1)),
            upper,
        ]
        actual = sorted({getattr(point, axis) for point in points})
        assert [value.hex() for value in actual] == [value.hex() for value in expected]
    assert points[3 * counts[1] * counts[2]].Kp.hex() == "0x1.ce81b4e81b4e7p-2"


def test_objective_episode_derives_step_window_from_suite(dev_batch, dev_suite):
    cases, _, _ = dev_batch
    assert cases[0].window is None
    assert cases[1].window == dev_suite.families[0].window
    with pytest.raises(TypeError):
        ObjectiveEpisode(cases[1].inputs, dev_suite, window=(1, 6))


def test_objective_episode_rejects_a_step_trace_labelled_as_disturbance(
    dev_batch, dev_suite
):
    inputs = dev_batch[0][1].inputs
    pulse = dev_suite.families[1]
    with pytest.raises(ConfigError, match="constant setpoint"):
        ObjectiveEpisode(
            replace(inputs, key=replace(inputs.key, scenario_index=pulse.index)),
            dev_suite,
        )


@pytest.mark.parametrize(
    "change", ["constant", "too_short", "shift", "early_disturbance"]
)
def test_objective_episode_rejects_invalid_or_mismatched_windows(
    dev_batch, dev_suite, change
):
    inputs = dev_batch[0][1].inputs
    if change == "constant":
        modified = replace(
            inputs, setpoint=np.full(len(inputs.setpoint), inputs.setpoint[0])
        )
        error = "requires a setpoint change"
    elif change == "too_short":
        target = np.full(len(inputs.setpoint), inputs.setpoint[0])
        target[-1] = inputs.setpoint[-1]
        modified = replace(inputs, setpoint=target)
        error = "shorter than L_min"
    elif change == "shift":
        modified = replace(
            inputs, setpoint=np.r_[inputs.setpoint[0], inputs.setpoint[:-1]]
        )
        error = "does not match the suite family"
    else:
        disturbance = inputs.disturbance.copy()
        disturbance[0] = 1.0
        modified = replace(inputs, disturbance=disturbance)
        error = "disturbance before"
    with pytest.raises(ConfigError, match=error):
        ObjectiveEpisode(modified, dev_suite)


@pytest.mark.parametrize("duplicate", [False, True], ids=["empty", "duplicate"])
def test_objective_refuses_empty_or_duplicate_keys(dev_batch, duplicate):
    cases, epsilon, ratio = dev_batch
    batch = [cases[0], cases[0]] if duplicate else []
    with pytest.raises(ConfigError, match="nonempty batch of unique"):
        PIDObjective(batch, epsilon=epsilon, ratio=ratio)


def test_objective_average_handles_sum_overflow(dev_batch, monkeypatch):
    cases, epsilon, ratio = dev_batch
    values = iter([9e307, 1.5e308])

    def measure_large(*args):
        return EpisodeMetrics(iae=next(values))

    monkeypatch.setattr(common, "measure", measure_large)
    result = PIDObjective(cases[:2], epsilon=epsilon, ratio=ratio)(BOUNDS.lower)
    assert result == CandidateResult(1.2e308, 2)


def test_successful_candidate_csv_contains_exact_gains_and_score(dev_batch):
    bounds = GainBounds(Gains(0.19, 0, 0.01), Gains(0.975, 0.5, 0.8))
    objective = SyntheticObjective(
        lambda g: (g.Kp + g.Ki) * g.Kd, dev_batch[0][0].inputs
    )
    result = GridSearch(10, 2, 2).tune(objective, bounds, 40)
    rows = list(csv.DictReader(result.candidate_log_csv().decode().splitlines()))
    assert len(rows) == 40
    for row, record in zip(rows, result.candidates, strict=True):
        assert row == {
            "tuner": "B2",
            "candidate_index": str(record.candidate_index),
            "Kp": repr(record.gains.Kp),
            "Ki": repr(record.gains.Ki),
            "Kd": repr(record.gains.Kd),
            "J": repr((record.gains.Kp + record.gains.Ki) * record.gains.Kd),
            "failure_count": "0",
            "first_failure": "",
        }
