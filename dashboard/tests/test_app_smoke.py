"""The real app: every screen renders, the keys work, the wording holds."""

from __future__ import annotations

import html
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.backend import claims
from dashboard.backend import results as R
from dashboard.ui.page import LABELS, SLUGS

APP = str(Path(__file__).resolve().parents[1] / "app.py")

# Study jargon a visitor must not have to read (round 4 brief, sections 2 and 6).
JARGON = re.compile(
    r"\b(IAE|ITAE|saturat\w*|in-sample|dev|splits?|manifest\w*|payload|setpoint|settling)\b",
    re.IGNORECASE,
)
GAINS = re.compile(r"\bK[pid]\b")  # allowed inside the "advanced" disclosure only
OVERSHOOT_EXPLAINED = "overshoot: how far it swings past the target"
NOT_TEXT = re.compile(r"<(script|style)\b.*?</\1>", re.DOTALL)
ADVANCED = re.compile(r'<details class="adv".*?</details>', re.DOTALL)
SPOKEN = re.compile(r'(?:aria-label|title|alt|placeholder)="([^"]*)"')


def _app(screen: str, theme: str = "light", **params: str) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    at.query_params["screen"] = screen
    at.query_params["theme"] = theme
    for key, value in params.items():
        at.query_params[key] = value
    return at.run()


def _text(at: AppTest) -> str:
    return "\n".join(m.value for m in at.markdown)


def _frame(at: AppTest) -> str:
    frames = at.get("iframe")
    return frames[0].proto.srcdoc if frames else ""


def _visible(markup: str) -> str:
    """What a visitor reads or hears: text nodes plus spoken labels, no code."""
    body = NOT_TEXT.sub(" ", markup)
    words = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(" ".join([words, *SPOKEN.findall(body)])))


def _read_by_a_visitor(at: AppTest) -> str:
    """Everything on the screen, the "advanced" disclosure of the bench left out."""
    keys = " ".join(b.label for b in at.button)
    return _visible(_text(at) + ADVANCED.sub(" ", _frame(at))) + " " + keys


def _assert_plain(text: str) -> None:
    assert not JARGON.search(text), JARGON.search(text).group(0)
    assert not GAINS.search(text), GAINS.search(text).group(0)
    # the registered status line (R-07) is the one place that says "held-out"
    assert "held-out" not in text.replace(
        claims.STATUS[claims.STATUS_PENDING_INDEX], ""
    )
    assert text.lower().count("overshoot") == text.count(OVERSHOOT_EXPLAINED)
    assert "!" not in text


@pytest.mark.parametrize("screen", SLUGS)
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_screen_renders_with_nameplate(screen, theme):
    at = _app(screen, theme)
    assert not at.exception, at.exception
    text = _text(at)
    # registered title, subtitle and status line always appear together (R-07)
    assert claims.TITLE in text and claims.SUBTITLE in text
    for item in claims.STATUS:
        assert item in text
    assert claims.STATUS_PENDING in text
    assert at.session_state["fm_screen"] == screen
    assert at.session_state["fm_theme"] == theme


def test_unknown_address_falls_back_to_overview():
    at = _app("nonsense", "neon")
    assert not at.exception
    assert at.session_state["fm_screen"] == "overview"
    assert at.session_state["fm_theme"] == "light"


def test_screen_and_theme_keys():
    at = _app("overview")
    at.button(key="nav-results").click().run()
    assert at.session_state["fm_screen"] == "results"
    assert (
        at.query_params["screen"] == ["results"]
        or at.query_params["screen"] == "results"
    )
    at.button(key="theme-dark").click().run()
    assert at.session_state["fm_theme"] == "dark"
    assert not at.exception


@pytest.mark.parametrize("screen", SLUGS)
def test_every_screen_opens_with_its_name_and_what_it_shows(screen):
    """One h1 and one "What you're looking at" sentence per screen (brief, section 3)."""
    at = _app(screen)
    markup = NOT_TEXT.sub(" ", _text(at) + _frame(at))
    assert len(re.findall(r"<h1\b", markup)) == 1
    assert f">{LABELS[screen]}</h1>" in markup
    assert markup.count(html.escape(claims.LOOKING)) + markup.count(claims.LOOKING) >= 1
    looking = re.findall(r'<p class="looking">.*?</p>', markup, re.DOTALL)
    assert len(looking) == 1
    sentence = _visible(looking[0]).replace(claims.LOOKING, "").strip()
    # one or two short sentences, not a paragraph
    assert 20 <= len(sentence) <= 160, sentence


@pytest.mark.parametrize("screen", SLUGS)
def test_no_study_jargon_in_what_a_visitor_reads(screen):
    _assert_plain(_read_by_a_visitor(_app(screen)))


def test_gain_letters_sit_only_behind_the_advanced_disclosure():
    doc = _frame(_app("break"))
    (advanced,) = ADVANCED.findall(doc)
    assert "<summary" in advanced and ">advanced<" in advanced
    assert "push · memory · damping (Kp · Ki · Kd)" in advanced
    assert len(GAINS.findall(_visible(advanced))) >= 3
    assert not GAINS.search(_visible(ADVANCED.sub(" ", doc)))


def test_overview_says_what_why_and_offers_one_way_in():
    at = _app("overview")
    text = _text(at)
    assert claims.HONEST_CAPTION in text
    for label in ("The system", "The test", "Why it matters"):
        assert f"<dt>{label}</dt>" in text
    assert text.count("<dt>") == 3
    # no vehicle drawing is left on the page (UI_RULES R-09, round 4)
    assert "art-vehicle" not in text and "art-flight" not in text
    at.button(key="cta-break").click().run()
    assert at.session_state["fm_screen"] == "break"
    assert len(at.get("iframe")) == 1


def test_bench_frame_is_self_contained_and_labelled():
    at = _app("break", "dark")
    (frame,) = at.get("iframe")
    doc = frame.proto.srcdoc
    assert 'id="fm-data"' in doc and "FMSim" in doc
    assert "color-scheme:dark" in doc
    # the gauge and the Mars example, each with its caption always in the markup
    assert "data-gauges" in doc and claims.HONEST_CAPTION in doc
    assert "Example: a mission to Mars" in doc and claims.MISSION_CAPTION in doc
    assert "orbits roughly to scale" in doc
    assert (
        "Plume length = thrust. Drift off the arc = thrust error at that moment." in doc
    )
    # the flight view of round 3 is gone
    for old in ("data-flight", 'data-view="flight"', "exhaust length", "tilt ="):
        assert old not in doc
    # every number on the bench sits under a MOCK tag in plain words
    assert claims.MOCK_TAG in doc and "MOCK · what-if" in doc
    assert doc.count("data-mock") >= 2
    # nothing but the bundled fonts is requested: no absolute address except the SVG namespace
    addresses = set(re.findall(r"https?://[^\s\"')]+", doc))
    assert addresses <= {"http://www.w3.org/2000/svg"}
    # controller labels allowed before G2b only; the hand-set harness gains are never shown
    assert "pid_fixed" not in doc
    for label in (claims.LEGACY, claims.YOU, claims.GRID, claims.CEM):
        assert label in doc


def test_the_mars_result_line_has_a_row_of_its_own():
    """Inside the row of the view it took two lines and ran under the caption at 1366x768.

    Seen in round 4, critique pass 3. ``check_app.py`` measures it in a browser
    ("no block of the display runs over its neighbour"); this keeps the markup
    from sliding back.
    """
    doc = _frame(_app("break"))
    start, line = doc.index('<div class="m-row">'), doc.index("data-waste-line")
    assert start < line
    row = doc[start:line]
    assert row.count("<div") == row.count("</div>"), (
        "the row of the view is closed before the result line"
    )
    assert doc.index("data-waste-line") < doc.index(claims.MISSION_CAPTION)


def test_a_window_too_short_for_the_bench_scrolls():
    """In a window a little shorter than 768 px the display was squeezed under its own content and blocks ran
    over each other, because the bench only looked at the frame's edge. Seen in round 4, last pass.

    ``check_app.py`` measures it in a browser at 1280x720; this keeps the three parts of the fix in place.
    """
    doc = _frame(_app("break"))
    # 1. in one viewport the display keeps the height of its content, so a short frame overflows and is noticed
    assert "html.fit .pane { flex: 1 1 0; min-height: auto; }" in doc
    # 2. the legend's own strip is measured before the bench decides whether it fits
    layout = doc[doc.index("function layout()") :]
    assert 0 < layout.index("keyRoom();") < layout.index("overflows()")
    # 3. no rule of a scrolling frame asks for the frame's own height
    start = doc.index("@media (min-width: 861px) and (max-height: 660px) {")
    block = doc[start : doc.index("\n}", start)]
    rules = [line.strip() for line in block.splitlines()[1:] if line.strip()]
    assert rules and all(rule.startswith("html.fit ") for rule in rules), rules


def test_bench_has_one_orange_key_and_no_extra_keys():
    doc = NOT_TEXT.sub(" ", _frame(_app("break")))
    assert doc.count('class="runkey"') == 1
    keys = re.findall(r"<button\b[^>]*>", doc)
    # replay, two display keys, two "flown by" keys, reset, run
    assert len(keys) == 7, keys


def test_results_today_shows_no_number():
    at = _app("results")
    text = _text(at)
    assert "No final result yet." in text
    assert "data-num" not in text and "<dd" not in text
    assert text.count("not run") == len(R.CHECK_NAMES)
    # nothing has run: "passed: 0 of 8" would read as eight failures
    assert (
        f"Checks run: 0 of {len(R.CHECK_NAMES)}" in text and "Checks passed" not in text
    )


def test_results_demo_is_off_without_the_flag(monkeypatch):
    monkeypatch.delenv("FM_DEMO_STATES", raising=False)
    at = _app("results", demo="evidence")
    assert "No final result yet." in _text(at)


@pytest.mark.parametrize(
    ("demo", "phrase"),
    [
        ("infra", "Experiments pending."),
        ("invalid", "did not pass the checks"),
        ("evidence", "One recorded final test, verified."),
    ],
)
def test_results_demo_states_carry_no_numbers(monkeypatch, demo, phrase):
    monkeypatch.setenv("FM_DEMO_STATES", "1")
    at = _app("results", demo=demo)
    assert not at.exception
    text = _text(at)
    assert phrase in text
    assert "design preview, not a result" in text
    for value in re.findall(r"<dd data-num>([^<]*)</dd>", text):
        assert not re.search(r"\d", value), value  # placeholders only
    _assert_plain(_read_by_a_visitor(at))


def test_results_evidence_from_a_verified_run(monkeypatch, evidence_results):
    view = R.load_results(evidence_results, allow_outside=True)
    assert view.state is R.ResultsState.EVIDENCE
    monkeypatch.setattr(R, "load_results", lambda *a, **k: view)
    from dashboard.views import results as screen

    markup = screen._screen(view, "") + screen._checks(view)
    assert "sealed · verified" in markup
    assert markup.count("data-num") >= 4
    assert "Checks passed: 8 of 8" in markup
    assert "data-evidence" in markup and "MOCK" not in markup
    _assert_plain(_visible(markup))


def test_tamper_one_action_breaks_the_seal_and_resets():
    at = _app("tamper")
    assert "sealed · verified" in _text(at)
    at.button(key="tamper-go").click().run()
    assert not at.exception
    text = _text(at)
    assert "seal broken · rejected" in text
    assert "The fingerprint of episodes.csv does not match" in text
    for word in ("passes", "rejected", "unchanged", "deleted"):
        assert word in text
    _assert_plain(_read_by_a_visitor(at))
    at.button(key="tamper-reset").click().run()
    assert "sealed · verified" in _text(at)
    assert "seal broken" not in _text(at)


def test_verifier_messages_are_said_in_plain_words():
    assert claims.plain_reason("payload hash mismatch: episodes.csv") == (
        "The fingerprint of episodes.csv does not match the one recorded with the run."
    )
    assert (
        "summary"
        in claims.plain_reason("summary.json does not match recomputed summary").lower()
    )
    assert claims.plain_reason("2 runs found under results/tier1-v1/test").startswith(
        "More than one"
    )
    assert claims.plain_reason("") == ""
    # a message with no plain form is not printed: it would put the core's own terms on the screen
    assert claims.plain_reason("split is 'dev'") == "The check failed."
    assert (
        claims.plain_reason("split is 'dev'", "Test used the unseen data")
        == "Failed check: Test used the unseen data."
    )
