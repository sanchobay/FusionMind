"""Exploratory search: contract checks with synthetic objectives and dev inputs only."""

import csv
import inspect
from dataclasses import FrozenInstanceError, is_dataclass
from math import inf, nextafter, pi, sqrt

import numpy as np
import pytest
import test_preliminary_tuning as tuning_fixtures

from fusionmind.config import canonical_json
from fusionmind.controllers.pid import PID
from fusionmind.parameters import ConfigError
from fusionmind.tuning import common
from fusionmind.tuning.cem import CEM
from fusionmind.tuning.common import (
    CandidateResult,
    GainBounds,
    Gains,
    PIDObjective,
    TuningResult,
)
from fusionmind.tuning.grid import GridSearch
from fusionmind_exploratory import bayes
from fusionmind_exploratory.bayes import FALLBACK, INITIAL, MODEL, BayesSearch

BOUNDS = tuning_fixtures.BOUNDS
dev_batch = tuning_fixtures.dev_batch
dev_suite = tuning_fixtures.dev_suite
NAMES = ("Kp", "Ki", "Kd")


class ScoredObjective:
    episode_count = 1

    def __init__(self, case, score):
        self.case = case
        self.score = score
        self.calls = []

    def __call__(self, gains, *, runner):
        self.calls.append(gains)
        runner(self.case.inputs, PID(gains.pid_config(10)), dt=self.case.inputs.dt)
        score = self.score(gains)
        if score == inf:
            return CandidateResult(inf, 1, 1, "synthetic failed episode")
        return CandidateResult(score, 1)


def unit(gains, bounds=BOUNDS):
    return np.array(
        [
            (getattr(gains, name) - getattr(bounds.lower, name))
            / (getattr(bounds.upper, name) - getattr(bounds.lower, name))
            for name in NAMES
        ]
    )


def bowl(*centre):
    return lambda gains: float(((unit(gains) - np.array(centre)) ** 2).sum())


def in_bounds(gains, bounds=BOUNDS):
    return all(
        getattr(bounds.lower, name)
        <= getattr(gains, name)
        <= getattr(bounds.upper, name)
        for name in NAMES
    )


@pytest.mark.parametrize("centre", [(0.38, 0.34, 0.64), (0.0, 0.0, 0.0)])
@pytest.mark.parametrize("seed", [1, 37])
def test_search_reaches_the_neighbourhood_of_a_synthetic_minimum(
    dev_batch, centre, seed
):
    objective = ScoredObjective(dev_batch[0][0], bowl(*centre))
    result = BayesSearch().tune(objective, BOUNDS, 40, seed)
    selected = result.require_finite_selection()
    # Stated budget: 40 evaluations, of which 8 are the initial random points.
    assert np.abs(unit(selected) - np.array(centre)).max() < 0.05
    initial = min(record.result.score for record in result.candidates[:8])
    assert result.selected.result.score < initial / 10
    assert result.budget_used == result.episodes_used == len(objective.calls) == 40
    assert all(in_bounds(record.gains) for record in result.candidates)


def test_candidates_stay_in_bounds_when_the_minimum_lies_outside(dev_batch):
    objective = ScoredObjective(dev_batch[0][0], bowl(1.4, -0.3, 0.5))
    result = BayesSearch().tune(objective, BOUNDS, 24, seed=5)
    assert result.budget_used == len(objective.calls) == 24
    assert all(in_bounds(record.gains) for record in result.candidates)
    assert len({record.gains for record in result.candidates}) == 24
    nearest = unit(result.selected.gains)
    assert nearest[0] > 0.95 and nearest[1] < 0.05 and abs(nearest[2] - 0.5) < 0.05


def test_same_seed_gives_identical_logs_and_another_seed_differs(dev_batch):
    objective = ScoredObjective(dev_batch[0][0], bowl(0.38, 0.34, 0.64))
    method = BayesSearch()
    first = method.tune(objective, BOUNDS, 24, seed=37)
    repeated = method.tune(objective, BOUNDS, 24, seed=37)
    other = method.tune(objective, BOUNDS, 24, seed=38)
    assert first == repeated
    assert first.candidate_log_csv() == repeated.candidate_log_csv()
    assert canonical_json(first.summary()) == canonical_json(repeated.summary())
    assert first.candidate_log_csv() != other.candidate_log_csv()
    assert [record.gains for record in first.candidates] != [
        record.gains for record in other.candidates
    ]


def test_one_generator_from_the_seed_and_no_global_random_state(dev_batch, monkeypatch):
    actual = np.random.default_rng
    seeds = []

    def recording(seed):
        seeds.append(seed)
        return actual(seed)

    monkeypatch.setattr(bayes.np.random, "default_rng", recording)
    objective = ScoredObjective(dev_batch[0][0], bowl(0.5, 0.5, 0.5))
    legacy_state = np.random.get_state()
    BayesSearch().tune(objective, BOUNDS, 12, seed=99)
    assert seeds == [99]
    # The legacy global generator is neither read nor advanced.
    after = np.random.get_state()
    assert after[0] == legacy_state[0] and after[2:] == legacy_state[2:]
    np.testing.assert_array_equal(after[1], legacy_state[1])


def test_failed_candidates_count_and_the_search_continues(dev_batch):
    def score(gains):
        return inf if unit(gains)[2] > 0.5 else bowl(0.3, 0.6, 0.2)(gains)

    objective = ScoredObjective(dev_batch[0][0], score)
    result = BayesSearch().tune(objective, BOUNDS, 48, seed=3)
    failed = [record for record in result.candidates if record.result.score == inf]
    assert failed and len(failed) < 48
    assert all(record.result.failure_count == 1 for record in failed)
    assert result.budget_used == result.episodes_used == len(objective.calls) == 48
    assert result.selection_is_finite
    # Half of the box fails here, so the search comes close more slowly than on a
    # plain bowl: hence the larger budget and the wider neighbourhood.
    assert np.abs(unit(result.selected.gains) - [0.3, 0.6, 0.2]).max() < 0.15
    rows = list(csv.DictReader(result.candidate_log_csv().decode().splitlines()))
    assert [row["J"] == "+inf" for row in rows] == [
        record.result.score == inf for record in result.candidates
    ]
    assert {row["tuner"] for row in rows} == {"exploratory_bayes"}


def test_all_failed_candidates_keep_the_budget_and_the_core_tie_rule(dev_batch):
    objective = ScoredObjective(dev_batch[0][0], lambda gains: inf)
    result = BayesSearch().tune(objective, BOUNDS, 14, seed=2)
    assert result.budget_used == len(objective.calls) == 14
    assert not result.selection_is_finite
    assert result.selected.gains == min(record.gains for record in result.candidates)
    assert [record.iteration for record in result.candidates] == [INITIAL] * 8 + [
        MODEL
    ] * 6
    with pytest.raises(ConfigError, match="non-finite"):
        result.require_finite_selection()


def test_failed_scores_enter_the_model_as_a_finite_penalty():
    targets = bayes._targets([1.0, inf, 3.0, inf])
    assert np.isfinite(targets).all()
    assert targets[1] == targets[3] > targets[2] > targets[0]
    assert targets.mean() == pytest.approx(0) and targets.std() == pytest.approx(1)
    equal = bayes._targets([2.0, 2.0, inf])
    assert np.isfinite(equal).all() and equal[2] > equal[0] == equal[1]
    np.testing.assert_array_equal(bayes._targets([inf, inf]), [0.0, 0.0])
    np.testing.assert_array_equal(bayes._targets([4.0, 4.0]), [0.0, 0.0])
    assert bayes._targets([1e308, 1.7e308, inf]) is None


def test_single_initial_point_and_identical_scores(dev_batch):
    objective = ScoredObjective(dev_batch[0][0], lambda gains: 5.0)
    result = BayesSearch(initial_points=1).tune(objective, BOUNDS, 6, seed=4)
    assert [record.iteration for record in result.candidates] == [INITIAL] + [MODEL] * 5
    assert len({record.gains for record in result.candidates}) == 6
    assert result.selected is min(result.candidates, key=lambda record: record.rank)
    assert result.selected.gains == min(record.gains for record in result.candidates)


def test_cholesky_failure_raises_jitter_then_falls_back_and_logs_it(
    dev_batch, monkeypatch
):
    actual = np.linalg.cholesky
    added = []

    def failing(matrix):
        added.append(matrix[0, 0] - 1.0)
        raise np.linalg.LinAlgError("synthetic failure")

    method = BayesSearch(initial_points=3, length_scales=(0.2, 0.4), jitter=1e-6)
    objective = ScoredObjective(dev_batch[0][0], bowl(0.5, 0.5, 0.5))
    monkeypatch.setattr(bayes.np.linalg, "cholesky", failing)
    result = method.tune(objective, BOUNDS, 6, seed=8)
    assert [record.iteration for record in result.candidates] == [INITIAL] * 3 + [
        FALLBACK
    ] * 3
    assert result.budget_used == len(objective.calls) == 6
    assert len({record.gains for record in result.candidates}) == 6
    # Per fit: two length scales, each tried with 1, 10, 100 and 1000 times the jitter.
    assert len(added) == 3 * 2 * 4
    np.testing.assert_allclose(added[:4], [1e-6, 1e-5, 1e-4, 1e-3], rtol=1e-6)

    def needs_more_jitter(matrix):
        if matrix[0, 0] - 1.0 < 5e-5:
            raise np.linalg.LinAlgError("synthetic failure")
        return actual(matrix)

    monkeypatch.setattr(bayes.np.linalg, "cholesky", needs_more_jitter)
    recovered = method.tune(objective, BOUNDS, 6, seed=8)
    assert [record.iteration for record in recovered.candidates] == [INITIAL] * 3 + [
        MODEL
    ] * 3


def test_repeated_settings_are_avoided_while_untried_ones_remain(dev_batch):
    # Each gain has exactly two representable values, so the box holds 8 settings.
    lower = Gains(0.25, 0.125, 0.5)
    narrow = GainBounds(
        lower, Gains(*(nextafter(value, inf) for value in (0.25, 0.125, 0.5)))
    )
    objective = ScoredObjective(dev_batch[0][0], lambda gains: gains.Kp + gains.Kd)
    method = BayesSearch(initial_points=2)
    exact = method.tune(objective, narrow, 8, seed=6)
    assert len({record.gains for record in exact.candidates}) == 8
    longer = method.tune(objective, narrow, 12, seed=6)
    assert longer.budget_used == 12
    assert len({record.gains for record in longer.candidates[:8]}) == 8
    assert all(in_bounds(record.gains, narrow) for record in longer.candidates)
    assert longer.selected.gains == lower


@pytest.mark.parametrize(
    "settings",
    [
        {"initial_points": 0},
        {"initial_points": -1},
        {"initial_points": True},
        {"initial_points": 2.5},
        {"acquisition_candidates": 0},
        {"acquisition_candidates": 1.0},
        {"length_scales": ()},
        {"length_scales": 0.2},
        {"length_scales": "0.2"},
        {"length_scales": (0.2, 0.2)},
        {"length_scales": (0.0,)},
        {"length_scales": (-0.1, 0.2)},
        {"length_scales": (0.2, inf)},
        {"length_scales": (0.2, float("nan"))},
        {"jitter": 0},
        {"jitter": -1e-6},
        {"jitter": inf},
        {"jitter": float("nan")},
        {"jitter": True},
    ],
)
def test_invalid_settings_are_refused(settings):
    with pytest.raises(ConfigError):
        BayesSearch(**settings)


@pytest.mark.parametrize(
    ("limit", "seed"),
    [(0, 7), (7, 7), (-8, 7), (True, 7), (8.0, 7), (8, -1), (8, True), (8, None)],
)
def test_invalid_budget_or_seed_is_refused_before_any_evaluation(
    dev_batch, limit, seed
):
    with pytest.raises(ConfigError):
        BayesSearch().tune(None, BOUNDS, limit, seed)
    objective = ScoredObjective(dev_batch[0][0], lambda gains: 0.0)
    with pytest.raises(ConfigError):
        BayesSearch().tune(objective, BOUNDS, limit, seed)
    assert objective.calls == []


def test_same_structural_contract_as_the_core_tuners(dev_batch):
    expected = ["self", "objective", "bounds", "budget_candidates", "seed"]
    for tuner in (GridSearch, CEM, BayesSearch):
        assert list(inspect.signature(tuner.tune).parameters) == expected
        assert isinstance(tuner.name, str) and is_dataclass(tuner)
    assert BayesSearch.name not in {GridSearch.name, CEM.name, "B1", "C_nom"}
    method = BayesSearch(length_scales=[0.2, 0.4])
    assert method.length_scales == (0.2, 0.4)
    with pytest.raises(FrozenInstanceError):
        method.jitter = 1.0
    objective = ScoredObjective(dev_batch[0][0], bowl(0.5, 0.5, 0.5))
    result = method.tune(objective, BOUNDS, 10, seed=1)
    assert type(result) is TuningResult and result.tuner == "exploratory_bayes"
    assert [record.candidate_index for record in result.candidates] == list(range(10))
    assert result.selected is min(result.candidates, key=lambda record: record.rank)
    assert list(result.summary()) == ["exploratory_bayes"]


def test_dev_objective_uses_the_shared_budget_runner_in_batch_order(
    dev_batch, monkeypatch
):
    cases, epsilon, ratio = dev_batch
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    source_runner = common.run_episode
    calls = []

    def recording(inputs, controller, *, dt):
        calls.append(inputs)
        return source_runner(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", recording)
    first = BayesSearch().tune(objective, BOUNDS, 12, seed=37)
    assert tuple(calls) == tuple(case.inputs for case in cases) * 12
    assert first.budget_used == 12 and first.episodes_used == 36
    assert all(record.result.failure_count == 0 for record in first.candidates)
    assert all(in_bounds(record.gains) for record in first.candidates)
    assert first.selection_is_finite
    repeated = BayesSearch().tune(objective, BOUNDS, 12, seed=37)
    assert first == repeated
    assert first.candidate_log_csv() == repeated.candidate_log_csv()


def test_expected_improvement_and_kernel_values():
    gain = bayes._expected_improvement(
        np.array([0.0, 0.0, -1.0, 1.0, 50.0]), np.array([0.0, 1.0, 0.0, 0.0, 1.0]), 0.0
    )
    np.testing.assert_allclose(gain, [0, 1 / sqrt(2 * pi), 1, 0, 0], atol=1e-15)
    points = np.array([[0.0, 0.0, 0.0], [0.3, 0.0, 0.4], [1.0, 1.0, 1.0]])
    kernel = bayes._kernel(points, points, 0.5)
    np.testing.assert_allclose(np.diag(kernel), 1.0, rtol=1e-14, atol=0)
    np.testing.assert_allclose(kernel, kernel.T, rtol=1e-14, atol=0)
    r = sqrt(5) * 0.5 / 0.5
    assert kernel[0, 1] == pytest.approx((1 + r + r * r / 3) * np.exp(-r))
    assert kernel[0, 1] > kernel[0, 2] > 0
    np.linalg.cholesky(kernel)


def test_model_fit_and_ranking_match_an_independent_computation():
    rng = np.random.default_rng(3)
    x = rng.random((12, 3))
    y = bayes._targets(list(((x - 0.4) ** 2).sum(axis=1)))
    method = BayesSearch()
    scale, lower, weights = method._fit(x, y)
    evidence = {}
    for candidate in method.length_scales:
        matrix = bayes._kernel(x, x, candidate) + method.jitter * np.eye(12)
        sign, log_determinant = np.linalg.slogdet(matrix)
        assert sign == 1
        evidence[candidate] = (
            -0.5 * y @ np.linalg.solve(matrix, y) - 0.5 * log_determinant
        )
    assert scale == max(evidence, key=evidence.get)
    matrix = bayes._kernel(x, x, scale) + method.jitter * np.eye(12)
    np.testing.assert_allclose(lower @ lower.T, matrix, rtol=0, atol=1e-12)
    np.testing.assert_allclose(weights, np.linalg.solve(matrix, y), rtol=1e-6)
    # With a small jitter the model passes close to every target it was fitted to.
    np.testing.assert_allclose(bayes._kernel(x, x, scale) @ weights, y, atol=1e-3)

    candidates = rng.random((50, 3))
    ranking = method._rank(x, y, candidates)
    assert sorted(ranking.tolist()) == list(range(50))
    inverse = np.linalg.inv(matrix)
    cross = bayes._kernel(candidates, x, scale)
    variance = 1.0 - np.einsum("ij,jk,ik->i", cross, inverse, cross)
    gain = bayes._expected_improvement(
        cross @ inverse @ y, np.sqrt(np.maximum(variance, 0.0)), y.min()
    )
    assert gain.max() > 0
    assert gain[ranking[0]] == pytest.approx(gain.max(), rel=1e-6)
    assert gain[ranking[-1]] == pytest.approx(gain.min(), abs=1e-9)
    assert method._rank(x, None, candidates) is None
