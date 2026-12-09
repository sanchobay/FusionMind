"""The jury view: what a visitor is shown by default, and what stays out of it.

One switch decides (backend/mode.py). These tests pin the default, the words a
visitor must never read, the status line, the main line and the panel of
assumptions and claims, a bench that runs one controller, compares nothing and
shows no Mars example, and the result screen that a visitor never gets.
"""

from __future__ import annotations

import json
import re

import pytest

from dashboard.backend import bench, claims, mode
from dashboard.backend import results as R
from dashboard.ui import page, theme

from .test_app_smoke import ADVANCED, NOT_TEXT, _app, _frame, _text, _visible, _widgets

OFFERED = page.available()

# Project codes a visitor has no use for (the test rules, the gates, the
# milestones, the controllers' and the blocks' short names). Case matters:
# "c" in a fingerprint or "b2" in a file's hash is not a code.
CODES = re.compile(
    r"\b(G[0-4](?:b|-[IE])?|M[1-7]|C-\d\d|TRD|ADR|U-\d\d|tier1-v1|Tier 1|B[12]|C|C_nom|E-P|"
    r"legacy_ffp|pid_fixed|CEM|FFP|PID)\b"
)
# Words that belong to the registered title and subtitle and to nothing else.
TITLE_ONLY = re.compile(r"\b(AI|intelligent\w*|optimi[sz]\w*)\b", re.IGNORECASE)
# Banned as a claim; no sentence on the screens needs it in any other sense either.
NOVELTY = re.compile(r"\b(first|breakthrough|novel|state of the art)\b", re.IGNORECASE)
# A sentence that ranks two controllers or two searches.
RANKING = re.compile(
    r"did better|better than|worse than|as large as|as far as|sooner|outperform\w*|"
    r"\bbeats?\b|\bwins?\b|\bwinner",
    re.IGNORECASE,
)


def _everything(at) -> str:
    """Every word of the screen, the bench's "advanced" disclosure included."""
    return _visible(_text(at) + _frame(at)) + " " + _widgets(at)


def _payload(doc: str) -> dict:
    (data,) = re.findall(
        r'<script type="application/json" id="fm-data">(.*?)</script>', doc, re.DOTALL
    )
    return json.loads(data.replace("<\\/", "</"))


# ---- the switch ----------------------------------------------------------------


def test_the_default_is_the_jury_view(monkeypatch):
    monkeypatch.delenv(mode.ENV, raising=False)
    assert mode.jury() is True
    assert page.available() == ("overview", "break", "tamper")
    assert bench.payload()["solo"] is True


@pytest.mark.parametrize("value", ["", "jury", "1", "true", "dev", "developer mode"])
def test_only_the_exact_word_opens_the_developer_view(monkeypatch, value):
    monkeypatch.setenv(mode.ENV, value)
    assert mode.jury() is True


@pytest.mark.parametrize("value", ["developer", "Developer", " developer "])
def test_the_developer_view_is_asked_for_by_name(monkeypatch, value):
    monkeypatch.setenv(mode.ENV, value)
    assert mode.jury() is False
    assert page.available() == page.SLUGS
    assert bench.payload()["solo"] is False


def test_a_fresh_app_is_in_the_jury_view():
    at = _app("overview")
    assert not at.exception
    assert [b.key for b in at.button if b.key.startswith("nav-")] == [
        "nav-overview",
        "nav-break",
        "nav-tamper",
    ]


# ---- words -----------------------------------------------------------------------


@pytest.mark.parametrize("screen", OFFERED)
def test_no_banned_word_reaches_a_visitor(screen):
    text = _everything(_app(screen))
    low = text.lower()
    for phrase in claims.FORBIDDEN_PHRASES:
        assert phrase not in low, phrase
    for word in claims.FORBIDDEN_WORDS:
        assert not re.search(rf"\b{re.escape(word)}\b", low), word
    assert "thrust" not in low  # not even inside another word
    assert not re.search(r"\bmock\b", low)
    assert "pending sanzhar" not in low and "wording pending" not in low
    assert "finals deliverable" not in low
    assert not NOVELTY.search(text), NOVELTY.search(text).group(0)


@pytest.mark.parametrize("screen", OFFERED)
def test_nothing_is_replayed_or_won_and_the_team_is_not_two(screen):
    """Delivery review (form 03): no "replay", no "winner"; the team is three people."""
    low = _everything(_app(screen)).lower()
    for word in ("replay", "winner", "teammates", "two of us"):
        assert word not in low, word


def test_the_bench_script_never_writes_replay():
    """The key under the display says "play again" (or "play" with reduced motion)."""
    for name in ("bench.html", "bench.js", "sim.js"):
        assert "replay" not in theme.asset(name).lower(), name
    assert 'reduced.matches ? "play" : "play again"' in theme.asset("bench.js")


@pytest.mark.parametrize("screen", page.SLUGS)
def test_no_banned_word_in_the_developer_view_either(screen, developer_view):
    low = _everything(_app(screen)).lower()
    for phrase in claims.FORBIDDEN_PHRASES:
        assert phrase not in low, phrase
    for word in claims.FORBIDDEN_WORDS:
        assert not re.search(rf"\b{re.escape(word)}\b", low), word
    assert "thrust" not in low and not re.search(r"\bmock\b", low)
    assert "pending sanzhar" not in low and "finals deliverable" not in low


@pytest.mark.parametrize("screen", OFFERED)
def test_no_project_code_reaches_a_visitor(screen):
    """The gates, the milestones and the short names of controllers and blocks stay in the code."""
    at = _app(screen)
    # the "advanced" disclosure names the three settings by their usual letters; nothing else may
    text = _visible(_text(at) + ADVANCED.sub(" ", _frame(at))) + " " + _widgets(at)
    assert not CODES.search(text), CODES.search(text).group(0)
    rest = text.replace(claims.TITLE, " ").replace(claims.SUBTITLE, " ")
    assert not TITLE_ONLY.search(rest), TITLE_ONLY.search(rest).group(0)


def test_the_words_on_file_carry_no_marker_of_unfinished_wording():
    """The source of every screen: no MOCK tag and no note that wording is pending."""
    for name in ("bench.html", "bench.js", "sim.js", "kit.css", "screens.css"):
        text = theme.asset(name)
        assert "MOCK" not in text and "mock-tag" not in text, name
        assert "pending Sanzhar" not in text, name
    assert not hasattr(claims, "MOCK_TAG")


# ---- the status line ----------------------------------------------------------------


def test_status_line_word_for_word():
    assert claims.status_line() == (
        "Research prototype · no fusion or plasma simulation · "
        "controller tuners implemented · experiments pending"
    )
    assert claims.status_line(evaluated=True) == (
        "Research prototype · no fusion or plasma simulation · "
        "controller tuners implemented and evaluated on unseen cases"
    )


@pytest.mark.parametrize("screen", OFFERED)
def test_status_line_while_no_final_result_exists(screen):
    at = _app(screen)
    text = _visible(_text(at))
    assert claims.status_line() in text
    assert "evaluated" not in text
    assert "Tier 1" not in text and "deliverable" not in text


@pytest.mark.parametrize("screen", OFFERED)
def test_a_visitor_reads_experiments_pending_even_with_a_verified_final_result(
    screen, final_run
):
    """Form 03: the jury view keeps "experiments pending" visible and shows no result."""
    assert final_run().state is R.ResultsState.EVIDENCE
    at = _app(screen)
    assert not at.exception
    text = _visible(_text(at))
    assert claims.status_line() in text
    assert "evaluated" not in text
    if screen == "break":
        assert "Experiments pending." in _visible(_frame(at))


@pytest.mark.parametrize("screen", page.SLUGS)
def test_developer_status_line_with_a_verified_final_result(
    screen, final_run, developer_view
):
    assert final_run().state is R.ResultsState.EVIDENCE
    at = _app(screen)
    assert not at.exception
    everything = _everything(at)
    assert claims.status_line(evaluated=True) in everything
    # nothing on any screen of the developer view still says that the experiments are pending
    assert "pending" not in everything.lower()


def test_status_line_stays_pending_when_the_saved_record_fails_a_check(
    evidence_results, tmp_path, monkeypatch
):
    saved = next((evidence_results / "tier1-v1" / "test").glob("*/episodes.csv"))
    saved.write_bytes(saved.read_bytes().replace(b"11.55", b"11.45", 1))
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)
    broken = R.load_results(evidence_results, repo_root=tmp_path, allow_outside=True)
    assert broken.state is R.ResultsState.INVALID
    monkeypatch.setattr(R, "load_results", lambda *args, **kwargs: broken)
    text = _visible(_text(_app("overview")))
    assert claims.status_line() in text and "evaluated" not in text


# ---- the progress rows ----------------------------------------------------------------


def test_overview_rows_say_where_the_study_stands():
    text = _text(_app("overview"))
    rows = re.findall(r"<li class=\"[^\"]*\">.*?</li>", text, re.DOTALL)
    assert [_visible(row).strip() for row in rows] == [
        "Test bench built",
        "Rules written, not signed",
        "Final comparison not run",
    ]
    # lamp by lamp: on, half, off (a full disc, a half disc, a ring)
    assert ["M8 1.5a6.5" in row for row in rows] == [False, True, False]
    assert [row.count("<circle") for row in rows] == [2, 1, 1]
    # nobody is said to have signed or accepted anything
    low = _visible(text).lower()
    for word in ("accepted", "approved", "signed off", "agreed"):
        assert word not in low, word
    assert "not signed" in low


def test_overview_row_with_a_verified_final_result(final_run):
    """A record exists, so "not run" would be untrue; the jury view has no screen to show its result on."""
    final_run()
    text = _visible(_text(_app("overview")))
    assert "Final comparison run, once, on unseen cases" in text
    assert "Final comparison not run" not in text
    assert "Its result is not shown in this view." in text
    assert "Results screen" not in text
    assert claims.status_line() in text


def test_developer_overview_points_to_the_result_screen(final_run, developer_view):
    final_run()
    text = _visible(_text(_app("overview")))
    assert "Final comparison run, once, on unseen cases" in text
    assert "The result is on the Results screen." in text
    assert claims.status_line(evaluated=True) in text


# ---- the main line and the panel of assumptions and claims ------------------------------


def test_the_overview_opens_with_the_main_line_word_for_word():
    assert claims.MAIN_LINE == (
        "A fair, checkable way to compare two methods of tuning a controller, "
        "shown on a one-equation model."
    )
    at = _app("overview")
    looking = re.findall(r'<p class="looking">.*?</p>', _text(at), re.DOTALL)
    assert len(looking) == 1
    assert _visible(looking[0]).strip() == f"{claims.LOOKING} {claims.MAIN_LINE}"
    # on the same screen as the registered title, its subtitle and the status line
    text = _visible(_text(at))
    for line in (claims.TITLE, claims.SUBTITLE, claims.status_line()):
        assert line in text


def test_the_overview_says_what_is_assumed_and_claimed():
    """Form 03: the assumptions, what is claimed and what is not, the one-computer
    limit of the exact repeats and the procedural limit of the safeguards."""
    markup = _text(_app("overview"))
    (panel,) = re.findall(r'<aside class="limits".*?</aside>', markup, re.DOTALL)
    text = _visible(panel)
    assert claims.LIMITS_TITLE in text
    for lead, said in claims.LIMITS:
        assert f"{lead} {said}" in text
    low = text.lower()
    for words in (
        "one dimensionless quantity",
        "no plasma, reactor or engine",
        "not claimed: which tuning method leaves less error",
        "one computer only",
        "anyone with the files",
    ):
        assert words in low, words
    # plain text: no number, no code, no outcome
    assert not re.search(r"\d", text)
    assert not CODES.search(text), CODES.search(text).group(0)
    assert not RANKING.search(text), RANKING.search(text).group(0)


# ---- the bench: one controller, no comparison -------------------------------------------


def test_bench_offers_two_controllers_and_holds_no_other():
    doc = _frame(_app("break"))
    data = _payload(doc)
    assert data["solo"] is True
    assert [c["label"] for c in data["controllers"]] == [
        "Legacy controller (unchanged)",
        "Your own settings",
    ]
    assert [c["id"] for c in data["controllers"]] == ["legacy", "you"]
    # the two search-tuned controllers are not in the frame at all: no label, no settings, no run
    raw = json.dumps(data)
    for word in ("grid", "cem", "Grid search", "Cross-entropy", "classic"):
        assert word not in raw, word
    for case in data["reference"]:
        assert set(case["runs"]) == {"legacy", "you"}
        assert "verdicts" not in case
        assert set(case["stories"]) == {"legacy", "you"}
    # one picker
    assert len(re.findall(r"<select\b", doc)) == 1


def test_bench_prints_no_comparison():
    doc = _frame(_app("break"))
    markup = NOT_TEXT.sub(" ", doc)
    # no table of scores, no second channel, no bars that rank two controllers
    assert "<table" not in markup
    assert "data-waste" not in markup and "data-fly" not in markup
    assert 'data-name="b"' not in markup and 'data-ctrl="b"' not in markup
    text = _visible(doc)
    assert not RANKING.search(text), RANKING.search(text).group(0)
    assert "lower is better" not in text.lower()
    # every sentence the bench can print about a reference run is about one controller
    for case in _payload(doc)["reference"]:
        for said in case["stories"].values():
            assert not RANKING.search(said), said
            assert not re.search(r"\b[AB]\b", said), said


def test_bench_sentence_is_computed_from_the_run():
    """What happened in that run, from the core's own numbers of that run."""
    data = bench.payload(solo=True)
    seen = set()
    for case in data["reference"]:
        for cid, said in case["stories"].items():
            run = case["runs"][cid]
            assert said == bench.story_for(run, case["pushed"])
            assert said.endswith(".") and "!" not in said
            if case["pushed"]:
                assert said.startswith("Before the disturbance, ")
            if run["settled"]:
                steps = run["settle"]
                assert f"took {steps} step" in said
                seen.add("settled")
            elif not run["failure"]:
                assert "did not settle on" in said
                seen.add("not settled")
    assert seen == {
        "settled",
        "not settled",
    }  # both kinds of run are among the references


def test_the_mars_example_is_kept_out_of_the_jury_view():
    """Form 03: in the jury view the only picture is the generic feedback loop; the bench shows its scope and gauge."""
    doc = _frame(_app("break"))
    markup = NOT_TEXT.sub(" ", doc)
    for part in ('data-pane="mission"', "data-mission", "data-view", "m-row"):
        assert part not in markup, part
    low = _visible(markup).lower()
    for word in ("mars", "mission", "orbit", "craft", "plume", "planned arc"):
        assert word not in low, word
    assert claims.MISSION_CAPTION not in doc
    # one display: the scope and the gauge, with its caption
    assert markup.count('class="pane"') == 1 and 'data-pane="gauge"' in markup
    assert claims.HONEST_CAPTION in markup


def test_developer_mars_example_keeps_its_caption(developer_view):
    doc = NOT_TEXT.sub(" ", _frame(_app("break")))
    start = doc.index('data-pane="mission"')
    pane = doc[start : doc.index("data-verdict", start)]
    # the caption is plain text of the pane itself: shown whenever the example is shown
    assert claims.MISSION_CAPTION in pane
    assert (
        claims.MISSION_CAPTION
        == "Illustrative example. The mission is not simulated; only the controller's response is real."
    )
    assert "<details" not in pane and "sr-only" not in pane


def test_bench_labels_practice_data_and_the_sliders():
    doc = NOT_TEXT.sub(" ", _frame(_app("break")))
    display = doc[doc.index('class="lcd"') : doc.index('class="controls"')]
    assert display.count(claims.PRACTICE_TAG) == 1
    bank = doc[doc.index('class="bank"') : doc.index('class="runkey"')]
    assert bank.count(claims.WHATIF_TAG) == 1
    # the science owner's wording sheet of 8 December 2026 says "dev" as "development practice run"
    assert (
        claims.PRACTICE_TAG == "development practice run · illustrative · not evidence"
    )
    assert claims.WHATIF_TAG == "what-if · illustrative · not evidence"


def test_the_two_views_of_the_bench_do_not_leak_into_each_other():
    solo, pair = theme.bench_markup(True), theme.bench_markup(False)
    for markup in (solo, pair):
        assert "<!--" not in markup
        assert markup.count("<div") == markup.count("</div>")
        assert len(re.findall(r"<p[ >]", markup)) == markup.count("</p>")
    assert "<table" in pair and "<table" not in solo
    assert pair.count("<select") == 2 and solo.count("<select") == 1
    # the Mars example and the keys that switch to it are the developer's only
    assert "data-mission" in pair and "data-mission" not in solo
    assert "data-view" in pair and "data-view" not in solo
