"""Accepted M4 method contracts exercised only with synthetic and dev inputs."""

import csv
import re
import tomllib
from datetime import date
from math import exp, inf
from pathlib import Path

import numpy as np
import pytest
import test_preliminary_tuning as tuning_fixtures

from fusionmind.config import canonical_json
from fusionmind.controllers.legacy_ffp import LegacyFFP
from fusionmind.controllers.pid import PID, PIDConfig
from fusionmind.parameters import ConfigError
from fusionmind.plants.base import PlantParams
from fusionmind.plants.surrogate import SurrogatePlant
from fusionmind.scenarios.base import sample_episode
from fusionmind.sim.runner import run_episode
from fusionmind.tuning import cem, common
from fusionmind.tuning.cem import CEM
from fusionmind.tuning.common import CandidateResult, PIDObjective
from fusionmind.tuning.grid import GridSearch
from fusionmind.tuning.nominal import NominalPlant, NominalResult, nominal_gains

ROOT = Path(__file__).resolve().parents[1]
BOUNDS = tuning_fixtures.BOUNDS
dev_batch = tuning_fixtures.dev_batch
dev_suite = tuning_fixtures.dev_suite


@pytest.mark.parametrize("delay", [0, 3])
def test_t_tun_07_b1_closed_form_and_exact_sampled_step(delay, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("B1 spent an episode evaluation")

    monkeypatch.setattr(common, "run_episode", forbidden)
    plant = NominalPlant(alpha=1 - exp(-0.25), K=2, d=delay)
    result = nominal_gains(plant, dt=1)
    assert result.nominal is plant
    assert result.tau == pytest.approx(4)
    assert result.theta == delay and result.epsilon == result.tau
    # C-05 Table II with tau = epsilon = 4 and theta = 3:
    # k*kc = 11/11, tau_I = 11/2, tau_D = 12/11.
    # At zero delay Table I case A gives kc = 1/2, tau_I = 4, tau_D = 0.
    expected = (0.5, 1 / 11, 6 / 11) if delay else (0.5, 1 / 8, 0.0)
    assert (result.gains.Kp, result.gains.Ki, result.gains.Kd) == pytest.approx(
        expected
    )
    assert result.kc == 0.5
    assert result.tau_I == pytest.approx(5.5 if delay else 4)
    assert result.tau_D == pytest.approx(12 / 11 if delay else 0)
    assert result.budget_used == result.episodes_used == 0
    info = result.summary()["B1"]
    assert info["source_id"] == "C-05" and len(info["claim_ids"]) == 4
    assert info["nominal"] == {"alpha": plant.alpha, "K": 2, "d": delay}
    assert info["assumptions"] and info["epsilon_rule"] == "tau_nom [S]"
    canonical_json(result.summary())

    p = PlantParams(plant.alpha, plant.K, delay, 0, 3)
    model = SurrogatePlant()
    state = model.initial_state(p, 0)
    for k in range(11):
        expected_state = 2 * (1 - exp(-max(0, k - delay) / 4))
        assert model.output(state) == pytest.approx(expected_state, abs=2e-15)
        state = model.step(state, float(k >= delay), 0.0, p, dt=1)


def test_t_tun_07_b1_refuses_singular_alpha_and_non_tier1_dt():
    with pytest.raises(ConfigError, match="nominal alpha"):
        nominal_gains(NominalPlant(1, 2, 0), dt=1)
    with pytest.raises(ConfigError, match="dt = 1"):
        nominal_gains(NominalPlant(0.2, 2, 0), dt=0.5)


class ScoredObjective:
    episode_count = 1

    def __init__(self, case, score):
        self.case = case
        self.score = score

    def __call__(self, gains, *, runner):
        runner(self.case.inputs, PID(gains.pid_config(10)), dt=self.case.inputs.dt)
        score = self.score(gains)
        if score == inf:
            return CandidateResult(inf, 1, 1, "synthetic failed episode")
        return CandidateResult(score, 1)


@pytest.mark.parametrize(
    ("first_scores", "expected_mu", "expected_sigma"),
    [
        ([inf, 0, 0, 0], [0.1875, 0.25, 0.3125], [0.2, 0.25, 0.3125]),
        ([3, inf, inf, inf], [0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
    ],
)
def test_t_tun_08_draw_shape_elites_updates_clipping_and_best_seen(
    dev_batch, monkeypatch, first_scores, expected_mu, expected_sigma
):
    draws = iter(
        [
            np.array([[4, 4, 4], [-4, -4, -4], [-0.5, 0, 0.5], [0, -0.5, 0.5]]),
            np.array([[0, 0, 0], [1, 1, 1], [-1, -1, -1], [2, 2, 2]]),
        ]
    )
    rng_calls = []
    shape_calls = []

    class ScriptedRng:
        def standard_normal(self, shape):
            shape_calls.append(shape)
            return next(draws)

    def create_rng(seed):
        rng_calls.append(seed)
        return ScriptedRng()

    monkeypatch.setattr(cem.np.random, "default_rng", create_rng)
    scores = iter([*first_scores, 8, 8, 8, 8])
    objective = ScoredObjective(dev_batch[0][0], lambda gains: next(scores))
    result = CEM(4, 2, 0.25, 0.2).tune(objective, BOUNDS, 8, seed=99)

    assert rng_calls == [99] and shape_calls == [(4, 3)] * 2
    assert result.budget_used == result.episodes_used == 8
    assert result.candidates[0].gains == BOUNDS.upper
    assert result.candidates[1].gains == BOUNDS.lower
    assert result.selected is result.candidates[1 if first_scores[0] == inf else 0]
    # Derive the next four gains from the expected elite population statistics.
    lower = np.array([0.25, 0, 0])
    span = np.array([0.5, 0.25, 0.5])
    for record, multiplier in zip(result.candidates[4:], (0, 1, -1, 2), strict=True):
        z = np.clip(np.array(expected_mu) + multiplier * np.array(expected_sigma), 0, 1)
        np.testing.assert_array_equal(
            (record.gains.Kp, record.gains.Ki, record.gains.Kd), lower + span * z
        )
    rows = list(csv.DictReader(result.candidate_log_csv().decode().splitlines()))
    assert [row["iteration"] for row in rows] == ["0"] * 4 + ["1"] * 4
    assert rows[0]["J"] == ("+inf" if first_scores[0] == inf else "3.0")
    assert rows[1]["failure_count"] == ("0" if first_scores[0] == inf else "1")


@pytest.mark.parametrize("failure", [False, True], ids=["finite", "failed"])
def test_t_tun_01_05_06_b2_and_c_share_budget_runner_and_order(
    dev_batch, monkeypatch, failure
):
    cases, epsilon, ratio = dev_batch
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    source_runner = common.run_episode
    calls = []

    def recording(inputs, controller, *, dt):
        calls.append(inputs)
        if failure and inputs.key == cases[0].inputs.key:
            raise ArithmeticError("synthetic failure shared by both tuners")
        return source_runner(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", recording)
    results = (
        GridSearch(2, 2, 2).tune(objective, BOUNDS, 8),
        CEM(4, 2, 0.3, 0.05).tune(objective, BOUNDS, 8, seed=37),
    )
    assert tuple(calls) == tuple(case.inputs for case in cases) * 16
    for result in results:
        assert result.budget_used == 8 and result.episodes_used == 24
        assert all(
            record.result.failure_count == int(failure) for record in result.candidates
        )
        assert result.selection_is_finite is not failure
        assert result.selected is min(result.candidates, key=lambda record: record.rank)
        if failure:
            assert all(record.result.score == inf for record in result.candidates)
            with pytest.raises(ConfigError, match="non-finite"):
                result.require_finite_selection()


def test_t_tun_03_04_seeded_cem_reproduces_a_synthetic_optimum(dev_batch):
    lower = BOUNDS.lower
    objective = ScoredObjective(
        dev_batch[0][0],
        lambda g: (
            (g.Kp - lower.Kp) ** 2 + (g.Ki - lower.Ki) ** 2 + (g.Kd - lower.Kd) ** 2
        ),
    )
    method = CEM(12, 3, 5.0, 0.1)
    first = method.tune(objective, BOUNDS, 36, seed=37)
    repeated = method.tune(objective, BOUNDS, 36, seed=37)
    assert first == repeated
    assert first.candidate_log_csv() == repeated.candidate_log_csv()
    assert canonical_json(first.summary()) == canonical_json(repeated.summary())
    assert first.selected.gains == lower and first.selected.result.score == 0.0


@pytest.mark.parametrize(
    ("population", "elites", "spread", "floor"),
    [
        (2, 2, 0.2, 0.01),
        (4, 1, 0.2, 0.01),
        (4, 4, 0.2, 0.01),
        (4, 2, 0, 0.01),
        (4, 2, 0.2, inf),
    ],
)
def test_cem_refuses_invalid_settings(population, elites, spread, floor):
    with pytest.raises(ConfigError):
        CEM(population, elites, spread, floor)


@pytest.mark.parametrize(("limit", "seed"), [(0, 7), (7, 7), (8, -1), (8, True)])
def test_cem_rejects_invalid_budget_or_seed_before_simulation(limit, seed):
    with pytest.raises(ConfigError):
        CEM(4, 2, 0.3, 0.05).tune(None, BOUNDS, limit, seed)


def test_t_tun_01_07_c_nom_uses_b1_nominal_and_preserves_exogenous_batch(
    dev_batch, monkeypatch
):
    cases, epsilon, ratio = dev_batch
    nominal = NominalPlant(0.25, 1.1, 2)
    b1 = nominal_gains(nominal, dt=1)
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    source_runner = common.run_episode
    calls = []

    def recording(inputs, controller, *, dt):
        calls.append(inputs)
        return source_runner(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", recording)
    result = CEM(4, 2, 0.3, 0.05).tune_nominal(objective, nominal, BOUNDS, 8, seed=37)
    assert result.tuner == "C_nom" and result.budget_used == 8
    assert result.episodes_used == len(calls) == 24
    for sampled, case in zip(calls, cases * 8, strict=True):
        original = case.inputs
        assert sampled.key == original.key
        p = sampled.plant_params
        assert (p.alpha, p.K, p.d) == (b1.nominal.alpha, b1.nominal.K, b1.nominal.d)
        assert (p.u_min, p.u_max) == (
            original.plant_params.u_min,
            original.plant_params.u_max,
        )
        assert sampled.u_init == sampled.x0 / nominal.K
        for attr in ("setpoint", "disturbance", "meas_noise"):
            assert getattr(sampled, attr).tobytes() == getattr(original, attr).tobytes()


def test_t_prv_04_05_authoritative_citation_register_and_method_links():
    def config(path):
        return tomllib.loads((ROOT / path).read_text(encoding="utf-8"))

    register = config("docs/citations.toml")
    assert register["schema_version"] == 1
    sources = register["sources"]
    by_id = {source["id"]: source for source in sources}
    assert len(by_id) == len(sources)
    log = (ROOT / "docs/RESEARCH_LOG.md").read_text(encoding="utf-8")
    statuses = {}
    for line in log.splitlines():
        match = re.match(
            r"^\| (C-\d{2}) \|.*\| (Verified|Unverified|Not located|Rejected)\b", line
        )
        if match:
            assert match[1] not in statuses
            statuses[match[1]] = match[2].lower().replace("not located", "not-located")

    claims = set()
    for identifier, source in by_id.items():
        assert re.fullmatch(r"C-\d{2}", identifier)
        assert source["status"] in {"verified", "unverified", "rejected", "not-located"}
        assert source["record_check"] in {"not-checked", "crossref"}
        assert source["status"] == statuses[identifier]
        if source["record_check"] == "crossref":
            assert (
                date.fromisoformat(source["record_checked_on"]).isoformat()
                == source["record_checked_on"]
            )
        if source["status"] == "verified":
            assert source["verified_by"].strip() and (
                source.get("doi") or source.get("url")
            )
            assert (
                date.fromisoformat(source["verified_on"]).isoformat()
                == source["verified_on"]
            )
            assert source["claims"]
        for claim in source.get("claims", []):
            assert re.fullmatch(rf"{identifier}\.\d+", claim["id"])
            assert claim["id"] not in claims
            claims.add(claim["id"])
            assert claim["status"] in {"pending", "source-checked", "verified"}
            if source["status"] == "verified":
                assert claim["locator"].strip() and claim["status"] == "verified"
    assert statuses.keys() == by_id.keys()

    settings = config("configs/controllers/tier1.toml")["sources"]
    assert settings["B1"]["source_id"] == NominalResult.source_id
    assert settings["C"]["source_id"] == CEM.source_id
    assert (
        CEM.sampling_assumption.startswith("[S]")
        and settings["C"]["sampling_assumption_tag"] == "S"
    )
    for method in settings.values():
        source = by_id[method["source_id"]]
        assert source["status"] == "verified"
        assert source["verified_by"].strip()
        assert (
            date.fromisoformat(source["verified_on"]).isoformat()
            == source["verified_on"]
        )


def test_t_ctl_06_t_rep_07_dev_controller_set_runs_on_every_paired_family(
    dev_batch, dev_suite
):
    cases, epsilon, ratio = dev_batch
    nominal = NominalPlant(0.25, 1.1, 2)
    objective = PIDObjective(cases, epsilon=epsilon, ratio=ratio)
    b2 = GridSearch(2, 2, 2).tune(objective, BOUNDS, 8)
    method = CEM(4, 2, 0.3, 0.05)
    candidate = method.tune(objective, BOUNDS, 8, seed=37)
    ablation = method.tune_nominal(objective, nominal, BOUNDS, 8, seed=37)
    gains = {
        "B1": nominal_gains(nominal, dt=1).gains,
        "B2": b2.require_finite_selection(),
        "C": candidate.require_finite_selection(),
        "C_nom": ablation.require_finite_selection(),
    }
    controllers = {
        "legacy_ffp": LegacyFFP(0.4),
        "pid_fixed": PID(PIDConfig(0.6, 0.07, 0.15, N=ratio)),
        **{name: PID(values.pid_config(ratio)) for name, values in gains.items()},
    }
    for family in dev_suite.families:
        for key in dev_suite.keys("dev", family):
            inputs = sample_episode(
                family.scenario, key, suite_seed=dev_suite.suite_seed
            )
            for controller in controllers.values():
                trace = run_episode(inputs, controller, dt=inputs.dt)
                assert trace.episode_inputs_sha256 == inputs.sha256
                assert (
                    np.isfinite(trace.y_true).all() and np.isfinite(trace.u_cmd).all()
                )
                assert np.isfinite(trace.x_final)
                np.testing.assert_array_equal(trace.w, inputs.disturbance)
                np.testing.assert_array_equal(trace.v, inputs.meas_noise)
