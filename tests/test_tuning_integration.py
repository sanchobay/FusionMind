"""M4 acceptance checks. All protected keys and Git locks are synthetic fixtures."""

import csv
import io
import json
from math import expm1
from pathlib import Path

import numpy as np
import pytest
import test_evaluation_workflow as workflow_fixtures
import test_m4_source_tuners as tuner_fixtures

from fusionmind import evaluator, protocol
from fusionmind.config import canonical_json, canonical_sha256
from fusionmind.parameters import ConfigError
from fusionmind.provenance import verify_payloads
from fusionmind.tuning import cem, common, nominal
from fusionmind.tuning.cem import CEM
from fusionmind.tuning.common import Gains
from fusionmind.tuning.nominal import NominalPlant, nominal_gains

repo = workflow_fixtures.repo
dev_batch = tuner_fixtures.dev_batch
dev_suite = tuner_fixtures.dev_suite
SUITE = workflow_fixtures.SUITE


@pytest.mark.parametrize("tau", [1.59, 1.61])
def test_b1_guard_checks_positive_delay_region_and_keeps_zero_delay_pi(tau):
    alpha = -expm1(-1 / tau)
    if tau < 1.6:
        with pytest.raises(ConfigError, match="epsilon/theta > 0.8"):
            nominal_gains(NominalPlant(alpha, 1.2, 2), dt=1)
    else:
        assert nominal_gains(
            NominalPlant(alpha, 1.2, 2), dt=1
        ).epsilon == pytest.approx(tau)
    assert nominal_gains(NominalPlant(alpha, 1.2, 0), dt=1).gains.Kd == 0.0


def test_b1_rejects_exactly_epsilon_over_theta_point_eight(monkeypatch):
    # Hold the mathematical time constant exactly at the binary-float boundary.
    monkeypatch.setattr(nominal, "log1p", lambda alpha: -0.625)
    with pytest.raises(ConfigError, match="epsilon/theta > 0.8"):
        nominal_gains(NominalPlant(0.45, 1.2, 2), dt=1)


def test_t_tun_04_seeded_cem_converges_near_an_interior_optimum(dev_batch):
    target = Gains(0.44, 0.085, 0.32)

    def quadratic(gains):
        return sum(
            ((getattr(gains, key) - getattr(target, key)) / span) ** 2
            for key, span in zip(("Kp", "Ki", "Kd"), (0.5, 0.25, 0.5), strict=True)
        )

    objective = tuner_fixtures.ScoredObjective(dev_batch[0][0], quadratic)
    result = CEM(16, 4, 0.35, 0.005).tune(
        objective, tuner_fixtures.BOUNDS, 256, seed=77
    )
    selected = result.require_finite_selection()
    assert result.selected.result.score < 0.001
    assert (
        quadratic(selected) < min(r.result.score for r in result.candidates[:16]) / 10
    )
    assert selected != target  # The analytical optimum was not one of the draws.
    assert result.episodes_used == 256


def test_t_tun_10_seed_budget_artifacts_and_guarded_gains_chain(repo, monkeypatch):
    workflow_fixtures.prepare_prereg(repo)
    register = repo / workflow_fixtures.CITATIONS
    register.write_bytes(
        register.read_bytes()
        + b"\n# Fixture provenance revision after preregistration.\n"
    )
    workflow_fixtures.commit(repo)
    sampled = workflow_fixtures.synthetic_sampler(repo, monkeypatch, "tune")
    actual_rng = np.random.default_rng
    actual_run = common.run_episode
    seeds = []
    episode_calls = []

    def recording_rng(seed):
        seeds.append(seed)
        return actual_rng(seed)

    def recording_runner(inputs, controller, *, dt):
        episode_calls.append(inputs)
        return actual_run(inputs, controller, dt=dt)

    monkeypatch.setattr(cem.np.random, "default_rng", recording_rng)
    monkeypatch.setattr(common, "run_episode", recording_runner)
    first = evaluator.evaluate(repo, SUITE, "tune")
    manifest = verify_payloads(first)
    assert manifest["schema_version"] == "3" and manifest["tuning_seed"] == 37
    assert manifest["tuning_settings"]["cem"]["population_size"] == 4
    assert manifest["citation_register_sha256"] == protocol.digest(
        register.read_bytes()
    )
    assert manifest["budget_used"] == {"B1": 0, "B2": 8, "C": 8, "C_nom": 8}
    assert manifest["episodes_used"] == {"B1": 0, "B2": 16, "C": 16, "C_nom": 16}
    assert manifest["protocol_lock"] and manifest["protocol_hash"]
    assert all(
        manifest[field] is None for field in ("gains_lock", "gains_hash", "attempt_id")
    )
    assert seeds == [37, 37]
    assert [key.sample_index for key in sampled] == [1, 0]
    assert [inputs.key for inputs in episode_calls] == sampled * 24
    assert [inputs.sha256 for inputs in episode_calls[:16]] == [
        inputs.sha256 for inputs in episode_calls[16:32]
    ]
    assert {
        (inputs.plant_params.alpha, inputs.plant_params.K, inputs.plant_params.d)
        for inputs in episode_calls[32:]
    } == {(0.25, 1.1, 2)}
    assert (
        len(list(csv.DictReader((first / "candidates.csv").read_text().splitlines())))
        == 24
    )
    workflow_fixtures.commit(repo)
    assert "numerical replay verified" in workflow_fixtures.cli(
        repo, "verify", "--summary", str(first)
    )
    second = evaluator.evaluate(repo, SUITE, "tune")
    assert verify_payloads(second)["payload_sha256"] == manifest["payload_sha256"]
    assert seeds == [37, 37, 37, 37]
    register.write_bytes(register.read_bytes() + b"# A later fixture revision.\n")
    workflow_fixtures.freeze_tuning_fixture(repo, second, preview=True)
    authorization = protocol.authorize(
        repo,
        workflow_fixtures.suite(repo),
        "test",
        protocol.config_paths(SUITE).values(),
    )
    assert authorization.gains == manifest["gains"]
    assert authorization.budget_used == {"B2": 8, "C": 8, "C_nom": 8}
    assert not (repo / workflow_fixtures.ATTEMPTS).exists()


@pytest.mark.parametrize(
    ("old", "new", "diagnostic"),
    [
        ("M = 8", "M = 12", "product"),
        ("population_size = 4", "population_size = 3", "divisible"),
        ("n_T = 2", "n_T = 1", "batch size"),
        ("sigma0 = 0.3", "seed = 17\nsigma0 = 0.3", "seed"),
        ("\nd = 2\n", "\nd = 100\n", "epsilon/theta"),
    ],
)
def test_invalid_frozen_tuning_settings_refused_before_sampling(
    repo, monkeypatch, old, new, diagnostic
):
    workflow_fixtures.prepare_prereg(
        repo, tuning_edit=lambda text: text.replace(old, new)
    )
    calls = workflow_fixtures.synthetic_sampler(repo, monkeypatch, "tune")
    with pytest.raises((ConfigError, TypeError), match=diagnostic):
        evaluator.evaluate(repo, SUITE, "tune")
    assert not calls and not (repo / "results").exists()


def test_interrupted_tuning_and_staging_leave_no_partial_run(repo, monkeypatch):
    workflow_fixtures.prepare_prereg(repo)
    workflow_fixtures.synthetic_sampler(repo, monkeypatch, "tune")
    write = Path.write_bytes

    with monkeypatch.context() as interruption:

        def interrupt(*args, **kwargs):
            raise KeyboardInterrupt

        interruption.setattr(common, "run_episode", interrupt)
        with pytest.raises(KeyboardInterrupt):
            evaluator.evaluate(repo, SUITE, "tune")
    assert not (repo / "results").exists()

    with monkeypatch.context() as publication:

        def fail_staging(path, contents):
            if path.name == "candidates.csv":
                raise OSError("synthetic staging failure")
            return write(path, contents)

        publication.setattr(Path, "write_bytes", fail_staging)
        with pytest.raises(OSError, match="staging"):
            evaluator.evaluate(repo, SUITE, "tune")
    assert not (repo / "results").exists() and not list(repo.glob(".run-*"))
    assert (
        verify_payloads(evaluator.evaluate(repo, SUITE, "tune"))["episodes_used"]["C"]
        == 16
    )


@pytest.mark.parametrize(
    ("fault", "diagnostic"),
    [
        ("budget", "actual tuning budget"),
        ("episodes", "episode count does not equal"),
        ("seed", "settings or seed"),
        ("settings", "settings or seed"),
        ("draws", "numerical replay mismatch"),
        ("gains", "logged selected gains"),
        ("payload", "payload hash or history mismatch"),
        ("nonfinite", "finite selected objectives"),
    ],
)
def test_t_tun_10_gains_validation_rejects_bad_artifacts_and_selections(
    repo, monkeypatch, fault, diagnostic
):
    workflow_fixtures.prepare_prereg(repo)
    workflow_fixtures.synthetic_sampler(repo, monkeypatch, "tune")
    if fault == "nonfinite":

        def fail(*args, **kwargs):
            raise ArithmeticError("synthetic failed episode")

        monkeypatch.setattr(common, "run_episode", fail)
    run = evaluator.evaluate(repo, SUITE, "tune")
    manifest = verify_payloads(run)
    expected_gains = json.loads(json.dumps(manifest["gains"]))
    candidates = run / "candidates.csv"
    if fault == "budget":
        manifest["budget_used"]["C"] = 7
    elif fault in ("episodes", "draws"):
        reader = csv.DictReader(io.StringIO(candidates.read_text(encoding="utf-8")))
        rows = list(reader)
        if fault == "episodes":
            rows[0]["episodes_used"] = "1"
        else:
            # Alter a logged C draw but leave it inside the frozen box.
            rows[8]["Kp"] = "0.51" if rows[8]["Kp"] != "0.51" else "0.52"
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, reader.fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        data = stream.getvalue().encode()
        candidates.write_bytes(data)
        manifest["payload_sha256"]["candidates.csv"] = protocol.digest(data)
    elif fault == "seed":
        manifest["tuning_seed"] += 1
    elif fault == "settings":
        manifest["tuning_settings"]["cem"]["sigma0"] = 0.4
        manifest["tuning_settings_sha256"] = canonical_sha256(
            manifest["tuning_settings"]
        )
    elif fault == "gains":
        expected_gains["C"]["Kp"] += 0.01
    elif fault == "payload":
        candidates.write_bytes(candidates.read_bytes() + b"\n")
    (run / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")
    workflow_fixtures.freeze_tuning_fixture(repo, run, gains=expected_gains)
    protected = workflow_fixtures.synthetic_sampler(repo, monkeypatch, "test")
    with pytest.raises(protocol.ProtocolError, match=diagnostic):
        evaluator.evaluate(repo, SUITE, "test")
    assert not protected and not (repo / workflow_fixtures.ATTEMPTS).exists()


def test_tuning_rechecks_clean_tree_before_publication(repo, monkeypatch):
    workflow_fixtures.prepare_prereg(repo)
    workflow_fixtures.synthetic_sampler(repo, monkeypatch, "tune")
    original = common.run_episode
    calls = []

    def dirty_during_candidate(inputs, controller, *, dt):
        if not calls:
            (repo / "local-edit.txt").write_text(
                "synthetic concurrent edit", encoding="utf-8"
            )
        calls.append(inputs.key)
        return original(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", dirty_during_candidate)
    with pytest.raises(protocol.ProtocolError, match="clean working tree"):
        evaluator.evaluate(repo, SUITE, "tune")
    assert len(calls) == 48
    assert not (repo / "results").exists()


def test_tuning_requires_main_before_any_sampler_call(repo, monkeypatch):
    workflow_fixtures.prepare_prereg(repo)
    workflow_fixtures.git(repo, "branch", "-m", "feature-fixture")
    calls = workflow_fixtures.synthetic_sampler(repo, monkeypatch, "tune")
    with pytest.raises(protocol.ProtocolError, match="requires main"):
        evaluator.evaluate(repo, SUITE, "tune")
    assert not calls and not (repo / "results").exists()
