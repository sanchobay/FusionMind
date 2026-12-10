"""The lab (dashboard/lab_app.py): three steps, the demonstration notice, the judge,
the certificate, and the same wording rules as the jury view.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.backend import claims, lab
from dashboard.views import lab as view

from .test_app_smoke import ADVANCED, JARGON, NOT_TEXT, _text, _visible, _widgets
from .test_guards import TEST_PATH
from .test_jury_mode import CODES, NOVELTY, TITLE_ONLY

DASH = Path(__file__).resolve().parents[1]
APP = str(DASH / "lab_app.py")
LAB_SOURCES = [
    DASH / "lab_app.py",
    DASH / "run_lab.py",
    DASH / "views" / "lab.py",
    DASH / "backend" / "lab.py",
    DASH / "ui" / "assets" / "lab.css",
]
STEPS = lab.STEP_SLUGS
SCREENS = [("rig", look) for look in view.LOOKS] + [("judge", "1"), ("cert", "1")]
# the label of the exploratory tuner is shown as written; "dev" stays out of all else
EXPLORATORY_LABEL = "exploratory · dev · not evidence"


def _app(step: str, look: str = "1", theme: str = "light") -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    at.query_params["step"] = step
    at.query_params["look"] = look
    at.query_params["theme"] = theme
    return at.run()


def _read(at: AppTest) -> str:
    return _visible(_text(at)) + " " + _widgets(at)


def _plain(at: AppTest) -> str:
    """What a visitor reads, the "more detail" disclosures left out."""
    return _visible(ADVANCED.sub(" ", _text(at))) + " " + _widgets(at)


def _check_words(text: str) -> None:
    low = text.lower()
    for phrase in claims.FORBIDDEN_PHRASES:
        assert phrase not in low, phrase
    for word in claims.FORBIDDEN_WORDS:
        assert not re.search(rf"\b{re.escape(word)}\b", low), word
    for word in ("replay", "winner", "teammates", "two of us"):
        assert word not in low, word
    assert not NOVELTY.search(text), NOVELTY.search(text).group(0)
    rest = text.replace(claims.TITLE, " ").replace(claims.SUBTITLE, " ")
    assert not TITLE_ONLY.search(rest), TITLE_ONLY.search(rest).group(0)
    assert not CODES.search(rest), CODES.search(rest).group(0)
    assert "!" not in rest


def _certified(at: AppTest, method: str = "random_search") -> AppTest:
    at.button(key=f"lab-make-{method}").click().run()
    return at


# ---- every screen ---------------------------------------------------------------------


@pytest.mark.parametrize(("step", "look"), SCREENS)
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_every_step_renders_with_nameplate(step, look, theme):
    at = _app(step, look, theme)
    assert not at.exception, at.exception
    text = _text(at)
    assert claims.TITLE in text and claims.SUBTITLE in text
    assert claims.status_line() in _visible(text)


@pytest.mark.parametrize(("step", "look"), SCREENS)
def test_every_step_has_one_name_one_question_and_one_orange_key(step, look):
    at = _app(step, look)
    markup = NOT_TEXT.sub(" ", _text(at))
    assert len(re.findall(r"<h1\b", markup)) == 1
    assert f">{lab.STEP_LABELS[step]}</h1>" in markup
    assert lab.QUESTIONS[step] in _visible(markup)
    keys = [b for b in at.button if b.key == "lab-go"]
    expected = {"rig": 0 if look == "3" else 1, "judge": 1, "cert": 0}[step]
    assert len(keys) == expected


@pytest.mark.parametrize(("step", "look"), SCREENS[:4])
def test_the_demonstration_notice_is_shown_large_and_first(step, look):
    at = _app(step, look)
    text = _text(at)
    assert lab.DEMO_NOTICE in _visible(text)
    assert lab.DEMO_LABEL in _visible(text)
    notice = text.index("lab-notice")
    assert notice < text.index("lab-headline")


@pytest.mark.parametrize(("step", "look"), SCREENS)
def test_no_banned_word_or_project_code(step, look):
    at = _app(step, look)
    _check_words(_read(at))


@pytest.mark.parametrize(("step", "look"), SCREENS)
def test_no_study_jargon_outside_more_detail(step, look):
    text = _plain(_app(step, look))
    assert not JARGON.search(text), JARGON.search(text).group(0)


def test_no_comparison_of_the_project_methods_is_named():
    for step, look in SCREENS:
        low = _read(_app(step, look)).lower()
        for word in ("cross-entropy", "grid search", "b2"):
            assert word not in low, (step, word)


# ---- step 1 and 2 ---------------------------------------------------------------------


def test_choosing_a_cheat_changes_the_screen():
    at = _app("rig")
    at.button(key="lab-cheat-seeds").click().run()
    assert at.session_state[view.CHEAT_KEY] == "seeds"
    assert lab.cheat("seeds").question in _visible(_text(at))


def test_the_judge_catches_the_cheat_and_answers_by_the_rules():
    at = _app("rig")
    at.button(key="lab-go").click().run()
    assert at.session_state["lab_step"] == "judge"
    text = _visible(_text(at))
    assert "Your comparison: caught. Method A had 50 tries, Method B 5." in text
    assert "Fair re-run" in text and "No practical difference" in text


def test_a_fair_knob_gives_a_fair_verdict():
    at = _app("rig", "2")
    at.slider(key=view.knob_key("budget")).set_value(5).run()
    text = _visible(_text(at))
    assert "Every rule holds." in text
    assert "Method A had" not in text


def test_peeking_can_be_switched_off():
    at = _app("rig", "3")
    at.toggle(key=view.knob_key("peek")).set_value(False).run()
    assert not lab.trial("peek", 0).caught
    assert lab.trial("peek", 1).caught


def test_knobs_at_their_fair_end_make_a_fair_set_up():
    assert not lab.trial("budget", 5).caught
    assert not lab.trial("peek", 0).caught
    assert not lab.trial("seeds", 1).caught
    for key in ("budget", "peek", "seeds"):
        *_, start = lab.knob_range(key)
        assert lab.trial(key, start).caught


# ---- step 3 -----------------------------------------------------------------------------


def test_the_certificate_step_starts_empty():
    at = _app("cert")
    assert "No certificate yet" in _text(at)
    assert not [b for b in at.button if b.key == "lab-go"]


@pytest.mark.parametrize("method", [name for name, _ in lab.TUNERS])
def test_a_certificate_turns_red_after_one_byte_and_back_after_undo(method):
    at = _certified(_app("cert"), method)
    demo = at.session_state[view.CERT_KEY]
    try:
        text = _visible(_text(at))
        assert "Every file matches the certificate." in text
        assert demo.seal in text
        if method == "exploratory_bayes":
            assert EXPLORATORY_LABEL in text
        at.button(key="lab-go").click().run()
        text = _visible(_text(at))
        assert "Change detected in openbench-diagnostics.csv." in text
        assert "changed" in text and "Check failed" in _text(at).replace(
            "CHECK", "Check"
        )
        at.button(key="lab-go").click().run()
        assert "Every file matches the certificate." in _visible(_text(at))
    finally:
        demo.close()
    assert demo.closed


def test_making_another_certificate_closes_the_first():
    at = _certified(_app("cert"))
    first = at.session_state[view.CERT_KEY]
    at = _certified(at, "exploratory_bayes")
    second = at.session_state[view.CERT_KEY]
    try:
        assert first.closed and not second.closed
    finally:
        second.close()


def test_cert_demo_works_only_in_a_temporary_folder():
    demo = lab.CertDemo(
        "random_search",
        code="abc",
        env={
            "policy": "p",
            "fingerprint_sha256": "0" * 64,
            "python": "3.11",
            "os_family": "T",
            "cpu_architecture": "x",
        },
    )
    try:
        assert "results" not in demo.folder.parts
        assert DASH.parent not in demo.folder.parents
        assert demo.state().check.ok
        demo.change_one_byte("openbench-report.txt")
        assert [f.name for f in demo.state().check.wrong()] == ["openbench-report.txt"]
        demo.restore()
        assert demo.state().check.ok
    finally:
        demo.close()
    assert demo.closed


# ---- guards -------------------------------------------------------------------------------


def test_the_lab_reads_no_protected_split():
    for path in LAB_SOURCES:
        text = path.read_text(encoding="utf-8")
        assert not TEST_PATH.search(text), path.name
        assert "results/" not in text and "RESULTS_DIR" not in text, path.name
        assert "split" not in text.lower(), path.name


def test_the_lab_is_offline():
    allowed = {"http://www.w3.org/2000/svg"}
    for path in LAB_SOURCES:
        found = set(
            re.findall(r"https?://[^\s\"')]+", path.read_text(encoding="utf-8"))
        )
        assert found <= allowed, (path.name, found - allowed)


# ---- Streamlit Cloud (no run.py) ----------------------------------------------------------


def _config() -> dict:
    import tomllib

    return tomllib.loads(
        (DASH.parent / ".streamlit" / "config.toml").read_text("utf-8")
    )


def test_fonts_are_served_without_run_py():
    """Streamlit Cloud starts the app with 'streamlit run': the config serves dashboard/static."""
    assert _config()["server"]["enableStaticServing"] is True


def test_the_accent_of_the_config_is_the_run_key_token():
    from dashboard.ui import tokens

    assert _config()["theme"]["primaryColor"] == tokens.LIGHT["run"]


def test_look_two_is_the_default():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert at.session_state["lab_look"] == "2"
    assert at.session_state["lab_step"] == "rig"
    assert (
        next(b for b in at.button if b.key == "lab-go").label == "See the fair re-run"
    )
