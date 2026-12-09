"""The slot for the result of the final comparison.

A visitor (the jury view) never has a result screen, a key for one or a
sentence that compares the two searches, with or without a verified run. The
developer view has the screen: with one verified run in place it shows the
primary comparison only, tracking error only.

Every run here is made up in pytest's tmp folder with the field names of the
core (conftest.build_synthetic_test_run). No test reads results/<suite>/test.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from dashboard.backend import claims
from dashboard.backend import results as R
from dashboard.backend.results import Outcome
from dashboard.ui import page

from .conftest import OUTCOME_RUNS, build_synthetic_test_run, failing, shifted
from .test_app_smoke import (
    _app,
    _assert_plain,
    _frame,
    _read_by_a_visitor,
    _text,
    _visible,
)
from .test_jury_mode import CODES, RANKING

SENTENCES = (
    "Cross-entropy search gave lower tracking error than the equal-budget grid search.",
    "The equal-budget grid search gave lower tracking error than cross-entropy search.",
    "No practical difference in tracking error between the two searches.",
    "The test does not settle the question.",
)
SCOPE = "One final test, on unseen cases. Tracking error only."


# ---- the rule -----------------------------------------------------------------


def decide(n=100, low=-1.0, high=-0.6, c=0, b=0, j=0):
    return R.decide(n, low, high, c, b, j)[0]


def test_the_two_constants_of_the_rule():
    assert (R.MARGIN, R.FAILURE_CAP) == (0.5, 0.05)
    source = Path(R.__file__).read_text(encoding="utf-8")
    assert (
        "# from the team's rule proposal of 2 December 2026; "
        "check against the signed rules before the result is shown" in source
    )
    assert source.count("MARGIN = ") == source.count("FAILURE_CAP = ") == 1


def test_the_four_sentences_word_for_word():
    assert (
        claims.OUTCOME_CROSS_ENTROPY,
        claims.OUTCOME_GRID,
        claims.OUTCOME_NO_DIFFERENCE,
        claims.OUTCOME_UNCLEAR,
    ) == SENTENCES
    assert claims.RESULT_SCOPE == SCOPE


def test_rule_3_cross_entropy_lower():
    assert decide(low=-1.0, high=-0.6) is Outcome.CROSS_ENTROPY
    assert decide(low=-1.0, high=-0.6, c=2, b=2) is Outcome.CROSS_ENTROPY  # c <= b
    assert decide(low=-1.0, high=-0.6, c=1, b=3) is Outcome.CROSS_ENTROPY
    # the upper end must be below the margin, not on it
    assert decide(low=-1.0, high=-0.5) is not Outcome.CROSS_ENTROPY


def test_rule_4_grid_lower():
    assert decide(low=0.6, high=1.0) is Outcome.GRID
    assert decide(low=0.6, high=1.0, c=3, b=1) is Outcome.GRID  # b <= c
    assert decide(low=0.5, high=1.0) is not Outcome.GRID


def test_rule_5_no_practical_difference():
    assert decide(low=-0.4, high=0.4) is Outcome.NO_DIFFERENCE
    assert decide(low=0.0, high=0.0) is Outcome.NO_DIFFERENCE
    assert (
        decide(low=-0.5, high=0.4) is Outcome.UNCLEAR
    )  # an end on the margin is not inside it
    assert decide(low=-0.4, high=0.5) is Outcome.UNCLEAR


def test_rule_6_anything_else_is_unclear():
    outcome, why = R.decide(100, -1.0, 1.0, 0, 0, 0)
    assert outcome is Outcome.UNCLEAR
    assert (
        why
        == "The 95% interval of the difference lies partly inside ±0.5 and partly outside."
    )
    assert decide(low=-1.0, high=-0.2) is Outcome.UNCLEAR
    assert decide(low=0.2, high=1.0) is Outcome.UNCLEAR


def test_an_interval_on_one_side_does_not_win_against_the_failed_runs():
    """Rules 3 and 4 also need the failed runs not to point the other way."""
    outcome, why = R.decide(100, -1.0, -0.6, 3, 1, 0)  # cross-entropy failed more often
    assert outcome is Outcome.UNCLEAR
    assert (
        why == "The interval lies on one side, but the failed runs point the other way."
    )
    assert R.decide(100, 0.6, 1.0, 1, 3, 0)[0] is Outcome.UNCLEAR


def test_rule_1_the_failure_cap_comes_before_everything_else():
    # the cap is 5% of the cases: 5 of 100 is allowed, 6 is not
    assert decide(c=5) is Outcome.UNCLEAR  # c > b, rule 3 does not apply
    assert decide(c=2, b=3, j=2) is Outcome.CROSS_ENTROPY  # 4 and 5 of 100
    for counts, name in (
        ({"c": 6}, "Cross-entropy search failed in more than 5% of the cases."),
        ({"c": 3, "j": 3}, "Cross-entropy search failed in more than 5% of the cases."),
        ({"b": 6}, "The grid search failed in more than 5% of the cases."),
        ({"b": 2, "j": 4}, "The grid search failed in more than 5% of the cases."),
        (
            {"c": 1, "b": 1, "j": 5},
            "Both searches failed in more than 5% of the cases.",
        ),
        ({"j": 6}, "Both searches failed in more than 5% of the cases."),
    ):
        args = {"c": 0, "b": 0, "j": 0, **counts}
        outcome, why = R.decide(100, -1.0, -0.6, args["c"], args["b"], args["j"])
        assert (outcome, why) == (Outcome.UNCLEAR, name), counts
    # a clear interval does not rescue a search that failed too often
    assert R.decide(100, 0.6, 1.0, 0, 6, 0)[0] is Outcome.UNCLEAR
    assert R.decide(20, -0.1, 0.1, 2, 0, 0)[0] is Outcome.UNCLEAR  # 2 of 20 is 10%
    assert R.decide(20, -0.1, 0.1, 1, 1, 0)[0] is Outcome.NO_DIFFERENCE  # 1 of 20 is 5%


@pytest.mark.parametrize(
    ("low", "high"),
    [
        (None, -0.6),
        (-1.0, None),
        (None, None),
        ("-unbounded", -0.6),
        (-1.0, "+unbounded"),
        ("-unbounded", "+unbounded"),
        (float("-inf"), -0.6),
        (0.6, float("inf")),
        (float("nan"), 1.0),
        (True, 1.0),
    ],
)
def test_rule_2_a_missing_or_unbounded_end_is_unclear(low, high):
    outcome, why = R.decide(100, low, high, 0, 0, 0)
    assert outcome is Outcome.UNCLEAR
    assert why == "The 95% interval of the difference has no finite end."


# ---- reading the summary -----------------------------------------------------------


def summary(metric=None, **entry):
    """A summary with one primary comparison, written by hand with the core's field names."""
    iae = {
        "n": 40,
        "omitted_na": 0,
        "failures": {"left_only_failed": 0, "right_only_failed": 1, "both_failed": 0},
        "median_delta": -1.25,
        "ci95": [-1.9, -0.7],
        "both_ok_median_delta": -1.2,
        "both_ok_ci95": [-1.8, -0.7],
        "failure_list": [],
    }
    iae.update(metric or {})
    comp = {
        "block": "E-P",
        "variant": "0",
        "contrast": ["C", "B2"],
        "metrics": {"iae": iae},
    }
    comp.update(entry)
    return {"aggregates": [], "comparisons": [comp]}


def test_primary_reads_the_summarys_own_fields():
    p = R.primary(summary())
    assert (p.n, p.median_delta, p.low, p.high) == (40, -1.25, -1.9, -0.7)
    # left is cross-entropy search, right is the grid search
    assert (p.ce_only_failed, p.grid_only_failed, p.both_failed) == (0, 1, 0)
    assert p.omitted_na == 0
    assert (p.outcome, p.reason) == (Outcome.CROSS_ENTROPY, "")


def test_primary_takes_the_paired_numbers_not_the_both_ok_ones():
    p = R.primary(summary({"ci95": [-0.2, "+unbounded"], "both_ok_ci95": [-1.8, -0.7]}))
    assert (p.low, p.high) == (-0.2, "+unbounded")
    assert p.outcome is Outcome.UNCLEAR


@pytest.mark.parametrize(
    "other",
    [
        {"block": "E-R"},
        {"variant": "1"},
        {"variant": 0},
        {"contrast": ["B2", "C"]},
        {"contrast": ["C", "B1"]},
        {"metrics": {"overshoot": {}}},
    ],
)
def test_primary_is_none_for_any_other_comparison(other):
    assert R.primary(summary(**other)) is None


def test_primary_is_none_when_the_entry_is_missing_twice_or_damaged():
    assert R.primary(None) is None
    assert R.primary({}) is None
    assert R.primary({"comparisons": []}) is None
    twice = summary()
    twice["comparisons"] *= 2
    assert R.primary(twice) is None
    assert R.primary(summary({"n": "40"})) is None
    assert R.primary(summary({"failures": {"left_only_failed": 0}})) is None
    damaged = summary()
    del damaged["comparisons"][0]["metrics"]["iae"]["median_delta"]
    assert R.primary(damaged) is None


def test_missing_failed_and_not_applicable_are_three_different_things():
    from dashboard.views import results as screen

    # missing: the summary has no interval -> said so, and the outcome is unclear
    p = R.primary(summary({"ci95": None, "median_delta": None}))
    assert (p.low, p.high, p.median_delta) == (None, None, None)
    assert p.outcome is Outcome.UNCLEAR
    text = _visible(screen._result(p))
    assert "Median paired difference not available" in text
    assert "95% interval not available" in text and "to not available" not in text
    # failed: counted for each search, never dropped from the cases
    p = R.primary(
        summary(
            {
                "n": 40,
                "failures": {
                    "left_only_failed": 1,
                    "right_only_failed": 2,
                    "both_failed": 1,
                },
                "median_delta": "+inf",
                "ci95": [-0.3, "+unbounded"],
            }
        )
    )
    text = _visible(screen._result(p))
    assert "Failed runs 2 · 3" in text  # each search's own failures plus the shared one
    assert "both failed in the same case: 1" in text
    assert "−0.300 to unbounded" in text and "no finite value" in text
    assert "Cases 40" in text
    # not applicable: left out of the cases, and the screen says how many
    p = R.primary(summary({"n": 36, "omitted_na": 4}))
    text = _visible(screen._result(p))
    assert "Cases 36" in text
    assert "4 more left out, the score does not apply to them" in text
    assert "left out" not in _visible(screen._result(R.primary(summary())))


# ---- off ------------------------------------------------------------------------


def test_without_a_result_the_screen_is_not_on_offer():
    assert page.available() == ("overview", "break", "tamper")
    at = _app("results")
    assert not at.exception
    # the address of the result screen opens the Overview
    assert at.session_state["fm_screen"] == "overview"
    assert ">Overview</h1>" in _text(at)
    keys = [b.key for b in at.button]
    assert "nav-results" not in keys
    assert "Results" not in [b.label for b in at.button]
    assert "Final comparison not run" in _text(at)


@pytest.mark.parametrize("screen", page.available())
def test_without_a_result_nothing_compares_the_two_searches(screen):
    at = _app(screen)
    text = _read_by_a_visitor(at)
    for sentence in SENTENCES:
        assert sentence not in text
    assert SCOPE not in text
    assert not RANKING.search(text), RANKING.search(text).group(0)
    assert "data-evidence" not in _text(at) + _frame(at)
    for word in ("median", "95%", "interval", "lower tracking error"):
        assert word not in text.lower(), word


def test_a_verified_result_never_reaches_a_visitor(final_run):
    """Form 03 of the delivery review: no result screen in the jury view, verified run or not."""
    assert final_run(shifted(-2.0)).state is R.ResultsState.EVIDENCE
    at = _app("results")
    assert not at.exception
    # the address of the result screen opens the Overview, and there is no key for it
    assert at.session_state["fm_screen"] == "overview"
    assert [b.key for b in at.button if b.key.startswith("nav-")] == [
        "nav-overview",
        "nav-break",
        "nav-tamper",
    ]
    for screen in page.available():
        shown = _app(screen)
        text = _read_by_a_visitor(shown)
        for sentence in SENTENCES:
            assert sentence not in text
        assert SCOPE not in text and "Results screen" not in text
        # the result's own marker (Try to cheat shows its practice fingerprints with data-num)
        assert "data-evidence" not in _text(shown) + _frame(shown)
        assert claims.status_line() in text


def test_the_developer_view_keeps_the_result_screen(final_run, developer_view):
    assert final_run(shifted(-2.0)).state is R.ResultsState.EVIDENCE
    at = _app("overview")
    assert [b.key for b in at.button if b.key.startswith("nav-")] == [
        "nav-overview",
        "nav-break",
        "nav-results",
        "nav-tamper",
    ]
    assert "The result is on the Results screen." in _text(at)


# ---- on: one made-up final test for each outcome -----------------------------------------

EXPECTED = {
    "cross-entropy lower": (Outcome.CROSS_ENTROPY, SENTENCES[0], ""),
    "grid lower": (Outcome.GRID, SENTENCES[1], ""),
    "no practical difference": (Outcome.NO_DIFFERENCE, SENTENCES[2], ""),
    "unclear, interval across the margin": (
        Outcome.UNCLEAR,
        SENTENCES[3],
        "The 95% interval of the difference lies partly inside ±0.5 and partly outside.",
    ),
    "unclear, failed runs above the cap": (
        Outcome.UNCLEAR,
        SENTENCES[3],
        "Cross-entropy search failed in more than 5% of the cases.",
    ),
}


def _plain_number(value: float) -> str:
    return f"{value:+.3f}".replace("-", "−")


@pytest.mark.parametrize("name", list(OUTCOME_RUNS))
def test_result_screen_for_each_outcome(name, final_run, developer_view):
    outcome, sentence, reason = EXPECTED[name]
    view = final_run(OUTCOME_RUNS[name])
    assert view.state is R.ResultsState.EVIDENCE, view.message
    assert [c.status for c in view.checks] == ["pass"] * len(R.CHECK_NAMES)
    p = R.primary(view.summary)
    assert (p.outcome, p.reason) == (outcome, reason)

    at = _app("results")
    assert not at.exception
    assert at.session_state["fm_screen"] == "results"
    text = _visible(_text(at))
    # one of the four sentences, and only that one
    assert [s for s in SENTENCES if s in text] == [sentence]
    if reason:
        assert reason in text
    assert SCOPE in text
    # the numbers under it are the summary's own
    (comp,) = view.summary["comparisons"]
    m = comp["metrics"]["iae"]
    assert comp["block"] == "E-P" and comp["contrast"] == ["C", "B2"]
    assert f"Median paired difference {_plain_number(m['median_delta'])}" in text
    low, high = m["ci95"]
    assert f"95% interval {_plain_number(low)} to {_plain_number(high)}" in text
    assert f"Cases {m['n']}" in text
    f = m["failures"]
    assert (
        f"Failed runs {f['left_only_failed'] + f['both_failed']} · {f['right_only_failed'] + f['both_failed']}"
        in text
    )
    assert "File checks passed: 8 of 8" in text
    # the screen shows the paired comparison only: no table of each search's own score
    markup = _text(at)
    assert "<table" not in markup and "medians" not in markup
    assert "worst" not in text.lower()
    everything = _read_by_a_visitor(at)
    assert not CODES.search(everything), CODES.search(everything).group(0)
    _assert_plain(everything)


def test_the_made_up_runs_cover_all_four_outcomes(tmp_path):
    seen = set()
    for n, craft in enumerate(OUTCOME_RUNS.values()):
        results = build_synthetic_test_run(tmp_path / str(n), craft)
        view = R.load_results(results, repo_root=tmp_path, allow_outside=True)
        seen.add(R.primary(view.summary).outcome)
    assert seen == set(Outcome)


def test_only_the_tracking_error_is_shown(final_run, developer_view):
    """The summary holds other metrics; the screen shows none of them."""
    view = final_run(shifted(-2.0))
    metrics = view.summary["comparisons"][0]["metrics"]
    assert {"overshoot", "settling_time", "control_tv"} <= set(metrics)
    text = _visible(_text(_app("results"))).lower()
    assert "tracking error only" in text
    for word in ("overshoot", "swing", "settl", "power", "effort"):
        assert word not in text.replace("does not settle the question", ""), word


# ---- a record that fails verification ---------------------------------------------------


def _tampered(tmp_path, monkeypatch) -> R.ResultsView:
    results = build_synthetic_test_run(tmp_path, shifted(-2.0))
    saved = next((results / "tier1-v1" / "test").glob("*/episodes.csv"))
    before = saved.read_bytes()
    saved.write_bytes(before.replace(b"11.55", b"11.45", 1))
    assert saved.read_bytes() != before
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)
    view = R.load_results(results, repo_root=tmp_path, allow_outside=True)
    monkeypatch.setattr(R, "load_results", lambda *args, **kwargs: view)
    return view


def test_a_record_that_fails_verification_shows_nothing(tmp_path, monkeypatch):
    view = _tampered(tmp_path, monkeypatch)
    assert view.state is R.ResultsState.INVALID
    assert view.message == "payload hash mismatch: episodes.csv"
    assert view.summary is None and view.rows == ()
    at = _app("results")
    assert not at.exception
    # no result screen, no key for it, no sentence, no number
    assert at.session_state["fm_screen"] == "overview"
    assert "nav-results" not in [b.key for b in at.button]
    text = _visible(_text(at))
    for sentence in SENTENCES:
        assert sentence not in text
    assert "data-num" not in _text(at)
    # and the Overview does not say "not run": a record exists and was rejected
    assert "Final comparison: the saved record failed a file check" in text
    assert "Final comparison not run" not in text
    assert "Nothing from that record is shown." in text
    assert claims.status_line() in text


def test_the_developer_view_says_which_check_failed(
    tmp_path, monkeypatch, developer_view
):
    _tampered(tmp_path, monkeypatch)
    at = _app("results")
    text = _visible(_text(at))
    assert at.session_state["fm_screen"] == "results"
    assert "The recorded attempt did not pass the checks." in text
    assert (
        "The fingerprint of episodes.csv does not match the one recorded with the run."
        in text
    )
    assert "File checks passed: 6 of 8" in text
    assert "data-num" not in _text(at)


def test_a_sound_record_without_the_primary_comparison_is_not_a_result(
    tmp_path, monkeypatch
):
    """Every file check passes, but the summary compares something else: no result screen."""
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)

    def other_contrast(rows):
        for row in rows:
            row["variant"] = "1"

    results = build_synthetic_test_run(tmp_path, other_contrast)
    view = R.load_results(results, repo_root=tmp_path, allow_outside=True)
    assert [c.status for c in view.checks] == ["pass"] * len(R.CHECK_NAMES)
    assert (view.state, view.message) == (R.ResultsState.INVALID, R.NO_PRIMARY)
    assert view.summary is None
    monkeypatch.setattr(R, "load_results", lambda *args, **kwargs: view)
    at = _app("results")
    assert at.session_state["fm_screen"] == "overview"
    assert "nav-results" not in [b.key for b in at.button]


def test_two_final_test_runs_are_not_a_result(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)
    results = build_synthetic_test_run(tmp_path, shifted(-2.0))
    (results / "tier1-v1" / "test" / "a-second-run").mkdir()
    view = R.load_results(results, repo_root=tmp_path, allow_outside=True)
    assert view.state is R.ResultsState.INVALID
    assert claims.plain_reason(view.message).startswith("More than one")


# ---- the checks are done once per content ---------------------------------------------------


def test_the_checks_run_once_for_the_same_files_and_again_after_any_change(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)
    results = build_synthetic_test_run(tmp_path, failing("B2"))
    calls = []
    real = R._run_checks
    monkeypatch.setattr(R, "_run_checks", lambda run: calls.append(run) or real(run))
    R._checked.cache_clear()

    def load():
        return R.load_results(results, repo_root=tmp_path, allow_outside=True)

    assert load().state is R.ResultsState.EVIDENCE
    assert load().state is R.ResultsState.EVIDENCE
    assert len(calls) == 1  # the page reruns on every click; the checks do not
    run = calls[0]
    # one changed byte in any file the checks read, and they run again
    summary_file = run / "summary.json"
    saved = summary_file.read_bytes()
    summary_file.write_bytes(saved.replace(b'"n":8', b'"n":9', 1))
    assert summary_file.read_bytes() != saved
    assert load().state is R.ResultsState.INVALID
    assert len(calls) == 2
    summary_file.write_bytes(saved)
    journal = run.parent / R.JOURNAL
    lines = journal.read_text(encoding="utf-8").splitlines()
    journal.write_text(lines[0] + "\n", encoding="utf-8")  # the attempt never completed
    view = load()
    assert view.state is R.ResultsState.INVALID
    assert [c.status for c in view.checks][5] == "fail"
    assert json.loads(lines[1])["status"] == "completed"
    assert re.search(r"started/completed", view.message)
