"""T-TUN-10 replay tests use disposable tags and synthetic tune inputs only."""

import csv
import io
import json
import platform
import shutil
import tomllib
from dataclasses import replace
from pathlib import Path

import pytest
import test_evaluation_workflow as fixtures

from fusionmind import evaluator, protocol
from fusionmind.config import canonical_json, canonical_sha256
from fusionmind.parameters import ConfigError
from fusionmind.provenance import verify_payloads
from fusionmind.runtime import verification_environment
from fusionmind.scenarios.base import _sample_episode
from fusionmind.sim.inputs import TUNE_SPLIT_ID, Streams
from fusionmind.stats import bound
from fusionmind.tuning import common
from fusionmind.tuning.common import ObjectiveEpisode, PIDObjective
from fusionmind.tuning.workflow import CANDIDATE_FIELDS, TUNERS, verify_tuning_payload

repo = fixtures.repo
SUITE = fixtures.SUITE


def authorize_test(repo):
    return protocol.authorize(
        repo, fixtures.suite(repo), "test", protocol.config_paths(SUITE).values()
    )


def candidate_rows(run):
    with (run / "candidates.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def rewrite_tuning_evidence(run, rows):
    """Update the entire mutually consistent chain without rerunning the objective."""
    manifest = verify_payloads(run)
    summary = json.loads((run / "summary.json").read_bytes())
    fields = ("Kp", "Ki", "Kd")
    for tuner in TUNERS:
        score, *gains = min(
            (float(row["J"]), *(float(row[field]) for field in fields))
            for row in rows
            if row["tuner"] == tuner
        )
        chosen = dict(zip(fields, gains, strict=True))
        summary[tuner].update(
            J=bound(score), gains=chosen, selection_is_finite=score != float("inf")
        )
        manifest["gains"][tuner] = chosen
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, CANDIDATE_FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    payloads = {
        "candidates.csv": stream.getvalue().encode(),
        "summary.json": canonical_json(summary) + b"\n",
    }
    for name, data in payloads.items():
        (run / name).write_bytes(data)
        manifest["payload_sha256"][name] = protocol.digest(data)
    (run / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")
    assert verify_payloads(run) == manifest
    # The previous checker accepts the new summaries and replays all CEM draws
    # from the fabricated J values. The numerical verifier must still refuse them.
    verify_tuning_payload(
        manifest,
        payloads["candidates.csv"],
        payloads["summary.json"],
        check_logged_draws=True,
    )
    return manifest


@pytest.mark.parametrize(
    ("tuner", "iteration", "field"),
    [
        ("B2", "", "J"),
        ("C", "1", "J"),
        ("C", "0", "J"),
        ("C_nom", "1", "J"),
        ("B2", "", "failure_count"),
    ],
    ids=[
        "B2-score",
        "C-final-score",
        "C-early-non-elite-score",
        "C-nom-score",
        "failure-flag",
    ],
)
def test_t_tun_10_coordinated_fabrication_rejected(repo, tuner, iteration, field):
    fixtures.prepare_prereg(repo)
    run = evaluator.evaluate(repo, SUITE, "tune")
    rows = candidate_rows(run)
    subset = [
        row for row in rows if (row["tuner"], row["iteration"]) == (tuner, iteration)
    ]
    row = max(subset, key=lambda candidate: float(candidate["J"]))
    index = row["candidate_index"]
    if field == "failure_count":
        row.update(
            J="+inf", failure_count="1", first_failure="fabricated physics failure"
        )
    elif tuner == "C" and iteration == "0":
        # Worsen an already non-elite score, leaving every later draw unchanged.
        row["J"] = str(float(row["J"]) + 1.0)
    else:
        row["J"] = "0.0"
    manifest = rewrite_tuning_evidence(run, rows)
    fixtures.freeze_tuning_fixture(repo, run)
    draft = repo / fixtures.GAINS
    lock = tomllib.loads(draft.read_text(encoding="utf-8"))
    diagnostic = rf"numerical replay mismatch for {tuner} candidate {index}: .*{field}"
    with pytest.raises(protocol.ProtocolError, match=diagnostic):
        protocol.verify_tuning_ancestry(
            repo,
            SUITE,
            manifest["protocol_hash"],
            f"refs/tags/{SUITE}-gains",
            lock,
            "HEAD",
        )
    with pytest.raises(protocol.ProtocolError, match=diagnostic):
        authorize_test(repo)
    for flag, path in (("--summary", run), ("--gains-lock", draft)):
        result = fixtures.invoke_cli(repo, "verify", flag, str(path))
        assert result.returncode == 2
        assert (
            f"numerical replay mismatch for {tuner} candidate {index}" in result.stderr
        )
    if tuner == "B2" and field == "J":
        fixtures.git(repo, "tag", "-d", f"{SUITE}-gains")
        result = fixtures.invoke_cli(repo, "verify", "--gains-lock", str(draft))
        assert result.returncode == 2 and "numerical replay mismatch" in result.stderr
    assert not (repo / fixtures.ATTEMPTS).exists()
    assert not (repo / "results" / SUITE / "test").exists()


def test_t_tun_10_recomputed_elites_reject_a_self_consistent_cem_trajectory(
    repo, monkeypatch
):
    fixtures.prepare_prereg(repo)
    clean = evaluator.evaluate(repo, SUITE, "tune")
    baseline = candidate_rows(clean)
    fixtures.commit(repo)
    actual = common.PIDObjective.__call__
    call_count = 0

    def forge_elite_scores(self, gains, *, runner):
        nonlocal call_count
        call_count += 1
        result = actual(self, gains, runner=runner)
        # B2 consumes calls 1-8. Invert the positive first-generation C scores.
        return (
            replace(result, score=1 / result.score) if 9 <= call_count <= 12 else result
        )

    with monkeypatch.context() as patch:
        patch.setattr(common.PIDObjective, "__call__", forge_elite_scores)
        altered = evaluator.evaluate(repo, SUITE, "tune")
    rows = candidate_rows(altered)
    assert [row["Kp"] for row in rows[12:16]] != [row["Kp"] for row in baseline[12:16]]
    verify_tuning_payload(
        verify_payloads(altered),
        (altered / "candidates.csv").read_bytes(),
        (altered / "summary.json").read_bytes(),
        check_logged_draws=True,
    )
    fixtures.freeze_tuning_fixture(repo, altered)
    with pytest.raises(
        protocol.ProtocolError, match="numerical replay mismatch for C candidate 0: J"
    ):
        authorize_test(repo)
    assert not (repo / fixtures.ATTEMPTS).exists()


def test_t_tun_10_incorrect_batch_seed_rejected_before_candidate_simulation(
    repo, monkeypatch
):
    fixtures.prepare_prereg(repo)
    original_sample = evaluator._sample_episode
    with monkeypatch.context() as patch:
        patch.setattr(
            evaluator,
            "_sample_episode",
            lambda scenario, key, *, suite_seed, tune_access: original_sample(
                scenario, key, suite_seed=suite_seed + 1, tune_access=tune_access
            ),
        )
        run = evaluator.evaluate(repo, SUITE, "tune")
    assert (
        verify_payloads(run)["suite_seed"] == 103
    )  # The manifest claims the true seed.
    fixtures.freeze_tuning_fixture(repo, run)

    def unexpected_simulation(*args, **kwargs):
        pytest.fail("mismatched batch must be refused before simulation")

    monkeypatch.setattr(common, "run_episode", unexpected_simulation)
    with pytest.raises(protocol.ProtocolError, match="frozen tune batch hashes"):
        authorize_test(repo)
    assert not (repo / fixtures.ATTEMPTS).exists()


@pytest.mark.parametrize(
    "identity", ["active-code", "config", "environment", "code-ancestry"]
)
def test_t_tun_10_replay_refuses_altered_identity_before_sampling(
    repo, monkeypatch, identity
):
    fixtures.prepare_prereg(repo)
    run = evaluator.evaluate(repo, SUITE, "tune")
    manifest = verify_payloads(run)
    if identity == "active-code":
        # Simulate importing the verifier from a different package tree. The
        # target repository and artifact ancestry itself remain intact.
        other = repo.parent / "wrong-runtime"
        shutil.copytree(repo / "src/fusionmind", other)
        (other / "sim/runner.py").write_text(
            "# different simulator\n", encoding="utf-8"
        )
        diagnostic = "active simulator sources"
    elif identity == "config":
        manifest["config_hashes"]["parameters"] = "0" * 64
        diagnostic = "invalid tuning manifest provenance"
    elif identity == "environment":
        manifest["verification_environment"]["os_release"] = "unregistered-release"
        diagnostic = "canonical verification environment"
    else:
        manifest["code_commit"] = fixtures.git(repo, "rev-parse", "HEAD^")
        diagnostic = "ancestor"
    (run / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")
    fixtures.freeze_tuning_fixture(repo, run)
    if identity == "active-code":
        monkeypatch.setattr(protocol, "__file__", str(other / "protocol.py"))

    def unexpected_sampling(*args, **kwargs):
        pytest.fail("invalid identity must not reach a sampler")

    monkeypatch.setattr(evaluator, "_sample_episode", unexpected_sampling)
    with pytest.raises(protocol.ProtocolError, match=diagnostic):
        authorize_test(repo)
    assert not (repo / fixtures.ATTEMPTS).exists()


def test_t_tun_10_tune_capability_rejects_booleans_forgery_wrong_scope_and_test_keys(
    repo,
):
    fixtures.prepare_prereg(repo)
    suite = fixtures.suite(repo)
    access = protocol.authorize(
        repo, suite, "tune", protocol.config_paths(SUITE).values()
    ).tune_access
    cases = evaluator._sample_tuning_batch(access)
    forged = replace(access)
    for invalid in (True, protocol.Authorization(protocol_hash="claim"), forged):
        with pytest.raises(protocol.ProtocolError, match="verified tuning capability"):
            PIDObjective(
                cases,
                ratio=access.ratio,
                epsilon=suite.epsilon.value,
                tune_access=invalid,
            )
    with pytest.raises(protocol.ProtocolError, match="verified tuning capability"):
        evaluator._replay_tuning(access, {}, {})
    with pytest.raises(ConfigError, match="registered tune batch"):
        PIDObjective(
            cases[::-1],
            ratio=access.ratio,
            epsilon=suite.epsilon.value,
            tune_access=access,
        )
    with pytest.raises(TypeError, match="_authorized_tune"):
        PIDObjective(
            cases,
            ratio=access.ratio,
            epsilon=suite.epsilon.value,
            _authorized_tune=True,
        )
    family, key = access.batch[0]
    for denied in (
        replace(key, split_id=suite.test_split_id),
        replace(key, sample_index=10),
    ):
        with pytest.raises(protocol.ProtocolError, match="registered tune batch"):
            _sample_episode(
                family.scenario, denied, suite_seed=suite.suite_seed, tune_access=access
            )
    with pytest.raises(protocol.ProtocolError, match="verified tuning capability"):
        _sample_episode(family.scenario, key, suite_seed=suite.suite_seed)
    assert all(isinstance(case, ObjectiveEpisode) for case in cases)
    assert not (repo / "results").exists()


def test_t_tun_10_replay_requires_committed_evidence_and_valid_prereg(repo):
    fixtures.prepare_prereg(repo)
    run = evaluator.evaluate(repo, SUITE, "tune")
    with pytest.raises(protocol.ProtocolError, match="git show"):
        protocol.verify_replay_tuning(repo, run)
    fixtures.commit(repo)
    fixtures.git(repo, "tag", "-d", f"{SUITE}-prereg")
    with pytest.raises(protocol.ProtocolError, match="prereg"):
        protocol.verify_replay_tuning(repo, run)
    assert not (repo / fixtures.ATTEMPTS).exists()


def test_t_tun_10_caller_cannot_waive_required_frozen_configuration(repo):
    fixtures.prepare_prereg(repo)
    lines = (repo / fixtures.PREREG).read_text(encoding="utf-8").splitlines()
    # Write bytes: text mode would emit CRLF on Windows, unlike the committed LF blob.
    fixtures.write(
        repo,
        fixtures.PREREG,
        "\n".join(
            line for line in lines if not line.startswith(f'"{fixtures.SCHEDULE}"')
        )
        + "\n",
    )
    head = fixtures.commit(repo)
    fixtures.git(repo, "tag", "-f", f"{SUITE}-prereg", head)
    for split in ("tune", "test"):
        with pytest.raises(
            protocol.ProtocolError, match="cover every required configuration"
        ):
            protocol.authorize(repo, fixtures.suite(repo), split, ())
    assert not (repo / "results").exists()


def test_t_tun_10_committed_run_cannot_be_replaced_by_a_correct_replay(
    repo, monkeypatch
):
    fixtures.prepare_prereg(repo)

    def fail_original(*args, **kwargs):
        raise ArithmeticError("synthetic first-attempt failure")

    with monkeypatch.context() as patch:
        patch.setattr(common, "run_episode", fail_original)
        original = evaluator.evaluate(repo, SUITE, "tune")
    fixtures.commit(repo)
    correct = evaluator.evaluate(repo, SUITE, "tune")
    manifest = verify_payloads(correct)
    manifest["run_id"] = original.name
    for name in ("candidates.csv", "summary.json"):
        (original / name).write_bytes((correct / name).read_bytes())
    (original / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")
    fixtures.freeze_tuning_fixture(repo, original)
    with pytest.raises(protocol.ProtocolError, match="original publication"):
        authorize_test(repo)
    assert not (repo / fixtures.ATTEMPTS).exists()


def evidence_snapshot(repo, run):
    return (
        {path.name: path.read_bytes() for path in run.iterdir()},
        fixtures.git(repo, "status", "--porcelain", "--untracked-files=all"),
        fixtures.git(repo, "rev-parse", "HEAD"),
        fixtures.git(repo, "show-ref", "--tags"),
    )


def test_t_tun_10_replay_preserves_real_fixture_failures_and_exact_call_counts(
    repo, monkeypatch
):
    fixtures.prepare_prereg(repo)
    runner = common.run_episode
    calls = []

    def fail_one_grid_point(inputs, controller, *, dt):
        assert inputs.key.split_id == 1
        calls.append(inputs.key)
        gains = controller.config
        if (gains.Kp, gains.Ki, gains.Kd) == (
            0.25,
            0,
            0,
        ) and inputs.key.sample_index == 1:
            raise ArithmeticError("deterministic synthetic failure")
        return runner(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", fail_one_grid_point)
    run = evaluator.evaluate(repo, SUITE, "tune")
    assert len(calls) == 48
    row = candidate_rows(run)[0]
    assert row["J"] == "+inf" and row["failure_count"] == "1"
    assert "ArithmeticError: deterministic synthetic failure" in row["first_failure"]
    fixtures.freeze_tuning_fixture(repo, run)
    calls.clear()
    auth = authorize_test(repo)
    assert len(calls) == 48
    assert auth.budget_used == {"B2": 8, "C": 8, "C_nom": 8}
    assert not (repo / fixtures.ATTEMPTS).exists()


def test_t_tun_10_interrupted_replay_never_registers_or_authorizes_held_out(
    repo, monkeypatch
):
    fixtures.prepare_prereg(repo)
    run = evaluator.evaluate(repo, SUITE, "tune")
    fixtures.freeze_tuning_fixture(repo, run)
    snapshot = evidence_snapshot(repo, run)
    assert protocol.verify_replay_tuning(repo, run) == run.name
    calls = []

    def interrupt(inputs, controller, *, dt):
        assert inputs.key.split_id == 1
        calls.append(inputs.key)
        raise KeyboardInterrupt

    monkeypatch.setattr(common, "run_episode", interrupt)
    with pytest.raises(KeyboardInterrupt):
        protocol.verify_replay_tuning(repo, run)
    with pytest.raises(KeyboardInterrupt):
        evaluator.evaluate(repo, SUITE, "test")
    assert len(calls) == 2  # A previous pass is not reusable as an on-disk receipt.
    assert evidence_snapshot(repo, run) == snapshot
    assert not (repo / fixtures.ATTEMPTS).exists()


def test_t_tun_10_exact_replay_across_fresh_processes_after_gains_tag(repo):
    fixtures.prepare_prereg(repo)
    first = Path(fixtures.cli(repo, "evaluate", "--suite", SUITE, "--split", "tune"))
    fixtures.commit(repo)
    second = Path(fixtures.cli(repo, "evaluate", "--suite", SUITE, "--split", "tune"))
    for filename in ("candidates.csv", "summary.json"):
        assert (first / filename).read_bytes() == (second / filename).read_bytes()
    fixtures.freeze_tuning_fixture(repo, second, preview=True)
    snapshot = evidence_snapshot(repo, second)
    for flag in ("--summary", "--replay-tuning"):
        assert second.name in fixtures.cli(repo, "verify", flag, str(second))
    with pytest.raises(
        protocol.ProtocolError, match="not the tuning evidence registered"
    ):
        protocol.verify_replay_tuning(repo, first)
    assert evidence_snapshot(repo, second) == snapshot
    assert not (repo / fixtures.ATTEMPTS).exists()


def test_canonical_environment_pin_is_process_stable_and_display_label_is_informational(
    repo, monkeypatch
):
    environment = verification_environment()
    recorded, pin = fixtures.cli(repo, "verify", "--environment").splitlines()
    assert json.loads(recorded) == environment
    assert tomllib.loads(pin)["verification_environment_sha256"] == canonical_sha256(
        environment
    )
    assert environment["cpu_architecture"] and environment["os_family"]
    assert environment["python_implementation"] == "cpython"
    assert len(environment["numpy_build_sha256"]) == 64

    fixtures.prepare_prereg(repo)
    run = evaluator.evaluate(repo, SUITE, "tune")
    manifest = verify_payloads(run)
    assert manifest["verification_environment"] == environment
    fixtures.freeze_tuning_fixture(repo, run)
    monkeypatch.setattr(platform, "platform", lambda: "another descriptive label")
    assert protocol.verify_replay_tuning(repo, run) == run.name
    assert authorize_test(repo).gains == manifest["gains"]
    assert not (repo / fixtures.ATTEMPTS).exists()


@pytest.mark.parametrize(
    "field",
    [
        "os_family",
        "os_product_build",
        "cpu_architecture",
        "python_implementation",
        "python_version",
        "python_sys_version",
        "python_build",
        "python_compiler",
        "python_executable",
        "python_libraries",
        "numpy_version",
        "pandas_version",
        "numpy_build_sha256",
    ],
)
def test_canonical_environment_change_blocks_protected_authorization(
    repo, monkeypatch, field
):
    fixtures.prepare_prereg(repo)
    actual = verification_environment()
    monkeypatch.setattr(
        protocol, "verification_environment", lambda: {**actual, field: "changed"}
    )
    monkeypatch.setattr(
        evaluator,
        "_sample_episode",
        lambda *_a, **_kw: pytest.fail("sampling began in an incompatible runtime"),
    )
    for split in ("tune", "test"):
        with pytest.raises(
            protocol.ProtocolError, match="canonical verification environment"
        ):
            evaluator.evaluate(repo, SUITE, split)
    assert not (repo / "results").exists()


def test_canonical_environment_is_checked_after_tuning_has_staged_the_output(
    repo, monkeypatch
):
    fixtures.prepare_prereg(repo)
    actual = verification_environment()
    original_write = Path.write_bytes

    def write_and_change_runtime(path, data):
        count = original_write(path, data)
        if path.name == "manifest.json" and any(
            part.startswith(".run-") for part in path.parts
        ):
            monkeypatch.setattr(
                protocol,
                "verification_environment",
                lambda: {**actual, "os_product_release": "updated"},
            )
        return count

    monkeypatch.setattr(Path, "write_bytes", write_and_change_runtime)
    with pytest.raises(
        protocol.ProtocolError, match="canonical verification environment"
    ):
        evaluator.evaluate(repo, SUITE, "tune")
    assert not (repo / "results").exists() and not list(repo.glob(".run-*"))


@pytest.mark.parametrize("fault", ["internally-minted-ratio", "stale-head"])
def test_tune_publication_rechecks_capability_against_the_frozen_scope(
    repo, monkeypatch, fault
):
    fixtures.prepare_prereg(repo)
    if fault == "internally-minted-ratio":
        issue = protocol._issue_tune_access
        first = True

        def mint_with_wrong_ratio(*args):
            nonlocal first
            access = issue(*args)
            if first:
                first = False
                access = replace(access, ratio=11)
                protocol._issued_tune_access.add(access)
            return access

        monkeypatch.setattr(protocol, "_issue_tune_access", mint_with_wrong_ratio)
    else:
        auth = protocol.authorize(
            repo, fixtures.suite(repo), "tune", protocol.config_paths(SUITE).values()
        )
        fixtures.write(repo, "docs/benign.md", "separate committed content")
        fixtures.commit(repo)
        monkeypatch.setattr(evaluator, "authorize", lambda *_: auth)
    with pytest.raises(protocol.ProtocolError, match="frozen publication scope"):
        evaluator.evaluate(repo, SUITE, "tune")
    assert not (repo / "results").exists() and not list(repo.glob(".run-*"))


def test_test_sampler_requires_an_active_attempt_and_exact_scope(repo, monkeypatch):
    fixtures.prepare_prereg(repo)
    fixtures.prepare_gains(repo)
    suite = fixtures.suite(repo)
    auth = protocol.authorize(
        repo, suite, "test", protocol.config_paths(SUITE).values()
    )
    family = suite.families[0]
    scenario = family.scenario
    key = next(suite.keys("test", family))
    seed = suite.suite_seed
    explicit_streams = Streams.from_key(seed, replace(key, split_id=0))
    monkeypatch.setattr(
        Streams, "from_key", lambda *_: pytest.fail("unauthorized RNG creation")
    )

    for invalid in (None, True, auth, protocol.TestAccess(suite, (family,))):
        with pytest.raises(protocol.ProtocolError, match="active registered attempt"):
            _sample_episode(scenario, key, suite_seed=seed, test_access=invalid)
        with pytest.raises(protocol.ProtocolError, match="active registered attempt"):
            scenario._build_inputs(key, suite_seed=seed, test_access=invalid)
    with pytest.raises(protocol.ProtocolError, match="registered streams"):
        scenario._build_inputs(key, explicit_streams, suite_seed=seed)
    with pytest.raises(protocol.ProtocolError, match="registered test authorization"):
        protocol.start_attempt(repo, suite, replace(auth), rerun=False, deviation=None)
    assert not (repo / fixtures.ATTEMPTS).exists()

    attempt = protocol.start_attempt(repo, suite, auth, rerun=False, deviation=None)
    access = attempt.test_access
    assert fixtures.journal(repo)[0]["status"] == "started"
    protocol.require_test_sample(access, scenario, key, seed)
    for wrong_scenario, wrong_key, wrong_seed in (
        (replace(scenario), key, seed),
        (scenario, replace(key, suite_version="other-v1"), seed),
        (scenario, replace(key, sample_index=7), seed),
        (scenario, replace(key, split_id=0), seed),
        (scenario, key, seed + 1),
    ):
        with pytest.raises(
            protocol.ProtocolError, match="registered test split and schedule"
        ):
            _sample_episode(
                wrong_scenario, wrong_key, suite_seed=wrong_seed, test_access=access
            )
    attempt.close_sampling()
    with pytest.raises(protocol.ProtocolError, match="active registered attempt"):
        _sample_episode(scenario, key, suite_seed=seed, test_access=access)
    with pytest.raises(protocol.ProtocolError, match="registered test authorization"):
        protocol.start_attempt(repo, suite, auth, rerun=False, deviation=None)


def test_fixture_real_profile_sampler_reproduces_exact_ordered_inputs_in_replay(
    repo, monkeypatch
):
    fixture_seed = 71_522_993
    fixtures.prepare_prereg(repo, suite_seed=fixture_seed)
    calls = []

    def sample_fixture(scenario, key, *, suite_seed, tune_access=None):
        assert suite_seed == fixture_seed and key.split_id == TUNE_SPLIT_ID
        inputs = _sample_episode(
            scenario, key, suite_seed=suite_seed, tune_access=tune_access
        )
        calls.append(
            (
                tune_access.purpose,
                key,
                inputs.sha256,
                inputs.plant_params,
                *(
                    values.tobytes()
                    for values in (
                        inputs.setpoint,
                        inputs.disturbance,
                        inputs.meas_noise,
                    )
                ),
            )
        )
        return inputs

    monkeypatch.setattr(evaluator, "_sample_episode", sample_fixture)
    run = evaluator.evaluate(repo, SUITE, "tune")
    fixtures.freeze_tuning_fixture(repo, run)
    snapshot = evidence_snapshot(repo, run)
    assert protocol.verify_replay_tuning(repo, run) == run.name
    assert [call[0] for call in calls] == ["evaluate", "evaluate", "replay", "replay"]
    assert [call[1].sample_index for call in calls[:2]] == [1, 0]
    assert [call[1:] for call in calls[:2]] == [call[1:] for call in calls[2:]]
    assert calls[0][-1] != calls[1][-1]
    assert evidence_snapshot(repo, run) == snapshot
    assert not (repo / fixtures.ATTEMPTS).exists()
