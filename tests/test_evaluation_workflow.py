"""M3 workflow tests. Protected episodes are synthetic stand-ins in temporary repositories."""

import ast
import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from fusionmind import evaluator, protocol
from fusionmind.config import canonical_json, canonical_sha256
from fusionmind.evaluator import evaluate, make_summary
from fusionmind.parameters import ConfigError
from fusionmind.protocol import ProtocolError
from fusionmind.provenance import validate_manifest, verify_ancestry, verify_payloads
from fusionmind.runtime import verification_environment
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import load_suite
from fusionmind.sim.inputs import (
    DEV_SPLIT_ID,
    TUNE_SPLIT_ID,
    EpisodeInputs,
    PlantParams,
    Streams,
)

PROJECT = Path(__file__).resolve().parents[1]
SUITE = "tier1-v1"
SUITE_PATH = f"configs/suites/{SUITE}.toml"
PARAMS = "configs/parameters/tier1.toml"
CONTROLLERS = "configs/controllers/tier1.toml"
SCHEDULE = f"configs/experiments/{SUITE}.toml"
PREREG = f"protocol/{SUITE}.prereg.toml"
GAINS = f"protocol/{SUITE}.gains.toml"
ATTEMPTS = f"results/{SUITE}/test/ATTEMPTS.jsonl"
CITATIONS = "docs/citations.toml"


def git(root, *args):
    return protocol.git(root, *args).decode().strip()


def write(root, path, value):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(value.encode() if isinstance(value, str) else value)
    return target


def commit(root):
    git(root, "add", "-A")
    git(root, "commit", "-m", "fixture")
    return git(root, "rev-parse", "HEAD")


FIXTURE_TEXT_FILES = (
    SUITE_PATH,
    PARAMS,
    CONTROLLERS,
    SCHEDULE,
    CITATIONS,
    "pyproject.toml",
    "requirements-lock.txt",
)


def copy_committed_text(source, dest):
    """Copy text in the LF form that the fixture's `* text eol=lf` rule commits.

    A Windows checkout of a `text=auto` file has CRLF line endings. Protected checks
    compare working files with committed blobs byte for byte, so fixtures must start
    with working files identical to the blobs Git records.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for name in FIXTURE_TEXT_FILES:
        copy_committed_text(PROJECT / name, tmp_path / name)
    shutil.copytree(
        PROJECT / "src/fusionmind",
        tmp_path / "src/fusionmind",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    write(
        tmp_path,
        "docs/RESEARCH_LOG.md",
        "# Fixture\n\n## Deviation D-01 — synthetic interruption\n",
    )
    write(tmp_path, ".gitattributes", "* text eol=lf\n")
    write(tmp_path, ".gitignore", "/results/tier1-v1/dev/\n")
    git(tmp_path, "init", "-b", "main")
    git(tmp_path, "config", "user.email", "fixture@example.invalid")
    git(tmp_path, "config", "user.name", "FusionMind fixture")
    git(tmp_path, "config", "commit.gpgsign", "false")
    commit(tmp_path)
    install_synthetic_tune_sampler(monkeypatch)
    return tmp_path


def suite(root):
    return load_suite(root / SUITE_PATH, root / PARAMS)


def prepare_prereg(root, *, tuning_edit=lambda text: text, suite_seed=103):
    suite_path = root / SUITE_PATH
    write(
        root,
        SUITE_PATH,
        re.sub(
            r"^(tune|test) = .*\n",
            "",
            suite_path.read_text(encoding="utf-8"),
            flags=re.MULTILINE,
        )
        .replace("dev = 4", "dev = 4\ntune = 2\ntest = 1")
        .replace("suite_seed = 103", f"suite_seed = {suite_seed}"),
    )
    schedule = (root / SCHEDULE).read_text(encoding="utf-8")
    # Final G2 configs already carry protected values; replace them with fixture sizes.
    schedule = re.sub(
        r"^test_(resamples|seed) = .*\n", "", schedule, flags=re.MULTILINE
    )
    schedule = re.sub(
        r"^variants = .*$",
        "# Ordered sensitivity grid pending G2.",
        schedule,
        flags=re.MULTILINE,
    )
    schedule = schedule.replace(
        "dev_seed = 912", "dev_seed = 912\ntest_seed = 8\ntest_resamples = 19"
    )
    schedule = schedule.replace(
        "# Ordered sensitivity grid pending G2.",
        "variants = [{alpha = 0.18}, {K = 1.1}]",
    )
    controls = (root / CONTROLLERS).read_text(encoding="utf-8")
    controls = controls.split("\n[tuning]\n", 1)[0].rstrip("\n") + "\n"
    fixture_settings = """
[tuning]
M = 8
n_T = 2
tuning_seed = 37
batch = [{scenario_index = 0, sample_index = 1}, {scenario_index = 0, sample_index = 0}]
[tuning.nominal]
alpha = 0.25
K = 1.1
d = 2
[tuning.bounds.lower]
Kp = 0.25
Ki = 0.0
Kd = 0.0
[tuning.bounds.upper]
Kp = 0.75
Ki = 0.25
Kd = 0.5
[tuning.grid]
n_Kp = 2
n_Ki = 2
n_Kd = 2
[tuning.cem]
population_size = 4
elite_count = 2
sigma0 = 0.3
sigma_min = 0.05
"""
    write(root, CONTROLLERS, controls + tuning_edit(fixture_settings))
    write(root, SCHEDULE, schedule)
    head = commit(root)
    frozen = "\n".join(
        f'"{name}" = "{protocol.digest((root / name).read_bytes())}"'
        for name in (SUITE_PATH, PARAMS, CONTROLLERS, SCHEDULE)
    )
    write(
        root,
        PREREG,
        f'suite_version = "{SUITE}"\nsuite_seed = {suite_seed}\ntest_split_id = 2\n'
        f'code_commit = "{head}"\n'
        f'verification_environment_sha256 = "{canonical_sha256(verification_environment())}"\n'
        f"[files]\n{frozen}\n",
    )
    commit(root)
    git(root, "tag", f"{SUITE}-prereg")


def freeze_tuning_fixture(root, output, *, gains=None, preview=False):
    manifest_path = output / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    relative = manifest_path.relative_to(root).as_posix()
    if git(root, "status", "--porcelain"):
        commit(root)
    lines = [
        f'protocol_hash = "{manifest["protocol_hash"]}"',
        "[tuning_manifests]",
        f'"{relative}" = "{protocol.digest(manifest_path.read_bytes())}"',
    ]
    for name, selected in (manifest["gains"] if gains is None else gains).items():
        lines.append(f"[gains.{name}]")
        lines.extend(f"{key} = {value!r}" for key, value in selected.items())
    draft = write(root, GAINS, "\n".join(lines) + "\n")
    if preview:
        cli(root, "verify", "--gains-lock", str(draft))
    commit(root)
    git(root, "tag", f"{SUITE}-gains")
    return manifest_path


def prepare_gains(root):
    with pytest.MonkeyPatch.context() as patch:
        synthetic_sampler(root, patch, "tune")
        output = evaluate(root, SUITE, "tune")
    return freeze_tuning_fixture(root, output)


def read_rows(run):
    with (run / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def journal(repo):
    return [json.loads(line) for line in (repo / ATTEMPTS).read_bytes().splitlines()]


def invoke_cli(repo, *args):
    # Protected CLI fixtures install the same synthetic sampler in each process.
    # The wrapper invokes the real parser; it is never a production entry point.
    launch = (
        "import runpy, sys; from pytest import MonkeyPatch; "
        "from fusionmind.cli import main; fixture = runpy.run_path(sys.argv.pop(1)); "
        "fixture['install_synthetic_tune_sampler'](MonkeyPatch()); main()"
    )
    return subprocess.run(
        [sys.executable, "-c", launch, __file__, "--root", str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def cli(repo, *args):
    result = invoke_cli(repo, *args)
    result.check_returncode()
    return result.stdout.strip()


def test_t_scn_01_02_04_and_t_rep_11_explicit_family_indices(repo):
    original = suite(repo)
    assert original.version == SUITE
    assert [
        (f.scenario.id, f.index, f.role, f.response) for f in original.families
    ] == [("step", 0, "primary", "step"), ("pulse", 1, "supplementary", "disturbance")]
    original_text = (repo / SUITE_PATH).read_text(encoding="utf-8")
    write(repo, SUITE_PATH, original_text + "# audit note\n")
    assert suite(repo).sha256 != original.sha256
    for old, new in (
        ("scenario_index = 1", "scenario_index = 0"),
        ("scenario_index = 1", "# missing index"),
        ('role = "primary"', 'role = "supplementary"'),
        ('role = "supplementary"', 'role = "other"'),
    ):
        write(repo, SUITE_PATH, original_text.replace(old, new, 1))
        with pytest.raises((ConfigError, KeyError)):
            suite(repo)


def test_t_scn_05_validation_without_sampling(repo):
    original = (repo / SUITE_PATH).read_text(encoding="utf-8")
    for old, new, error in (
        ("L_min = 12", "L_min = 48", "L_min"),
        ("disturbance_level = 0.0", "disturbance_std = 0.2", "stochastic"),
        (
            "disturbance_level = 0.0",
            "disturbance_level = 0.3, disturbance_start = 1",
            "disturbance",
        ),
        (
            "disturbance_level = 0.0",
            "disturbance_level = 0.0, x0 = 1.0",
            "r_initial == x0",
        ),
        (
            "disturbance_level = 0.0",
            "disturbance_level = 0.0, x0 = 9, r_initial = 9",
            "can clip",
        ),
        ('u_init_rule = "equilibrium"', 'u_init_rule = "unsupported"', "u_init_rule"),
        ('response_type = "step"', 'response_type = "unknown"', "response_type"),
    ):
        write(repo, SUITE_PATH, original.replace(old, new, 1))
        with pytest.raises(ConfigError, match=error):
            suite(repo)


def test_t_scn_05_clipping_and_rules_in_outputs(repo):
    original = (repo / SUITE_PATH).read_text(encoding="utf-8")
    write(
        repo,
        SUITE_PATH,
        original.replace("r_target = 2.0", "r_target = 9, r_initial = 9, x0 = 9"),
    )
    run = evaluate(repo, SUITE, "dev")
    pulse_rows = [row for row in read_rows(run) if row["family"] == "pulse"]
    assert {row["u_init_clipped"] for row in pulse_rows} == {"true", "false"}
    for row in pulse_rows:
        raw = float(row["x0"]) / float(row["K"])
        clipped = min(8.0, max(0.0, raw))
        assert float(row["u_init"]) == clipped
        assert row["u_init_clipped"] == str(raw != clipped).lower()
    assert verify_payloads(run)["u_init_rules"] == {
        "step": "equilibrium",
        "pulse": "equilibrium",
    }
    write(
        repo,
        SUITE_PATH,
        original.replace(
            'u_init_rule = "equilibrium"', 'u_init_rule = "fixed"\nu_init = 2.0', 1
        ),
    )
    assert (
        suite(repo).sha256
        != json.loads((run / "manifest.json").read_bytes())["suite_hash"]
    )


def test_t_rep_02_cmp_01_03_and_t_ctl_06_dev_runs(repo):
    first = Path(cli(repo, "evaluate"))
    second = Path(cli(repo, "evaluate"))
    for name in ("episodes.csv", "summary.json"):
        assert (first / name).read_bytes() == (second / name).read_bytes()
    rows = read_rows(first)
    assert len(rows) == 16 and {r["status"] for r in rows} == {"ok"}
    assert {r["controller"] for r in rows} == {"legacy_ffp", "pid_fixed"}
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        for name in (
            "episode_inputs_sha256",
            "alpha",
            "K",
            "d",
            "u_min",
            "u_max",
            "x0",
            "u_init",
        ):
            assert a[name] == b[name]
    manifest = verify_payloads(first)
    assert (
        manifest["episode_inputs_sha256"]
        == verify_payloads(second)["episode_inputs_sha256"]
    )
    assert json.loads((first / "summary.json").read_bytes()) == make_summary(
        rows, manifest["summary_settings"]
    )
    cli(repo, "verify", "--summary", str(first))


def test_t_cmp_02_split_keys_and_t_int_06_public_sampler_refuses(repo):
    prepare_prereg(repo)
    spec = suite(repo)
    family = spec.families[0]
    keys = [next(spec.keys(split, family)) for split in ("dev", "tune", "test")]
    assert len(set(keys)) == 3 and {key.split_id for key in keys} == {0, 1, 2}
    for key in keys[1:]:
        with pytest.raises(ConfigError, match="guarded evaluator"):
            sample_episode(family.scenario, key, suite_seed=spec.suite_seed)
        with pytest.raises(ConfigError, match="guarded evaluator"):
            family.scenario.build_inputs(key, Streams.from_key(spec.suite_seed, key))

    source = PROJECT / "src" / "fusionmind"
    sites = {"_sample_episode": set(), "_build_inputs": set()}
    for file in source.rglob("*.py"):
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", None))
                if name in sites:
                    sites[name].add(file.relative_to(source).as_posix())
    assert sites == {
        "_sample_episode": {"scenarios/base.py", "evaluator.py"},
        "_build_inputs": {"scenarios/base.py"},
    }


def test_t_cmp_08_exact_dev_schedule_and_t_met_08_raising_runner(repo, monkeypatch):
    normal = evaluator.run_episode

    def fail_pid(inputs, controller, *, dt):
        if controller.name == "pid_fixed":
            raise ArithmeticError("synthetic failure")
        return normal(inputs, controller, dt=dt)

    monkeypatch.setattr(evaluator, "run_episode", fail_pid)
    experiment = (
        (repo / SCHEDULE)
        .read_text(encoding="utf-8")
        .replace('families = ["step", "pulse"]', 'families = ["pulse"]', 1)
        + '\n[[blocks]]\nid = "extra-dev"\nsplit = "dev"\nfamilies = ["step"]\ncontrollers = ["pid_fixed"]\n'
    )
    write(repo, SCHEDULE, experiment)
    output = evaluate(repo, SUITE, "dev")
    rows = read_rows(output)
    assert [(r["block"], r["family"], r["controller"]) for r in rows] == (
        [
            ("dev", "pulse", name)
            for _ in range(4)
            for name in ("legacy_ffp", "pid_fixed")
        ]
        + [("extra-dev", "step", "pid_fixed")] * 4
    )
    failures = [r for r in rows if r["status"] == "failed"]
    assert len(failures) == 8
    assert all(
        r["iae"] == "failed" and "ArithmeticError" in r["failure"] for r in failures
    )


def test_t_int_02_and_t_prv_01_02_split_fields_and_payloads(repo, monkeypatch):
    with pytest.raises(ProtocolError, match="git"):
        evaluate(repo, SUITE, "tune")
    prepare_prereg(repo)
    with monkeypatch.context() as patch:
        calls = synthetic_sampler(repo, patch, "tune")
        tune = evaluate(repo, SUITE, "tune")
    assert [key.sample_index for key in calls] == [1, 0]
    assert [
        item["key"]["sample_index"] for item in verify_payloads(tune)["tuning_batch"]
    ] == [1, 0]
    assert verify_payloads(tune)["budget_used"] == {
        "B1": 0,
        "B2": 8,
        "C": 8,
        "C_nom": 8,
    }
    manifest = verify_payloads(tune)
    assert (
        manifest["protocol_hash"]
        and manifest["gains_hash"] is None
        and manifest["attempt_id"] is None
    )
    with pytest.raises(ProtocolError, match="clean"):
        evaluate(repo, SUITE, "test")  # uncommitted tuning output is dirty
    dev = evaluate(repo, SUITE, "dev")
    manifest = verify_payloads(dev)
    assert manifest["schema_version"] == "3"
    assert all(
        manifest[field] is None
        for field in (
            "protocol_lock",
            "protocol_hash",
            "gains_lock",
            "gains_hash",
            "attempt_id",
        )
    )
    (dev / "episodes.csv").write_bytes(b"tampered")
    with pytest.raises(ProtocolError, match="payload hash mismatch"):
        verify_payloads(dev)


def synthetic_inputs(scenario, key, *, suite_seed):
    n = scenario.horizon_steps
    if scenario.id == "step":
        r = np.r_[np.full(5, 2.0), np.full(n - 5, 3.0)]
        disturbance = np.zeros(n)
    else:
        r = np.full(n, 2.0)
        disturbance = np.r_[np.zeros(12), np.full(8, -0.4), np.zeros(n - 20)]
    # Synthetic arrays with seed-dependent noise, independent of the real suite RNG.
    noise = np.full(n, (suite_seed % 101) / 1_000_000)
    return EpisodeInputs(
        key, PlantParams(0.2, 1, 1, 0, 8), r, disturbance, noise, 2, 2, 1
    )


def install_synthetic_tune_sampler(monkeypatch):
    real = evaluator._sample_episode

    def sample(scenario, key, *, suite_seed, tune_access=None, test_access=None):
        if key.split_id == DEV_SPLIT_ID:
            return real(scenario, key, suite_seed=suite_seed)
        assert key.split_id == TUNE_SPLIT_ID
        protocol.require_tune_access(tune_access)
        return synthetic_inputs(scenario, key, suite_seed=suite_seed)

    monkeypatch.setattr(evaluator, "_sample_episode", sample)


def synthetic_sampler(repo, monkeypatch, split, *, interrupt=False):
    calls = []
    fallback = evaluator._sample_episode

    def synthetic(scenario, key, *, suite_seed, tune_access=None, test_access=None):
        if key.split_id != {"test": 2, "tune": 1}[split]:
            return fallback(
                scenario,
                key,
                suite_seed=suite_seed,
                tune_access=tune_access,
                test_access=test_access,
            )
        if split == "test":
            assert journal(repo)[-1]["status"] == "started"
            protocol.require_test_sample(test_access, scenario, key, suite_seed)
        else:
            protocol.require_tune_access(tune_access)
        calls.append(key)
        if interrupt:
            raise RuntimeError("simulated interruption")
        return synthetic_inputs(scenario, key, suite_seed=suite_seed)

    monkeypatch.setattr(evaluator, "_sample_episode", synthetic)
    return calls


@pytest.mark.parametrize(
    "artifact",
    [SUITE_PATH, PARAMS, CONTROLLERS, SCHEDULE, "src/fusionmind/sim/runner.py"],
)
def test_t_scn_03_and_t_int_03_committed_frozen_changes_rejected(
    repo, artifact, monkeypatch
):
    prepare_prereg(repo)
    prepare_gains(repo)
    cli(repo, "verify", "--frozen")
    path = repo / artifact
    path.write_bytes(path.read_bytes() + b"\n# changed after freeze\n")
    commit(repo)
    with pytest.raises(subprocess.CalledProcessError, match="non-zero exit status 2"):
        cli(repo, "verify", "--frozen")
    calls = synthetic_sampler(repo, monkeypatch, "test")
    for split in ("tune", "test"):
        with pytest.raises(ProtocolError, match="hash mismatch|code or dependency"):
            evaluate(repo, SUITE, split)
    assert not calls and not (repo / ATTEMPTS).exists()


def test_t_int_04_dirty_tree_and_missing_gains_refused(repo, monkeypatch):
    prepare_prereg(repo)
    calls = synthetic_sampler(repo, monkeypatch, "test")
    with pytest.raises(ProtocolError, match="gains"):
        evaluate(repo, SUITE, "test")
    prepare_gains(repo)
    write(repo, "untracked", "dirty")
    for split in ("tune", "test"):
        with pytest.raises(ProtocolError, match="clean"):
            evaluate(repo, SUITE, split)
    assert not calls and not (repo / ATTEMPTS).exists()


def test_t_int_05_09_10_attempt_order_interruption_and_repeat(repo, monkeypatch):
    prepare_prereg(repo)
    prepare_gains(repo)
    calls = synthetic_sampler(repo, monkeypatch, "test", interrupt=True)
    with pytest.raises(RuntimeError, match="interruption"):
        evaluate(repo, SUITE, "test")
    assert len(calls) == 1 and [r["status"] for r in journal(repo)] == ["started"]
    commit(repo)
    calls = synthetic_sampler(repo, monkeypatch, "test")
    for options in ({}, {"rerun": True}, {"rerun": True, "deviation": "wrong"}):
        with pytest.raises(ProtocolError, match="deviation"):
            evaluate(repo, SUITE, "test", **options)
    assert not calls

    first = evaluate(repo, SUITE, "test", rerun=True, deviation="D-01")
    manifest = verify_payloads(first)
    assert manifest["attempt_id"].endswith("attempt-2") and manifest["gains_hash"]
    for lock in ("protocol_lock", "gains_lock"):
        with pytest.raises(ProtocolError, match="manifest lock fields"):
            validate_manifest({**manifest, lock: None})
    assert [r["status"] for r in journal(repo)] == ["started", "started", "completed"]
    assert len(calls) == 2
    assert manifest["blocks"] == ["E-P", "E-S", "E-A", "E-X"]
    rows = read_rows(first)
    assert {r["family"] for r in rows if r["block"] == "E-P"} == {"step"}
    assert {r["variant"] for r in rows if r["block"] == "E-S"} == {"0", "1"}
    commit(repo)
    git(repo, "tag", f"{SUITE}-results")
    verify_ancestry(repo, first)
    second = evaluate(repo, SUITE, "test", rerun=True, deviation="D-01")
    assert (
        verify_payloads(second)["episode_inputs_sha256"]
        == manifest["episode_inputs_sha256"]
    )


def test_t_int_11_reused_test_split_id_refused(repo, monkeypatch):
    prepare_prereg(repo)
    prepare_gains(repo)
    write(repo, "protocol/retired.prereg.toml", "test_split_id = 2\n")
    commit(repo)
    calls = synthetic_sampler(repo, monkeypatch, "test")
    with pytest.raises(ProtocolError, match="already appears"):
        evaluate(repo, SUITE, "test")
    assert not calls and not (repo / ATTEMPTS).exists()


def test_t_int_01_12_tag_ancestry_and_tuning_manifest_integrity(repo, monkeypatch):
    prepare_prereg(repo)
    manifest_path = prepare_gains(repo)
    calls = synthetic_sampler(repo, monkeypatch, "test")
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "tag", "-f", f"{SUITE}-gains", "HEAD~3")
    with pytest.raises(ProtocolError, match="ancestor"):
        evaluate(repo, SUITE, "test")
    git(repo, "tag", "-f", f"{SUITE}-gains", head)
    manifest_path.write_bytes(manifest_path.read_bytes() + b"\n")
    commit(repo)
    with pytest.raises(
        ProtocolError, match="manifest.json does not match|tuning manifest"
    ):
        evaluate(repo, SUITE, "test")
    assert not calls and not (repo / ATTEMPTS).exists()


def test_t_rep_05_analytic_metric_reference():
    from fusionmind.controllers.legacy_ffp import LegacyFFP
    from fusionmind.metrics import measure
    from fusionmind.sim.inputs import EpisodeKey
    from fusionmind.sim.runner import run_episode

    n = 24
    r = np.ones(n)
    inputs = EpisodeInputs(
        EpisodeKey("analytic", 0, 0, 0),
        PlantParams(0.2, 1, 0, -100, 100),
        r,
        np.zeros(n),
        np.zeros(n),
        0,
        0,
        1,
    )
    trace = run_episode(inputs, LegacyFFP(0.5), dt=1)
    result = measure(trace, inputs, None, 1e-9)
    assert result.iae == pytest.approx((1 - 0.7**n) / 0.3, abs=0, rel=1e-12)
    assert result.control_tv == pytest.approx(
        1.5 + 0.5 * (1 - 0.7 ** (n - 1)), abs=0, rel=1e-12
    )


def test_t_met_08_t_sta_01_04_mixed_families_keep_failed_step_metrics_na(repo):
    spec = suite(repo)
    block = evaluator.Block(
        "mixed", ("step", "pulse"), ("C", "B2"), ({},), (("C", "B2"),)
    )
    rows = []
    for family in spec.families:
        for key in list(spec.keys("dev", family))[:3]:
            inputs = sample_episode(family.scenario, key, suite_seed=spec.suite_seed)
            for name in block.controllers:
                if family.response == "disturbance":
                    metrics = evaluator.EpisodeMetrics(failure="synthetic failure")
                else:
                    difference = float(name == "C")
                    metrics = evaluator.EpisodeMetrics(
                        iae=3 + difference,
                        overshoot=2 + difference,
                        settling_time=4 + difference,
                        control_tv=2,
                        saturation_fraction=0,
                        not_settled=False,
                    )
                rows.append(evaluator._row(block, 0, family, inputs, name, metrics))

    failed = [row for row in rows if row["status"] == "failed"]
    assert len(failed) == 6
    assert all(row["iae"] == "failed" for row in failed)
    assert all(
        row["overshoot"] == row["settling_time"] == row["not_settled"] == "N/A"
        for row in failed
    )
    settings = {"resamples": 91, "seed": 123, "contrasts": {"mixed": block.contrasts}}
    result = make_summary(rows, settings)
    assert canonical_json(result) == canonical_json(make_summary(rows, settings))
    [comparison] = result["comparisons"]
    for name in ("overshoot", "settling_time"):
        metric = comparison["metrics"][name]
        assert metric["n"] == 3 and metric["omitted_na"] == 3
        assert len(metric["failure_list"]) == 3
        assert metric["median_delta"] == 1.0 and metric["ci95"] == [1.0, 1.0]
        assert metric["both_ok_ci95"] == [1.0, 1.0]
        assert metric["failures"]["both_failed"] == 0
    iae = comparison["metrics"]["iae"]
    assert iae["n"] == 6 and iae["median_delta"] == 0.0
    assert iae["failures"]["both_failed"] == 3
    [candidate] = [
        x
        for x in result["aggregates"]
        if x["family"] is None and x["controller"] == "C"
    ]
    assert candidate["metrics"]["overshoot"] == {
        "n": 3,
        "n_failed": 0,
        "n_na": 3,
        "failure_rate": 0.0,
        "lower_median": 3.0,
        "ok_lower_median": 3.0,
    }
    assert candidate["metrics"]["iae"]["n_failed"] == 3
    assert candidate["metrics"]["iae"]["failure_rate"] == 0.5
    [pulse] = [
        x
        for x in result["aggregates"]
        if x["family"] == "pulse" and x["controller"] == "C"
    ]
    assert pulse["metrics"]["overshoot"]["n"] == 0
    assert pulse["metrics"]["overshoot"]["failure_rate"] is None
    assert pulse["metrics"]["overshoot"]["lower_median"] is None


@pytest.mark.parametrize("archive", [False, True], ids=["deleted", "renamed"])
def test_t_int_11_history_remembers_retired_prereg_locks(repo, monkeypatch, archive):
    prepare_prereg(repo)
    prepare_gains(repo)
    old = "tier1-v2"
    path = write(
        repo,
        f"protocol/{old}.prereg.toml",
        f'suite_version = "{old}"\nsuite_seed = 901\ntest_split_id = 2\n',
    )
    commit(repo)
    git(repo, "tag", "-a", f"{old}-prereg", "-m", "synthetic historical fixture")
    if archive:
        path.rename(repo / "protocol" / "retired.txt")
    else:
        path.unlink()
    commit(repo)

    calls = synthetic_sampler(repo, monkeypatch, "test")
    with pytest.raises(
        ProtocolError, match="historical prereg lock at tier1-v2-prereg"
    ):
        evaluate(repo, SUITE, "test")
    assert not calls and not (repo / ATTEMPTS).exists()


def test_t_int_11_unrelated_or_invalid_tags_do_not_reserve_split_ids(repo):
    prepare_prereg(repo)
    prepare_gains(repo)
    cases = (
        ("other-v2", 'suite_version = "other-v2"\ntest_split_id = 2\n'),
        ("tier1-v2", 'suite_version = "different"\ntest_split_id = 2\n'),
        ("tier1-v03", 'suite_version = "tier1-v03"\ntest_split_id = 2\n'),
        ("tier1-v4", "this is invalid toml"),
        ("tier1-v5", 'suite_version = "tier1-v5"\ntest_split_id = "2"\n'),
        ("tier1-v6", 'suite_version = "tier1-v6"\ntest_split_id = 2.0\n'),
    )
    for label, content in cases:
        path = write(repo, f"protocol/{label}.prereg.toml", content)
        commit(repo)
        git(repo, "tag", f"{label}-prereg")
        path.unlink()
        commit(repo)
    git(repo, "tag", "tier1-v7-prereg")  # No matching lock in the tagged commit.
    auth = protocol.authorize(
        repo,
        suite(repo),
        "test",
        (SUITE_PATH, PARAMS, CONTROLLERS, SCHEDULE),
    )
    assert auth.gains_hash and not (repo / ATTEMPTS).exists()


def test_t_int_02_tune_closed_after_matching_gains_tag(repo, monkeypatch):
    prepare_prereg(repo)
    paths = (SUITE_PATH, PARAMS, CONTROLLERS, SCHEDULE)
    git(repo, "tag", "other-v1-gains")
    assert protocol.authorize(repo, suite(repo), "tune", paths).gains_hash is None
    manifest_path = prepare_gains(repo)
    calls = synthetic_sampler(repo, monkeypatch, "tune")
    with pytest.raises(ProtocolError, match="tune is closed after tier1-v1-gains"):
        evaluate(repo, SUITE, "tune")
    assert not calls
    assert sorted(
        p.parent.name
        for p in (repo / "results" / SUITE / "tune").glob("*/manifest.json")
    ) == [manifest_path.parent.name]


@pytest.mark.parametrize("failure", ["staging", "publication"])
def test_failed_publication_leaves_no_empty_result_directories(
    repo, monkeypatch, failure
):
    with monkeypatch.context() as patch:
        if failure == "staging":
            original = Path.write_bytes

            def fail_payload(path, data):
                if path.name == "summary.json":
                    raise OSError("synthetic staging failure")
                return original(path, data)

            patch.setattr(Path, "write_bytes", fail_payload)
        else:

            def fail_rename(path, target):
                raise OSError("synthetic publication failure")

            patch.setattr(Path, "rename", fail_rename)
        with pytest.raises(OSError, match=f"synthetic {failure} failure"):
            evaluate(repo, SUITE, "dev")
    assert not (repo / "results").exists()
    assert not list(repo.glob(".run-*"))

    output = evaluate(repo, SUITE, "dev")
    assert verify_payloads(output)["code_dirty"] is False
    baseline = verify_payloads(output)["payload_sha256"]
    write(repo, "dirty.txt", "synthetic local change")
    repeated = evaluate(repo, SUITE, "dev")
    manifest = verify_payloads(repeated)
    assert manifest["code_dirty"] is True and manifest["payload_sha256"] == baseline


def test_fixture_text_copy_uses_the_committed_lf_bytes(tmp_path):
    # Reproduces a Windows `text=auto` checkout, independent of the host platform.
    source = write(tmp_path, "crlf/citations.toml", b'a = "1"\r\nb = "2"\r\n')
    copy_committed_text(source, tmp_path / "fixture/citations.toml")
    assert (tmp_path / "fixture/citations.toml").read_bytes() == b'a = "1"\nb = "2"\n'


def test_fixture_working_files_equal_committed_blobs(repo):
    def assert_blob_identity(names):
        for name in names:
            blob = protocol.git(repo, "show", f"HEAD:{name}")
            assert (repo / name).read_bytes() == blob, name
            assert b"\r\n" not in blob, name

    assert_blob_identity((*FIXTURE_TEXT_FILES, ".gitattributes"))
    prepare_prereg(repo)
    assert_blob_identity((PREREG, SUITE_PATH, CONTROLLERS, SCHEDULE))
    assert protocol.digest((repo / CITATIONS).read_bytes()) == protocol.digest(
        protocol.git(repo, "show", f"HEAD:{CITATIONS}")
    )


def test_crlf_working_copy_of_a_committed_lock_is_refused(repo):
    # A text-mode write on Windows emits CRLF, while Git commits LF. After staging,
    # Git normalizes the copy to the committed blob, so the tree looks clean. The
    # verifier must keep comparing exact bytes rather than normalizing artifacts.
    prepare_prereg(repo)
    lock = repo / PREREG
    lock.write_bytes(lock.read_bytes().replace(b"\n", b"\r\n"))
    git(repo, "add", "-A")
    assert not git(repo, "status", "--porcelain", "--untracked-files=all")
    assert b"\r\n" not in protocol.git(repo, "show", f"HEAD:{PREREG}")
    for split in ("tune", "test"):
        with pytest.raises(ProtocolError, match=f"{PREREG} does not match"):
            protocol.authorize(
                repo, suite(repo), split, protocol.config_paths(SUITE).values()
            )
    assert not (repo / "results").exists()
