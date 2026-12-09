"""Open bench checks. Practice (dev split) cases and synthetic stand-ins only."""

import ast
import csv
import inspect
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import astuple, replace
from math import inf, nextafter
from pathlib import Path

import numpy as np
import pytest

import fusionmind_openbench as openbench
from fusionmind.parameters import ConfigError
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import load_suite
from fusionmind.sim.inputs import DEV_SPLIT_ID
from fusionmind.tuning import common
from fusionmind.tuning.cem import CEM
from fusionmind.tuning.common import (
    CandidateBudget,
    CandidateResult,
    Gains,
    ObjectiveEpisode,
    PIDObjective,
    TuningResult,
)
from fusionmind.tuning.grid import GridSearch
from fusionmind_openbench import (
    LABEL,
    PRACTICE_BOUNDS,
    PracticeObjective,
    RandomSearch,
    Registry,
    TunerPlugin,
    api,
    practice_objective,
    run_bench,
    runner,
)
from fusionmind_openbench import __main__ as command

PROJECT = Path(__file__).resolve().parents[1]
PACKAGE = PROJECT / "src" / "fusionmind_openbench"
RESERVED = ("B1", "B2", "C", "C_nom", "legacy_ffp", "pid_fixed")
RESERVED_SPELLINGS = sorted(
    {
        spelling
        for name in RESERVED
        for spelling in (name, name.lower(), name.upper(), name.title())
    }
)
RANKING = re.compile(
    r"\b(best|winners?|better|beats?|worse|worst|wins|outperforms?|rank(s|ed|ing)?)\b",
    re.IGNORECASE,
)
WORDING = re.compile(
    r"AI-powered|AI controller|machine learning|neural network|\blearns\b|validated"
    r"|realistic|flight-ready|breakthrough|\bfirst\b|fusion engine simulator"
    r"|tamper-proof|pre-registered|\bAI\b|intelligent|optimi[sz]ation"
    r"|\b(best|winner|better|beats)\b",
    re.IGNORECASE,
)
INTERNAL_CODES = re.compile(
    r"\b(G[0-4]|G2b|G4-[IE]|M[1-7]|C-05|C-18|C-20|TRD|ADR|U-07|tier1-v1|Tier 1"
    r"|B1|B2|C_nom|E-P|legacy_ffp)\b"
)
PLUGIN_FILE = '''"""A deterministic plug-in written outside the package."""

from fusionmind_openbench import CandidateBudget, Gains, register


@register
class Diagonal:
    """Evenly spaced points on the diagonal of the box. It needs no seed."""

    name = "diagonal"

    def tune(self, objective, bounds, budget_candidates, seed):
        budget = CandidateBudget(self.name, objective, budget_candidates)
        low, high = bounds.lower, bounds.upper
        for step in range(budget_candidates):
            part = step / max(1, budget_candidates - 1)
            budget.evaluate(
                Gains(
                    low.Kp + part * (high.Kp - low.Kp),
                    low.Ki + part * (high.Ki - low.Ki),
                    low.Kd + part * (high.Kd - low.Kd),
                )
            )
        return budget.finish()
'''


def practice_cases():
    """The practice cases, built the way the core's own practice tests build them."""
    suite = load_suite(
        PROJECT / "configs/suites/tier1-v1.toml",
        PROJECT / "configs/parameters/tier1.toml",
    )
    cases = [
        ObjectiveEpisode(
            sample_episode(family.scenario, key, suite_seed=suite.suite_seed), suite
        )
        for family in suite.families
        for key in suite.keys("dev", family)
    ]
    return suite, cases


@pytest.fixture
def practice():
    return practice_objective()


@pytest.fixture
def report():
    return run_bench(["random_search"], budget=2, seed=1)


@pytest.fixture
def marked_repository(tmp_path):
    """A folder that looks like a repository to the bench: it holds a `.git` entry."""
    root = tmp_path / "repository"
    (root / ".git").mkdir(parents=True)
    return root


@pytest.fixture
def global_random_state():
    saved = random.getstate(), np.random.get_state()
    yield
    random.setstate(saved[0])
    np.random.set_state(saved[1])


class Named(RandomSearch):
    """The example under another name. It records what the bench hands to it."""

    def __init__(self, name, received=None):
        self.name = name
        self.received = [] if received is None else received

    def tune(self, objective, bounds, budget_candidates, seed):
        self.received.append((self.name, objective, bounds, budget_candidates, seed))
        return super().tune(objective, bounds, budget_candidates, seed)


def registry_of(*names, received=None):
    registry = Registry()
    for name in names:
        registry.register(lambda name=name: Named(name, received), name=name)
    return registry


def in_bounds(gains, bounds=PRACTICE_BOUNDS):
    return all(
        low <= value <= high
        for low, value, high in zip(
            astuple(bounds.lower), astuple(gains), astuple(bounds.upper), strict=True
        )
    )


def test_the_tests_run_against_this_checkout_and_the_label_is_the_agreed_text():
    assert Path(openbench.__file__).resolve().parent == PACKAGE
    assert LABEL == "exploratory · dev split · not evidence"


# Registry


def test_registry_registers_lists_and_creates_fresh_tuners():
    registry = Registry()

    @registry.register
    class Zeta(RandomSearch):
        name = "zeta"

    assert registry.register(lambda: Named("alpha"), name="alpha")
    assert registry.names() == ("alpha", "zeta")
    one, two = registry.create("zeta"), registry.create("zeta")
    assert type(one) is type(two) is Zeta and one is not two
    assert registry.create("alpha").name == "alpha"
    assert "random_search" in openbench.names()
    assert type(openbench.create("random_search")) is RandomSearch
    with pytest.raises(ConfigError, match="unknown tuner 'nobody'; registered: alpha"):
        registry.create("nobody")


def test_registry_refuses_duplicates_in_any_letter_case():
    registry = registry_of("my_search")
    for name in ("my_search", "My_Search", "MY_SEARCH"):
        with pytest.raises(ConfigError, match="already registered"):
            registry.register(lambda: Named("my_search"), name=name)
    with pytest.raises(ConfigError, match="already registered"):
        openbench.register(RandomSearch)
    assert registry.names() == ("my_search",)


@pytest.mark.parametrize("name", RESERVED_SPELLINGS)
def test_registry_refuses_the_names_reserved_for_the_planned_comparison(name):
    registry = Registry()
    with pytest.raises(ConfigError, match="reserved for the planned comparison"):
        registry.register(lambda: Named(name), name=name)
    assert registry.names() == ()


def test_core_tuners_keep_their_reserved_names_out_of_the_registry():
    registry = Registry()
    for tuner in (GridSearch, CEM):
        with pytest.raises(ConfigError, match="reserved"):
            registry.register(tuner)
    registry.register(lambda: GridSearch(2, 2, 2), name="grid_under_another_name")
    with pytest.raises(ConfigError, match="must match the registered name"):
        registry.create("grid_under_another_name")


@pytest.mark.parametrize("name", ["", "my search", "né", "a/b", "-x", None, 3])
def test_registry_refuses_names_that_are_not_plain_identifiers(name):
    with pytest.raises(ConfigError):
        Registry().register(lambda: Named("x"), name=name)


def test_registry_refuses_objects_that_do_not_follow_the_contract():
    registry = Registry()
    with pytest.raises(ConfigError, match="fresh object"):
        registry.register(RandomSearch())
    with pytest.raises(ConfigError, match="needs a name"):
        registry.register(lambda: RandomSearch())

    class NoTune:
        name = "no_tune"

    class OldCall:
        name = "old_call"

        def tune(self, episodes, budget_episodes, seed):
            raise AssertionError("the superseded call must never run")

    registry.register(NoTune)
    registry.register(OldCall)
    with pytest.raises(ConfigError, match="needs a name and a tune"):
        registry.create("no_tune")
    with pytest.raises(ConfigError, match="tune must accept"):
        registry.create("old_call")


# Contract


@pytest.mark.parametrize(
    "tuner",
    [GridSearch(2, 2, 2), CEM(4, 2, 0.3, 0.05), RandomSearch()],
    ids=["grid_search", "cross_entropy_search", "example"],
)
def test_core_tuners_and_the_example_satisfy_the_plugin_protocol(tuner):
    assert isinstance(tuner, TunerPlugin)
    assert isinstance(tuner.name, str) and tuner.name
    expected = list(inspect.signature(TunerPlugin.tune).parameters)
    assert expected == ["self", "objective", "bounds", "budget_candidates", "seed"]
    assert list(inspect.signature(type(tuner).tune).parameters) == expected


def test_protocol_rejects_other_objects_and_the_api_reexports_core_objects():
    class NameOnly:
        name = "name_only"

    assert not isinstance(NameOnly(), TunerPlugin)
    assert not isinstance(object(), TunerPlugin)
    for name in ("CandidateBudget", "GainBounds", "Gains", "Objective", "TuningResult"):
        assert getattr(api, name) is getattr(common, name)
        assert getattr(openbench, name) is getattr(common, name)


class GridUnderTest(GridSearch):
    name = "grid_under_test"


class CrossEntropyUnderTest(CEM):
    name = "cross_entropy_under_test"


@pytest.mark.parametrize(
    "factory",
    [lambda: GridUnderTest(2, 2, 2), lambda: CrossEntropyUnderTest(4, 2, 0.3, 0.05)],
    ids=["grid", "cross_entropy"],
)
def test_a_core_tuner_under_another_name_passes_the_bench_checks_unchanged(factory):
    name = factory().name
    registry = Registry()
    registry.register(factory, name=name)
    [row] = run_bench([name], budget=8, seed=37, registry=registry).rows()
    assert (row["tuner"], row["budget_used"], row["episodes_used"]) == (name, 8, 64)


# Example plug-in


def test_example_stays_in_bounds_and_uses_exactly_the_budget(practice):
    result = RandomSearch().tune(practice, PRACTICE_BOUNDS, 200, 5)
    assert isinstance(result, TuningResult) and result.tuner == "random_search"
    assert result.budget_used == len(practice.log) == 200
    assert result.episodes_used == 200 * practice.episode_count == 1600
    assert all(in_bounds(record.gains) for record in result.candidates)
    assert len({record.gains for record in result.candidates}) == 200
    assert result.selected is min(result.candidates, key=lambda record: record.rank)


def test_example_is_deterministic_for_a_seed_and_differs_for_another():
    same, again, other = (
        RandomSearch().tune(practice_objective(), PRACTICE_BOUNDS, 16, seed)
        for seed in (11, 11, 12)
    )
    assert same == again
    assert same.candidate_log_csv() == again.candidate_log_csv()
    assert {record.gains for record in same.candidates}.isdisjoint(
        record.gains for record in other.candidates
    )


@pytest.mark.parametrize(
    ("budget", "seed"), [(4, None), (4, -1), (4, True), (4, 1.5), (0, 1), (-2, 1)]
)
def test_example_refuses_an_invalid_seed_or_budget_before_any_episode(
    practice, monkeypatch, budget, seed
):
    def forbidden(*args, **kwargs):
        pytest.fail("an invalid request reached the simulator")

    monkeypatch.setattr(common, "run_episode", forbidden)
    with pytest.raises(ConfigError):
        RandomSearch().tune(practice, PRACTICE_BOUNDS, budget, seed)
    assert practice.log == []


# Practice cases


def test_practice_objective_holds_every_practice_case_in_suite_order(practice):
    _, cases = practice_cases()
    keys = [case.inputs.key for case in cases]
    assert [(key.scenario_index, key.sample_index) for key in keys] == [
        (index, sample) for index in (0, 1) for sample in range(4)
    ]
    assert {key.split_id for key in keys} == {DEV_SPLIT_ID} == {0}
    assert practice.episode_count == len(cases) == 8
    assert practice.input_hashes == tuple(case.inputs.sha256 for case in cases)
    assert practice_objective(PROJECT).input_hashes == practice.input_hashes
    with pytest.raises(ConfigError, match="cannot find the practice cases"):
        practice_objective(PROJECT / "src")


def test_the_score_is_the_core_objective_unchanged(practice):
    suite, cases = practice_cases()
    ratio = suite.families[0].scenario.parameters["N"].value
    core = PIDObjective(cases, ratio=ratio, epsilon=suite.epsilon.value)
    budget = CandidateBudget("check", practice, 3)
    for gains in (PRACTICE_BOUNDS.lower, PRACTICE_BOUNDS.upper, Gains(0.5, 0.1, 0.2)):
        record = budget.evaluate(gains)
        assert record.result == core(gains)
        assert record.result.failure_count == 0 and record.result.episodes_used == 8
    assert [entry[0] for entry in practice.log] == [
        record.gains for record in budget.finish().candidates
    ]


def test_a_key_outside_the_practice_split_is_refused():
    suite, cases = practice_cases()
    ratio = suite.families[0].scenario.parameters["N"].value
    inputs = cases[0].inputs
    # A synthetic stand-in: practice data relabelled with a split id that belongs
    # to no split of this suite. No other split is sampled or named here.
    stranger = ObjectiveEpisode(
        replace(inputs, key=replace(inputs.key, split_id=7)), suite
    )
    with pytest.raises(ConfigError, match="only dev"):
        PracticeObjective([*cases, stranger], ratio=ratio, epsilon=suite.epsilon.value)
    with pytest.raises(TypeError):
        PracticeObjective(
            cases, ratio=ratio, epsilon=suite.epsilon.value, tune_access=object()
        )


def test_the_objective_refuses_a_score_that_bypasses_the_budget(practice):
    with pytest.raises(ConfigError, match="through the budget object"):
        practice(PRACTICE_BOUNDS.lower)
    assert practice.log == []


def test_the_package_reaches_the_core_only_through_its_public_practice_path():
    core, modules, used, split_words = {}, set(), set(), set()
    for file in PACKAGE.rglob("*.py"):
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                modules.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported = {alias.name for alias in node.names}
                used.update(imported)
                if not node.level:
                    modules.add(node.module)
                    if node.module.split(".")[0] == "fusionmind":
                        core.setdefault(node.module, set()).update(imported)
            elif isinstance(node, ast.Name):
                used.add(node.id)
            elif isinstance(node, ast.Attribute):
                used.add(node.attr)
            elif isinstance(node, ast.keyword):
                used.add(node.arg)
            elif isinstance(node, ast.Call) and getattr(node.func, "attr", None) in (
                "keys",
                "split_id",
            ):
                split_words.update(
                    arg.value for arg in node.args if isinstance(arg, ast.Constant)
                )
    assert core == {
        "fusionmind.parameters": {"ConfigError", "nonnegative_int"},
        "fusionmind.scenarios.base": {"sample_episode"},
        "fusionmind.scenarios.suite": {"identifier", "load_suite"},
        "fusionmind.stats": {"bound"},
        "fusionmind.tuning.common": {
            "CandidateBudget",
            "CandidateResult",
            "EpisodeRunner",
            "GainBounds",
            "Gains",
            "Objective",
            "ObjectiveEpisode",
            "PIDObjective",
            "TuningResult",
        },
    }
    assert split_words == {"dev"}
    assert used.isdisjoint(
        {
            "_sample_episode",
            "_build_inputs",
            "Streams",
            "TUNE_SPLIT_ID",
            "TEST_SPLIT_ID",
            "TuneAccess",
            "TestAccess",
            "tune_access",
            "test_access",
            "test_split_id",
            "require_tune_access",
            "require_test_sample",
            "authorize",
        }
    )
    roots = {module.split(".")[0] for module in modules}
    assert roots - sys.stdlib_module_names == {
        "fusionmind",
        "fusionmind_openbench",
        "numpy",
    }


# Runner


def test_every_tuner_gets_the_same_inputs_bounds_budget_seed_and_objective(
    monkeypatch,
):
    received, episodes = [], []
    actual = common.run_episode

    def recording(inputs, controller, *, dt):
        episodes.append(inputs)
        return actual(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", recording)
    registry = registry_of("zeta", "alpha", received=received)
    report = run_bench(["zeta", "alpha"], budget=3, seed=9, registry=registry)

    assert [entry[0] for entry in received] == ["zeta", "alpha"]
    (_, objective, bounds, budget, seed), second = received
    assert second[1] is objective and second[2] is bounds
    assert second[3:] == (budget, seed) == (3, 9)
    assert isinstance(objective, PracticeObjective) and bounds is PRACTICE_BOUNDS
    assert [inputs.sha256 for inputs in episodes] == list(report.input_hashes) * 3 * 2
    assert len({id(inputs) for inputs in episodes}) == len(report.input_hashes) == 8
    # One method under two names with one seed: the same candidates and scores.
    first, other = report.results
    assert [(r.gains, r.result) for r in first.candidates] == [
        (r.gains, r.result) for r in other.candidates
    ]


def test_every_report_form_starts_with_the_label_and_keeps_the_given_order(tmp_path):
    report = run_bench(
        ["zeta", "alpha"], budget=4, seed=2, registry=registry_of("alpha", "zeta")
    )
    text, table, document = report.to_text(), report.to_csv(), report.to_json()
    assert str(report) == text
    assert text.startswith(LABEL + "\n") and table.startswith(LABEL + "\n")
    assert document.startswith('{\n  "label": "' + LABEL + '",\n')
    data = json.loads(document)
    assert next(iter(data)) == "label" and data["label"] == LABEL
    rows = list(csv.DictReader(table.splitlines()[1:]))
    assert [line.split()[0] for line in text.splitlines()[-2:]] == ["zeta", "alpha"]
    assert [row["tuner"] for row in rows] == ["zeta", "alpha"]
    assert [row["tuner"] for row in data["tuners"]] == ["zeta", "alpha"]
    assert all(row["label"] == LABEL for row in rows)

    marking = "tuning diagnostics on practice cases"
    assert marking in text.lower() and data["kind"] == marking
    assert all(row["kind"] == marking for row in (*rows, *data["tuners"]))
    assert data["seed"] == 2 and data["budget_candidates"] == 4
    assert data["practice_cases"] == len(data["episode_inputs_sha256"]) == 8
    assert data["bounds"]["upper"] == {"Kp": 0.75, "Ki": 0.25, "Kd": 0.5}
    for result, row, entry in zip(report.results, rows, data["tuners"], strict=True):
        chosen = result.selected
        assert in_bounds(chosen.gains)
        assert (entry["Kp"], entry["Ki"], entry["Kd"]) == astuple(chosen.gains)
        assert tuple(float(row[key]) for key in ("Kp", "Ki", "Kd")) == astuple(
            chosen.gains
        )
        assert entry["practice_score"] == float(row["practice_score"])
        assert entry["practice_score"] == chosen.result.score
        assert entry["budget_used"] == int(row["budget_used"]) == 4
        assert entry["episodes_used"] == int(row["episodes_used"]) == 32
        assert entry["failed_candidates"] == entry["failed_episodes"] == 0

    folder = report.write(tmp_path / "out")
    assert folder == (tmp_path / "out").resolve()
    written = [(folder / name).read_bytes().decode("utf-8") for name in runner.FILES]
    assert written == [text, table, document]
    assert sorted(path.name for path in folder.iterdir()) == sorted(runner.FILES)
    for form in written:
        assert not RANKING.search(form)
        assert not INTERNAL_CODES.search(form)


def test_failures_use_up_budget_and_show_in_every_form(monkeypatch):
    actual = common.run_episode

    def failing(inputs, controller, *, dt):
        if inputs.key.sample_index == 0 and controller.config.Kp >= 0.5:
            raise ArithmeticError("synthetic failure")
        return actual(inputs, controller, dt=dt)

    monkeypatch.setattr(common, "run_episode", failing)
    report = run_bench(["random_search"], budget=12, seed=3)
    [result], [row] = report.results, report.rows()
    failed = [record for record in result.candidates if record.gains.Kp >= 0.5]
    assert 0 < len(failed) < 12
    assert all(record.result.score == inf for record in failed)
    assert (row["budget_used"], row["episodes_used"]) == (12, 96)
    assert row["failed_candidates"] == len(failed)
    assert row["failed_episodes"] == 2 * len(failed)
    assert result.selected.gains.Kp < 0.5 and row["practice_score"] < inf

    monkeypatch.setattr(common, "run_episode", lambda *args, **kwargs: 1 / 0)
    report = run_bench(["random_search"], budget=3, seed=3)
    [row] = report.rows()
    assert (row["failed_candidates"], row["failed_episodes"]) == (3, 24)
    assert row["practice_score"] == "+inf"
    assert report.to_text().rstrip().endswith("+inf")
    assert ",+inf," in report.to_csv()
    assert '"practice_score": "+inf"' in report.to_json()


class ScoresOutsideTheBudget(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        objective(bounds.lower, runner=common.run_episode)
        return super().tune(objective, bounds, budget_candidates, seed)


class CallsTheObjectiveDirectly(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        objective(bounds.lower)
        return super().tune(objective, bounds, budget_candidates, seed)


class LeavesTheBounds(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        budget = CandidateBudget(self.name, objective, budget_candidates)
        for _ in range(budget_candidates):
            outside = nextafter(bounds.upper.Kd, inf)
            budget.evaluate(Gains(bounds.upper.Kp, bounds.upper.Ki, outside))
        return budget.finish()


class ForgesAScore(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        result = super().tune(objective, bounds, budget_candidates, seed)
        forged = replace(
            result.candidates[0], result=CandidateResult(0.0, objective.episode_count)
        )
        return TuningResult(self.name, (forged, *result.candidates[1:]), forged)


class SelectsByItsOwnRule(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        result = super().tune(objective, bounds, budget_candidates, seed)
        other = max(result.candidates, key=lambda record: record.rank)
        return replace(result, selected=other)


class ReportsUnderAnotherName(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        budget = CandidateBudget("someone_else", objective, budget_candidates)
        for _ in range(budget_candidates):
            budget.evaluate(bounds.lower)
        return budget.finish()


class ReturnsSomethingElse(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        super().tune(objective, bounds, budget_candidates, seed)
        return {"Kp": 0.5}


class StopsEarly(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        budget = CandidateBudget(self.name, objective, budget_candidates)
        budget.evaluate(bounds.lower)
        return budget.finish()


class UsesPythonGlobalRandomState(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        random.random()
        return super().tune(objective, bounds, budget_candidates, seed)


class UsesNumpyGlobalRandomState(RandomSearch):
    def tune(self, objective, bounds, budget_candidates, seed):
        np.random.random()
        return super().tune(objective, bounds, budget_candidates, seed)


@pytest.mark.parametrize(
    ("breaker", "complaint"),
    [
        (ScoresOutsideTheBudget, "through the budget object, exactly 4 times"),
        (CallsTheObjectiveDirectly, "through the budget object"),
        (LeavesTheBounds, "outside the bounds"),
        (ForgesAScore, "through the budget object, exactly 4 times"),
        (SelectsByItsOwnRule, "selection must come from the budget object"),
        (ReportsUnderAnotherName, "under the tuner's own name"),
        (ReturnsSomethingElse, "must return the budget object's result"),
        (StopsEarly, "not fully used"),
        (UsesPythonGlobalRandomState, "global random state"),
        (UsesNumpyGlobalRandomState, "global random state"),
    ],
)
def test_a_tuner_that_breaks_a_bench_rule_stops_the_run(
    breaker, complaint, global_random_state
):
    class Breaker(breaker):
        name = "rule_breaker"

    registry = Registry()
    registry.register(Breaker)
    with pytest.raises(ConfigError, match=complaint):
        run_bench(["rule_breaker"], budget=4, seed=1, registry=registry)


@pytest.mark.parametrize(
    ("names", "budget", "seed"),
    [
        ([], 4, 1),
        (["random_search", "random_search"], 4, 1),
        (["random_search", "nobody"], 4, 1),
        (["random_search"], 0, 1),
        (["random_search"], -3, 1),
        (["random_search"], 4.0, 1),
        (["random_search"], True, 1),
        (["random_search"], 4, None),
        (["random_search"], 4, -1),
        (["random_search"], 4, 1.5),
        (["random_search"], 4, True),
    ],
)
def test_a_run_refuses_an_invalid_request_before_any_episode(
    monkeypatch, names, budget, seed
):
    def forbidden(*args, **kwargs):
        pytest.fail("an invalid request reached the simulator")

    monkeypatch.setattr(common, "run_episode", forbidden)
    with pytest.raises(ConfigError):
        run_bench(names, budget=budget, seed=seed)


def test_a_single_name_is_one_tuner_and_bounds_must_be_the_core_type():
    [row] = run_bench("random_search", budget=2, seed=1).rows()
    assert row["tuner"] == "random_search" and row["budget_used"] == 2
    with pytest.raises(ConfigError, match="GainBounds"):
        run_bench(["random_search"], budget=2, seed=1, bounds=((0.2, 0, 0), (1, 1, 1)))


# Output places


def test_default_output_is_a_new_folder_under_the_system_temp_directory(
    report, tmp_path, monkeypatch
):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    one, two = report.write(), report.write()
    assert one != two and one.parent == two.parent == tmp_path.resolve()
    assert one.name.startswith("fusionmind-openbench-")
    assert sorted(path.name for path in one.iterdir()) == sorted(runner.FILES)


def test_writing_inside_a_repository_is_refused(report, marked_repository):
    for place in ("results", "results/run", "kept/results/run", "nested/Results/run"):
        with pytest.raises(ConfigError, match="results folder"):
            report.write(marked_repository / place)
    for place in (".", "out", "nested/out"):
        with pytest.raises(ConfigError, match="unless git ignores"):
            report.write(marked_repository / place)
    assert [path.name for path in marked_repository.iterdir()] == [".git"]


@pytest.mark.skipif(
    not (PROJECT / ".git").exists() or shutil.which("git") is None,
    reason="needs git and the git checkout of the project",
)
def test_inside_this_checkout_only_a_folder_that_git_ignores_is_accepted():
    # Read-only: the check creates nothing, and no folder is written here.
    runner.refuse_unsafe(PROJECT / "__pycache__" / "openbench-check")
    for place in (PROJECT, PROJECT / "openbench-out", PROJECT / "src" / "out"):
        with pytest.raises(ConfigError, match="unless git ignores"):
            runner.refuse_unsafe(place)
    for place in ("results", "results/openbench", "__pycache__/results/run"):
        with pytest.raises(ConfigError, match="results folder"):
            runner.refuse_unsafe(PROJECT / place)
    assert not (PROJECT / "openbench-out").exists()
    assert not (PROJECT / "__pycache__" / "openbench-check").exists()


# Command line


def test_command_line_lists_tuners_and_offers_no_way_to_name_another_split(capsys):
    assert command.main(["--list"]) == 0
    printed = capsys.readouterr().out
    assert printed.startswith(LABEL + "\n") and "\n  random_search\n" in printed
    assert set(command.build_parser()._option_string_actions) == {
        "-h",
        "--help",
        "--list",
        "--tuner",
        "--budget",
        "--seed",
        "--out",
        "--plugin",
    }


@pytest.mark.parametrize(
    ("arguments", "complaint"),
    [
        (["--tuner", "random_search", "--budget", "4"], "needs --tuner, --budget"),
        (["--budget", "4", "--seed", "1"], "needs --tuner, --budget"),
        (["--tuner", "nobody", "--budget", "4", "--seed", "1"], "unknown tuner"),
        (["--tuner", "random_search", "--budget", "0", "--seed", "1"], "positive"),
        (["--tuner", "random_search", "--budget", "4", "--seed", "-1"], "seed"),
        (["--plugin", "no-such-file.py", "--list"], "no-such-file.py"),
    ],
)
def test_command_line_refuses_an_incomplete_or_invalid_request(
    capsys, arguments, complaint
):
    with pytest.raises(SystemExit) as stop:
        command.main(arguments)
    assert stop.value.code == 2
    captured = capsys.readouterr()
    assert complaint in captured.err and "practice score" not in captured.out


def test_command_line_refuses_a_results_folder(capsys, marked_repository):
    target = marked_repository / "results" / "run"
    with pytest.raises(SystemExit) as stop:
        command.main(
            ["--tuner", "random_search", "--budget", "2", "--seed", "1"]
            + ["--out", str(target)]
        )
    assert stop.value.code == 2 and "results folder" in capsys.readouterr().err
    assert [path.name for path in marked_repository.iterdir()] == [".git"]


def test_command_line_runs_a_plugin_file_on_the_practice_cases(tmp_path):
    plugin = tmp_path / "my_tuner.py"
    plugin.write_text(PLUGIN_FILE, encoding="utf-8")
    out = tmp_path / "out"
    search_path = [str(PACKAGE.parent), os.environ.get("PYTHONPATH")]
    done = subprocess.run(
        [sys.executable, "-m", "fusionmind_openbench", "--plugin", str(plugin)]
        + ["--tuner", "random_search", "diagonal", "--budget", "6", "--seed", "1"]
        + ["--out", str(out)],
        capture_output=True,
        check=False,
        cwd=tmp_path,
        env={
            **os.environ,
            "PYTHONPATH": os.pathsep.join(filter(None, search_path)),
            "PYTHONDONTWRITEBYTECODE": "1",
        },
    )
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    printed = done.stdout.decode("utf-8").replace("\r\n", "\n")
    text = (out / "openbench-report.txt").read_text(encoding="utf-8")
    assert printed.startswith(LABEL + "\n") and printed.count(LABEL) == 1
    assert printed == text + f"Written to {out.resolve()}\n"
    assert not RANKING.search(printed)
    assert [line.split()[0] for line in text.splitlines()[-2:]] == [
        "random_search",
        "diagonal",
    ]
    data = json.loads((out / "openbench-diagnostics.json").read_text(encoding="utf-8"))
    assert data["label"] == LABEL
    assert [(row["tuner"], row["budget_used"]) for row in data["tuners"]] == [
        ("random_search", 6),
        ("diagonal", 6),
    ]
    table = (out / "openbench-diagnostics.csv").read_text(encoding="utf-8")
    assert table.startswith(LABEL + "\n")
    assert sorted(path.name for path in tmp_path.iterdir()) == ["my_tuner.py", "out"]


# Words


def test_readme_and_sources_keep_the_wording_rules():
    readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
    assert f"`{LABEL}`" in readme.splitlines()[2]
    assert "must never be presented as a result of the project" in readme
    assert "fusionmind_exploratory" in readme
    assert not INTERNAL_CODES.search(readme)
    for file in (PACKAGE / "README.md", *sorted(PACKAGE.rglob("*.py"))):
        found = WORDING.search(file.read_text(encoding="utf-8"))
        assert not found, f"{file.name}: {found[0]!r}"
