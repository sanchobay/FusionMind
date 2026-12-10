"""Step 4 of the lab (views/lab_check.py, backend/lab_check.py): check your own
comparison. The same wording rules as the other lab steps; steps 1-3 are untouched.
"""

from __future__ import annotations

import re

import pytest

from dashboard.backend import lab, lab_check
from fusionmind_judge import DEMO_LABEL
from fusionmind_judge import check as judge

from .test_app_smoke import JARGON, NOT_TEXT, _text, _visible
from .test_lab import _app, _check_words, _plain, _read

FIXED = {"code": "0" * 40, "env": {"python": "3.11", "os_family": "Linux",
         "cpu_architecture": "x86_64", "policy": "p", "fingerprint_sha256": "f" * 64}}  # fmt: skip


def _pick(at, key):
    at.button(key=f"lab-ex-{key}").click().run()
    return at


def test_step_four_is_the_last_step_and_steps_one_to_three_keep_their_place():
    assert lab.STEP_SLUGS == ("rig", "judge", "cert", "check")
    assert lab.STEP_LABELS["check"] == "Check your own"


def test_step_four_renders_with_one_name_and_one_question():
    at = _app("check", "2")
    assert not at.exception
    markup = NOT_TEXT.sub(" ", _text(at))
    assert len(re.findall(r"<h1\b", markup)) == 1
    assert ">Check your own</h1>" in markup
    assert lab.QUESTIONS["check"] in _visible(markup)
    assert "FusionMind: AI-Driven Optimization" in _read(at)  # the nameplate


@pytest.mark.parametrize(
    ("key", "word", "line"),
    [
        ("fair", "Fair", "No practical difference"),
        (
            "budget",
            "Caught",
            "Method A used 1000 tries, Method B 100 (rows 3–242, 243–482).",
        ),
        (
            "peek",
            "Caught",
            "Method A is scored only on cases it was tuned on (rows 3–42).",
        ),
    ],
)
def test_each_example_shows_the_verdict_and_where(key, word, line):
    at = _pick(_app("check", "2"), key)
    assert not at.exception
    text = _read(at)
    assert word in text and line in text
    assert DEMO_LABEL in text
    assert "lab-check-download" in [b.key for b in at.get("download_button")]


@pytest.mark.parametrize("key", ["fair", "budget", "peek"])
def test_no_banned_word_and_no_jargon_outside_more_detail(key):
    at = _pick(_app("check", "2"), key)
    _check_words(_read(at))
    plain = _plain(at)
    assert not JARGON.search(plain), JARGON.search(plain).group(0)


def test_the_rule_lamps_say_broken_or_kept():
    at = _pick(_app("check", "2"), "budget")
    markup = _text(at)
    assert re.search(r"Equal budget</span><span class=\"st\">broken", markup)
    assert re.search(r"Separate check cases</span><span class=\"st\">kept", markup)


def test_the_file_format_sits_behind_more_detail():
    at = _app("check", "2")
    markup = _text(at)
    assert "More detail: the file format" in markup
    assert "method, run_id, seed, budget_used, split, case_id, error" in markup


# ---- the backend: uploads and the temporary folder ------------------------------------------


def test_an_upload_without_the_needed_columns_gets_a_plain_error():
    demo = lab_check.CheckDemo()
    try:
        c = demo.upload("mine.csv", b"method,error\nA,1\n")
        assert c.result is None and c.seal == ""
        assert c.error.startswith(
            "Missing columns: run_id, seed, budget_used, split, case_id."
        )
    finally:
        demo.close()
    assert demo.closed


def test_an_uploaded_fair_file_gets_a_verdict_and_a_certificate():
    data = lab_check.example_path("fair").read_bytes()
    demo = lab_check.CheckDemo()
    try:
        c = demo.upload("../../my results.csv", data, **FIXED)
        assert c.name == "my-results.csv"  # no path from the visitor is used
        assert c.result.fair and c.label == judge.USER_LABEL
        assert len(c.seal) == 64 and c.seal in c.printable
    finally:
        demo.close()


def test_a_large_upload_is_refused():
    demo = lab_check.CheckDemo()
    try:
        c = demo.upload("big.csv", b"x" * (lab_check.MAX_UPLOAD + 1))
        assert c.result is None and "larger than 5 MB" in c.error
    finally:
        demo.close()


def test_the_examples_are_the_three_made_up_files():
    assert [k for k, *_ in lab_check.EXAMPLES] == ["fair", "budget", "peek"]
    for key, *_ in lab_check.EXAMPLES:
        assert lab_check.example_path(key).is_file()
