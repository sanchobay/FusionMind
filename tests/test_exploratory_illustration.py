"""Exploratory illustration run: dev split and temporary folders only."""

import ast
import csv
import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import numpy as np
import pytest
import test_preliminary_tuning as tuning_fixtures

from fusionmind import evaluator
from fusionmind.config import load_tier1_config
from fusionmind.controllers.pid import PID
from fusionmind.parameters import ConfigError
from fusionmind.protocol import Authorization, config_paths
from fusionmind.scenarios import base as scenarios
from fusionmind.scenarios.suite import Suite
from fusionmind.sim.runner import run_episode
from fusionmind.tuning import common
from fusionmind_exploratory import LABEL, illustrate
from fusionmind_exploratory.__main__ import main
from fusionmind_exploratory.bayes import CHOSEN_BY

PROJECT = Path(__file__).resolve().parents[1]
PACKAGE = PROJECT / "src" / "fusionmind_exploratory"
RANKING_WORDS = ("best method", "winner", "better", "beats", "outperforms")
OTHER_WORDS = (
    r"\bAI\b",
    r"(?i)machine learning",
    r"(?i)\blearns\b",
    r"(?i)intelligent",
    r"(?i)validated",
    r"(?i)realistic",
    r"(?i)\bfirst\b",
    r"\b(TRD|ADR|B1|B2|C_nom)\b",
    r"(?i)tier.?1",
)
dev_suite = tuning_fixtures.dev_suite


@pytest.fixture(scope="module")
def run_folder(tmp_path_factory):
    return illustrate.run(tmp_path_factory.mktemp("run") / "out", budget=12, seed=1)


def read_csv(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return lines[0], list(csv.DictReader(lines[1:]))


def docstrings():
    for path in sorted(PACKAGE.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(
                node, (ast.Module, ast.ClassDef, ast.FunctionDef)
            ) and ast.get_docstring(node):
                yield (
                    f"{path.name}:{getattr(node, 'name', 'module')}",
                    (ast.get_docstring(node)),
                )


def visible_texts(folder):
    yield "README.md", (PACKAGE / "README.md").read_text(encoding="utf-8")
    for name in illustrate.FILES:
        yield name, (folder / name).read_text(encoding="utf-8")
    yield from docstrings()


def test_run_writes_four_files_and_each_carries_the_label(run_folder):
    assert sorted(path.name for path in run_folder.iterdir()) == sorted(
        illustrate.FILES
    )
    for name in illustrate.FILES:
        raw = (run_folder / name).read_bytes()
        assert b"\r" not in raw and raw.endswith(b"\n")
        text = raw.decode("utf-8")
        if name.endswith(".csv"):
            assert text.splitlines()[0] == f"# {LABEL}"
        else:
            assert text.startswith('{\n  "label": "' + LABEL + '",\n')
            assert json.loads(text, object_pairs_hook=list)[0] == ("label", LABEL)
    assert LABEL == "exploratory · dev split · not evidence"


def test_search_trace_shows_one_method_and_its_lowest_score_so_far(run_folder):
    _, rows = read_csv(run_folder / "search_trace.csv")
    assert list(rows[0]) == [
        "evaluation",
        "chosen_by",
        "Kp",
        "Ki",
        "Kd",
        "score",
        "lowest_score_so_far",
    ]
    assert [row["evaluation"] for row in rows] == [str(i) for i in range(1, 13)]
    assert [row["chosen_by"] for row in rows[:8]] == [CHOSEN_BY[0]] * 8
    assert {row["chosen_by"] for row in rows[8:]} <= set(CHOSEN_BY[1:])
    scores = np.array([float(row["score"]) for row in rows])
    lowest = np.array([float(row["lowest_score_so_far"]) for row in rows])
    np.testing.assert_array_equal(lowest, np.minimum.accumulate(scores))
    for row in rows:
        for name, lower, upper in zip(
            ("Kp", "Ki", "Kd"),
            (illustrate.BOUNDS.lower.Kp, 0.0, 0.0),
            (illustrate.BOUNDS.upper.Kp, 0.6, 1.5),
            strict=True,
        ):
            assert lower <= float(row[name]) <= upper

    summary = json.loads((run_folder / "search_trace.json").read_text("utf-8"))
    assert summary["method"] == (
        "exploratory Bayesian optimization with a Gaussian-process model"
    )
    assert summary["reference"] == "[reference to be added by the paper author]"
    assert (summary["budget"], summary["seed"], summary["evaluations"]) == (12, 1, 12)
    assert len(summary["practice_cases"]) == 8
    assert summary["simulated_cases"] == 12 * 8
    assert summary["failed_evaluations"] == summary["steps_without_a_model_fit"] == 0
    assert summary["lowest_score"] == lowest[-1]
    assert list(summary["columns"]) == list(rows[0])
    # One method only: no other search method is named or shown next to it.
    for name in ("search_trace.csv", "search_trace.json"):
        text = (run_folder / name).read_text("utf-8").lower()
        assert not re.search(r"grid|cross-entropy|\bcem\b|random search", text)


def test_model_response_pairs_the_models_on_the_same_dev_inputs(run_folder, dev_suite):
    _, rows = read_csv(run_folder / "model_response.csv")
    models = ["one_equation_model", "second_order_model", "soft_limit_model"]
    assert list(rows[0]) == ["family", "sample", "time", "target", *models]
    summary = json.loads((run_folder / "model_response.json").read_text("utf-8"))
    assert summary["rows"] == len(rows) == 8 * 48
    assert list(summary["columns"]) == list(rows[0])
    assert summary["models"]["second_order_model"]["beta"] == illustrate.BETA
    assert summary["models"]["soft_limit_model"]["scale"] == illustrate.SOFT_LIMIT_SCALE

    # The fixed controller is the hand-set dev controller, as the core builds it.
    paths = config_paths(dev_suite.version)
    settings = tomllib.loads((PROJECT / paths["controllers"]).read_text("utf-8"))
    experiment = tomllib.loads((PROJECT / paths["experiments"]).read_text("utf-8"))
    ratio = load_tier1_config(PROJECT / paths["parameters"])["N"].value
    core = evaluator._controllers(
        evaluator.load_blocks(experiment, dev_suite, "dev"),
        settings,
        Authorization(),
        ratio,
    )["pid_fixed"].config
    stated = summary["controller"]
    assert (stated["Kp"], stated["Ki"], stated["Kd"]) == (core.Kp, core.Ki, core.Kd)
    assert stated["derivative_filter_ratio"] == core.N == ratio

    position = 0
    for case, family in zip(
        summary["practice_cases"],
        [f for f in dev_suite.families for _ in range(4)],
        strict=True,
    ):
        key = list(dev_suite.keys("dev", family))[case["sample"]]
        inputs = scenarios.sample_episode(
            family.scenario, key, suite_seed=dev_suite.suite_seed
        )
        assert case["family"] == family.scenario.id
        assert case["inputs_sha256"] == inputs.sha256
        assert case["delay_steps"] == inputs.plant_params.d
        block = rows[position : position + 48]
        position += 48
        assert {(row["family"], row["sample"]) for row in block} == {
            (family.scenario.id, str(case["sample"]))
        }
        assert [row["time"] for row in block] == [str(k) for k in range(48)]
        np.testing.assert_array_equal(
            [float(row["target"]) for row in block], inputs.setpoint
        )
        trace = run_episode(inputs, PID(core), dt=inputs.dt)
        np.testing.assert_array_equal(
            [float(row["one_equation_model"]) for row in block], trace.y_true
        )
        for model in models[1:]:
            values = np.array([float(row[model]) for row in block])
            assert np.isfinite(values).all() and (values != trace.y_true).any()


def test_same_arguments_repeat_the_files_and_the_seed_changes_only_the_trace(tmp_path):
    first = illustrate.run(tmp_path / "a", budget=10, seed=4)
    again = illustrate.run(tmp_path / "b", budget=10, seed=4)
    other = illustrate.run(tmp_path / "c", budget=10, seed=5)
    for name in illustrate.FILES:
        assert (first / name).read_bytes() == (again / name).read_bytes()
    assert (first / "search_trace.csv").read_bytes() != (
        other / "search_trace.csv"
    ).read_bytes()
    for name in ("model_response.csv", "model_response.json"):
        assert (first / name).read_bytes() == (other / name).read_bytes()


def test_no_ranking_words_in_outputs_readme_or_docstrings(run_folder):
    for name, text in visible_texts(run_folder):
        for word in RANKING_WORDS:
            assert not re.search(rf"(?i)\b{word}\b", text), (name, word)


def test_visible_text_follows_the_wording_rules(run_folder):
    for name, text in visible_texts(run_folder):
        for pattern in OTHER_WORDS:
            assert not re.search(pattern, text), (name, pattern)
        # The method name is allowed only with the word "exploratory" next to it.
        assert len(re.findall(r"(?i)optimi[sz]", text)) == len(
            re.findall(r"(?i)exploratory\s+Bayesian\s+optimization", text)
        ), name
    readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
    assert LABEL in readme
    assert "[reference to be added by the paper author]" in readme


def test_output_inside_a_results_folder_of_a_repository_is_refused(tmp_path):
    own = PROJECT / "results" / "exploratory-refused"
    with pytest.raises(ConfigError, match="results folder"):
        illustrate.run(own, budget=8)
    assert not own.exists()
    for marker in ("folder", "file"):
        repository = tmp_path / marker
        repository.mkdir()
        if marker == "folder":
            (repository / ".git").mkdir()
        else:
            (repository / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
        for target in (
            repository / "results",
            repository / "results" / "run",
            repository / "Results" / "a" / "b",
        ):
            with pytest.raises(ConfigError, match="results folder"):
                illustrate.run(target, budget=8)
            assert not target.exists()
    # A folder with that name outside a repository is an ordinary folder.
    plain = illustrate.run(tmp_path / "plain" / "results" / "run", budget=8)
    assert sorted(path.name for path in plain.iterdir()) == sorted(illustrate.FILES)


@pytest.mark.parametrize("protected_id", [1, 2, 7])
def test_protected_split_ids_are_refused(tmp_path, monkeypatch, protected_id):
    def forbidden(*args, **kwargs):
        pytest.fail("a protected key reached the sampler")

    monkeypatch.setattr(Suite, "split_id", lambda self, split: protected_id)
    monkeypatch.setattr(illustrate, "sample_episode", forbidden)
    with pytest.raises(ConfigError, match="practice cases only"):
        illustrate.run(tmp_path / "out", budget=8)
    assert not (tmp_path / "out").exists()


def test_illustration_reuses_the_guarded_dev_path_of_the_core():
    # The public sampler and the shared objective refuse every key outside dev.
    assert illustrate.sample_episode is scenarios.sample_episode
    assert illustrate.PIDObjective is common.PIDObjective
    assert illustrate.run_episode is run_episode


def test_invalid_budget_or_seed_writes_nothing(tmp_path, capsys):
    for arguments in ({"budget": 3}, {"budget": 0}, {"seed": -1}, {"budget": 8.5}):
        with pytest.raises(ConfigError):
            illustrate.run(tmp_path / "out", **arguments)
    with pytest.raises(SystemExit) as stopped:
        main(["--out", str(tmp_path / "out"), "--budget", "3"])
    assert stopped.value.code == 2
    assert not (tmp_path / "out").exists()
    assert capsys.readouterr().out.splitlines() == [LABEL]


def test_command_line_prints_the_label_before_anything_else(tmp_path, capsys):
    main(["--out", str(tmp_path / "cli"), "--budget", "10", "--seed", "3"])
    printed = capsys.readouterr().out
    assert printed.splitlines()[0] == LABEL
    assert str(tmp_path / "cli") in printed
    assert sorted(path.name for path in (tmp_path / "cli").iterdir()) == sorted(
        illustrate.FILES
    )
    for word in RANKING_WORDS:
        assert word not in printed.lower()
    refused = PROJECT / "results" / "exploratory-refused"
    with pytest.raises(SystemExit) as stopped:
        main(["--out", str(refused)])
    assert stopped.value.code == 2
    captured = capsys.readouterr()
    assert captured.out.splitlines() == [LABEL] and "results folder" in captured.err
    # The label also comes before the refusal when both streams share one pipe.
    shared = subprocess.run(
        [sys.executable, "-m", "fusionmind_exploratory", "--out", str(refused)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    lines = shared.stdout.decode("utf-8").splitlines()
    assert shared.returncode == 2 and not refused.exists()
    assert lines[0] == LABEL and "results folder" in lines[1]


def test_default_output_is_a_new_folder_under_the_system_temp_directory(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    first = illustrate.run(budget=8)
    second = illustrate.run(budget=8)
    assert first != second and first.parent == second.parent == tmp_path
    assert first.name.startswith("fusionmind-exploratory-")
    assert sorted(path.name for path in first.iterdir()) == sorted(illustrate.FILES)
