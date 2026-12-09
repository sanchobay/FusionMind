"""The real app: every screen renders, the keys work, the wording holds.

The app has two views (backend/mode.py). Tests run in the jury view, the
default, unless they ask for the ``developer_view`` fixture.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.backend import claims
from dashboard.backend import results as R
from dashboard.ui import page
from dashboard.ui.page import LABELS, SLUGS

APP = str(Path(__file__).resolve().parents[1] / "app.py")
# The screens a visitor is offered (the jury view has no result screen).
OFFERED = page.available()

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


def _widgets(at: AppTest) -> str:
    """The words on Streamlit's own parts: every key, the text field and its hint."""
    keys = [b.label for b in at.button]
    fields = [f"{t.label} {t.placeholder}" for t in at.text_input]
    return " ".join([*keys, *fields])


def _read_by_a_visitor(at: AppTest) -> str:
    """Everything on the screen, the "advanced" disclosure of the bench left out."""
    return _visible(_text(at) + ADVANCED.sub(" ", _frame(at))) + " " + _widgets(at)


def _assert_plain(text: str, manifest: bool = False) -> None:
    """``manifest``: Try to cheat, whose canon wording names the manifest (claims.CHECK_SAY)."""
    if manifest:
        text = re.sub(r"\bmanifest\b", " ", text)
    assert not JARGON.search(text), JARGON.search(text).group(0)
    assert not GAINS.search(text), GAINS.search(text).group(0)
    assert "held-out" not in text
    assert text.lower().count("overshoot") == text.count(OVERSHOOT_EXPLAINED)
    assert "!" not in text


@pytest.mark.parametrize("screen", OFFERED)
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_screen_renders_with_nameplate(screen, theme):
    at = _app(screen, theme)
    assert not at.exception, at.exception
    text = _text(at)
    # registered title, subtitle and status line always appear together (R-07)
    assert claims.TITLE in text and claims.SUBTITLE in text
    assert claims.status_line() in _visible(text)
    assert at.session_state["fm_screen"] == screen
    assert at.session_state["fm_theme"] == theme


def test_unknown_address_falls_back_to_overview():
    at = _app("nonsense", "neon")
    assert not at.exception
    assert at.session_state["fm_screen"] == "overview"
    assert at.session_state["fm_theme"] == "light"


def test_screen_and_theme_keys():
    at = _app("overview")
    at.button(key="nav-tamper").click().run()
    assert at.session_state["fm_screen"] == "tamper"
    assert (
        at.query_params["screen"] == ["tamper"] or at.query_params["screen"] == "tamper"
    )
    at.button(key="theme-dark").click().run()
    assert at.session_state["fm_theme"] == "dark"
    assert not at.exception


def _opens_with_its_name(at: AppTest, screen: str) -> None:
    markup = NOT_TEXT.sub(" ", _text(at) + _frame(at))
    assert len(re.findall(r"<h1\b", markup)) == 1
    assert f">{LABELS[screen]}</h1>" in markup
    assert markup.count(html.escape(claims.LOOKING)) + markup.count(claims.LOOKING) >= 1
    looking = re.findall(r'<p class="looking">.*?</p>', markup, re.DOTALL)
    assert len(looking) == 1
    sentence = _visible(looking[0]).replace(claims.LOOKING, "").strip()
    # one or two short sentences, not a paragraph
    assert 20 <= len(sentence) <= 160, sentence


@pytest.mark.parametrize("screen", OFFERED)
def test_every_screen_opens_with_its_name_and_what_it_shows(screen):
    """One h1 and one "What you're looking at" sentence per screen (brief, section 3)."""
    _opens_with_its_name(_app(screen), screen)


@pytest.mark.parametrize("screen", SLUGS)
def test_every_developer_screen_opens_with_its_name_and_what_it_shows(
    screen, developer_view
):
    _opens_with_its_name(_app(screen), screen)


@pytest.mark.parametrize("screen", OFFERED)
def test_no_study_jargon_in_what_a_visitor_reads(screen):
    _assert_plain(_read_by_a_visitor(_app(screen)), screen == "tamper")


@pytest.mark.parametrize("screen", SLUGS)
def test_no_study_jargon_in_the_developer_view(screen, developer_view):
    _assert_plain(_read_by_a_visitor(_app(screen)), screen == "tamper")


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
    # the gauge with its caption always in the markup; a visitor's bench has no Mars example
    assert "data-gauges" in doc and claims.HONEST_CAPTION in doc
    markup = NOT_TEXT.sub(" ", doc)
    for part in ("data-mission", 'data-pane="mission"', "data-view", "Mars", "mission"):
        assert part not in markup, part
    assert claims.MISSION_CAPTION not in doc
    # the scope's axis is dimensionless (drawn by bench.js)
    assert '"output, dimensionless"' in doc and "model units" not in doc
    # the flight view of round 3 is gone
    for old in ("data-flight", 'data-view="flight"', "exhaust length", "tilt ="):
        assert old not in doc
    # what comes from practice data carries the label, and so do the sliders that change the conditions
    assert claims.PRACTICE_TAG in doc and claims.WHATIF_TAG in doc
    assert doc.count("data-practice") >= 2
    # nothing but the bundled fonts is requested: no absolute address except the SVG namespace
    addresses = set(re.findall(r"https?://[^\s\"')]+", doc))
    assert addresses <= {"http://www.w3.org/2000/svg"}
    # the hand-set harness gains are never shown; a visitor is offered two controllers
    assert "pid_fixed" not in doc
    for label in (claims.LEGACY, claims.YOU):
        assert label in doc


def test_developer_bench_names_all_four_controllers(developer_view):
    doc = _frame(_app("break"))
    assert "pid_fixed" not in doc
    for label in (claims.LEGACY, claims.YOU, claims.GRID, claims.CEM):
        assert label in doc


def test_developer_bench_keeps_the_mars_example_with_its_caption(developer_view):
    doc = _frame(_app("break"))
    assert "Example: a mission to Mars" in doc and claims.MISSION_CAPTION in doc
    assert "orbits roughly to scale" in doc
    assert (
        "Plume length = output. Drift off the arc = output error at that moment." in doc
    )
    assert 'data-view="mission"' in doc and 'data-view="gauge"' in doc


def test_the_mars_result_line_has_a_row_of_its_own(developer_view):
    """Inside the row of the view it took two lines and ran under the caption at 1366x768.

    Seen in round 4, critique pass 3. ``check_app.py`` measures it in a browser
    ("no block of the display runs over its neighbour"); this keeps the markup
    from sliding back. The line exists in the developer view only: a visitor's
    bench flies one controller and compares nothing.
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
    # play again, reset, run (one display: no display keys)
    assert len(keys) == 3, keys


def test_developer_bench_has_one_orange_key_and_no_extra_keys(developer_view):
    doc = NOT_TEXT.sub(" ", _frame(_app("break")))
    assert doc.count('class="runkey"') == 1
    keys = re.findall(r"<button\b[^>]*>", doc)
    # play again, two display keys, two "flown by" keys, reset, run
    assert len(keys) == 7, keys


def test_results_today_shows_no_number(developer_view):
    """The developer view keeps the screen of the checks; today nothing has run."""
    at = _app("results")
    text = _text(at)
    assert "No final result yet." in text
    assert "data-num" not in text and "<dd" not in text
    assert text.count('<span class="st">not run</span>') == len(R.CHECK_NAMES)
    # nothing has run: "passed: 0 of 8" would read as eight failures
    assert f"File checks run: 0 of {len(R.CHECK_NAMES)}" in text
    assert "checks passed" not in text.lower()


def test_results_demo_is_off_without_the_flag(monkeypatch, developer_view):
    monkeypatch.delenv("FM_DEMO_STATES", raising=False)
    at = _app("results", demo="evidence")
    assert "No final result yet." in _text(at)


def test_results_demo_is_off_for_a_visitor(monkeypatch):
    """A design preview never reaches the jury view, flag or no flag."""
    monkeypatch.setenv("FM_DEMO_STATES", "1")
    at = _app("results", demo="evidence")
    assert at.session_state["fm_screen"] == "overview"
    assert "design preview" not in _text(at)


@pytest.mark.parametrize(
    ("demo", "phrase"),
    [
        ("infra", "Experiments pending."),
        ("invalid", "did not pass the checks"),
        ("evidence", "One of four fixed sentences stands here."),
    ],
)
def test_results_demo_states_carry_no_numbers(
    monkeypatch, developer_view, demo, phrase
):
    monkeypatch.setenv("FM_DEMO_STATES", "1")
    at = _app("results", demo=demo)
    assert not at.exception
    text = _text(at)
    assert phrase in text
    assert "design preview · not a result" in text
    for value in re.findall(r"<dd data-num>([^<]*)</dd>", text):
        assert not re.search(r"\d", value), value  # placeholders only
    _assert_plain(_read_by_a_visitor(at))


def test_results_evidence_from_a_verified_run(final_run, developer_view):
    """The result screen is reached in the developer view only (test_jury_mode: never by a visitor)."""
    view = final_run()
    assert view.state is R.ResultsState.EVIDENCE
    at = _app("results")
    assert not at.exception
    assert at.session_state["fm_screen"] == "results"
    markup = _text(at)
    assert "sealed · file checks passed" in markup
    assert markup.count("data-num") >= 4
    assert "File checks passed: 8 of 8" in markup
    assert "data-evidence" in markup and "MOCK" not in markup
    _opens_with_its_name(at, "results")
    _assert_plain(_read_by_a_visitor(at))


# ---- Try to cheat: the file check of the live-demo checklist, one orange key per step


def _cheat_text(at: AppTest) -> str:
    return _visible(_text(at))


def _press(at: AppTest) -> str:
    at.button(key="cheat-check").click().run()
    assert not at.exception, at.exception
    return _cheat_text(at)


def _short(path: Path) -> str:
    from dashboard.backend import tamper
    from dashboard.ui import kit

    return kit.short_hash(tamper.sha256_file(path))


def test_cheat_runs_the_checklist_in_order_with_one_key():
    """The checklist's order: unchanged copy, one newline, unreadable, missing, restored."""
    from dashboard.backend import tamper
    from dashboard.views import tamper_check

    saved = tamper.committed_run()
    reference = _short(saved / "manifest.json")
    at = _app("tamper")
    assert not at.exception
    text = _cheat_text(at)
    # one key besides the screen and theme keys: the orange one, named after the next step
    assert [b.key for b in at.button if not b.key.startswith(("nav-", "theme-"))] == [
        "cheat-check"
    ]
    assert at.button(key="cheat-check").label == "Check an unchanged copy"
    # the reference before anything is copied: its identity, where it comes from, what the checker does
    assert f"manifest.json {reference}" in text
    assert f"saved with a {claims.PRACTICE_RUN}" in text
    assert claims.CHECKER in text and claims.CHECK_SAY not in text
    steps = [
        ("Add one newline to the episode file", [claims.COPY_MATCHES]),
        (
            "Make the episode file unreadable",
            [claims.CHANGE_DETECTED, claims.COPY_MISMATCH, claims.CHECK_SAY],
        ),
        (
            "Remove the episode file",
            ["Verification could not finish: the episode file cannot be read."],
        ),
        (
            "Restore the copy from the original",
            ["Verification could not finish: the episode file is missing."],
        ),
        (
            "Start again",
            [
                "Restored practice copy: matches the reference.",
                "only read, unchanged. The temporary folder is deleted.",
            ],
        ),
    ]
    for label, said in steps:
        text = _press(at)
        assert at.button(key="cheat-check").label == label
        for sentence in said:
            assert sentence in text, sentence
        # the same reference at every step, kept apart and unchanged; the scope always
        assert f"manifest.json {reference}" in text and "kept apart, unchanged" in text
        assert claims.CHECK_SCOPE in text and claims.PRACTICE_TAG in text
        _assert_plain(_read_by_a_visitor(at), manifest=True)
        if label == "Make the episode file unreadable":
            # the affected file, and the fingerprint recorded against the one found
            recorded = _short(saved / "episodes.csv")
            assert (
                "Episode file in practice copy 2, one newline added at the end." in text
            )
            assert f"Fingerprint recorded {recorded}" in text
            # the drawing says it too (its spoken label)
            assert "episode file mismatch; summary matches" in text
    # the list beside the display: what the check answered at each step
    for row in (
        "Unchanged copy matches",
        "One newline added mismatch",
        "Episode file unreadable could not finish",
        "Episode file missing could not finish",
        "Copy restored matches",
    ):
        assert row in text, row
    demo = at.session_state[tamper_check.DEMO]
    assert demo.complete and not demo.done[-1].folder.exists()
    # start again: back to the reference and the plan
    text = _press(at)
    assert at.button(key="cheat-check").label == "Check an unchanged copy"
    assert "checked against this reference, one step at a time" in text
    assert tamper_check.DEMO not in at.session_state


def test_cheat_says_so_when_the_temporary_folder_is_gone():
    """A folder removed between two steps (by the system or by hand) is said, and the demo starts again."""
    import shutil

    from dashboard.views import tamper_check

    at = _app("tamper")
    _press(at)
    shutil.rmtree(at.session_state[tamper_check.DEMO].folder)
    text = _press(at)
    assert "That step could not be done: the temporary folder was gone." in text
    assert at.button(key="cheat-check").label == "Check an unchanged copy"
    assert claims.COPY_MATCHES in _press(at)
    assert at.session_state[tamper_check.DEMO].close()  # leave no folder behind


def test_cheat_screen_shows_no_result_and_keeps_its_scope():
    """Practice data under its label, the scope of the check, no controller and no comparison."""
    from dashboard.views import tamper_check

    at = _app("tamper")
    texts = [_read_by_a_visitor(at)]
    for _ in range(2):
        _press(at)
        texts.append(_read_by_a_visitor(at))
    assert at.session_state[tamper_check.DEMO].close()  # leave no folder behind
    for text in texts:
        assert claims.PRACTICE_TAG in text and claims.CHECK_SCOPE in text
        low = text.lower()
        for word in (
            "legacy",
            "your own settings",
            "grid search",
            "cross-entropy",
            "better",
            "tracking error",
            "lower error",
        ):
            assert word not in low, word
        assert not re.search("[a-z]+ search(es)?", low.replace("research", ""))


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
    # the load checks of the practice run, and a sound record with nothing to show
    for raw in (
        "not a practice run: split must be dev, id 0",
        "made from unsaved code: code_dirty is not false",
        "folder name differs from the run id",
        R.NO_PRIMARY,
    ):
        said = claims.plain_reason(raw)
        assert said not in ("", "The check failed."), raw
        assert not JARGON.search(said) and "code_dirty" not in said, said
