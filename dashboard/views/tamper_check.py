"""Tamper check: alter one number in a temporary copy and watch the seal break.

One action. The saved practice run is only read; the copy lives in a temporary
folder and is deleted before the result is shown (backend/tamper.py).
"""

from __future__ import annotations

from html import escape
from string import ascii_uppercase

import streamlit as st

from dashboard.backend import claims, tamper
from dashboard.ui import art, kit, page

COLUMN = "iae"
KEY = "fm_tamper"
LOOKING = "the saved record of the practice runs, under a seal. Alter one number and the seal breaks."


def _nudge(old: str) -> str:
    """The altered value: the saved one made 10% better."""
    return f"{float(old) * 0.9:.6g}"


def _show(value: str) -> str:
    """A cell value at the precision of the screen (six significant digits)."""
    try:
        return f"{float(value):.6g}"
    except ValueError:
        return escape(value)


def _target() -> tuple[int, str, str]:
    """(row index, plain description, saved value) of the cell to alter."""
    row, label = tamper.row_choices()[0]
    # the backend's label: "row 0 · step · dev sample A · legacy_ffp"
    _, _, sample, _ = (part.strip() for part in label.split("·"))
    # a number, as on the bench, where A and B are the two controllers
    number = ascii_uppercase.index(sample.rsplit(" ", 1)[-1]) + 1
    # "as saved": the bench adds a disturbance by default, so its number for this run is larger
    # (tests/test_bench.py: with the disturbance at zero the bench gives this very number)
    what = (
        f"episodes.csv: total error of the legacy controller in practice run {number}, "
        "as saved (no added disturbance)"
    )
    return row, what, tamper.cell(row, COLUMN)


def _alter() -> None:
    row, _, old = _target()
    st.session_state[KEY] = tamper.run_tamper(row, COLUMN, _nudge(old), 0)


def _reset() -> None:
    st.session_state.pop(KEY, None)


def _reason(message: str) -> str:
    text = claims.plain_reason(message)
    return f'<p class="verifier">{escape(text)}</p>' if text else ""


def _screen(out: tamper.TamperOutcome | None) -> str:
    run = tamper.committed_run()
    if out is None:
        intact = tamper.verify(run)
        digest = tamper.sha256_file(run / "episodes.csv")
        seal = (
            kit.stamp(
                "sealed", "sealed · verified", f"episodes.csv {kit.short_hash(digest)}"
            )
            if intact.ok
            else kit.stamp(
                "bad", "seal broken", f"episodes.csv {kit.short_hash(digest)}"
            )
        )
        say = "A fingerprint is a short code computed from a file. Change the file and the code changes."
        why = "The change is made in a temporary copy. The saved files are only read."
        extra = "" if intact.ok else _reason(intact.message)
        drawing = art.sealed_run(tamper.RUN_FILES, broken=not intact.ok)
    else:
        broken = not out.edited.ok
        seal = (
            kit.stamp(
                "bad",
                "seal broken · rejected",
                f"episodes.csv {kit.short_hash(out.sha_after)}",
            )
            if broken
            else kit.stamp(
                "sealed",
                "sealed · verified",
                f"episodes.csv {kit.short_hash(out.sha_after)}",
            )
        )
        say = (
            "The check rejected the altered copy."
            if broken
            else "The check accepted the altered copy."
        )
        why = "One number was changed in a copy of episodes.csv. " + (
            "This is what the check answered:"
            if broken
            else "The check did not notice."
        )
        extra = _reason(out.edited.message) if broken else ""
        drawing = art.sealed_run(
            tamper.RUN_FILES, altered=("episodes.csv",), broken=broken
        )
    return (
        '<div class="bezel fill"><div class="lcd tam-lcd"><div class="tam-text">'
        f'{seal}<p class="say" role="status">{say}</p>'
        f'<p class="why">{why}</p>{extra}</div>'
        f'<figure class="tam-art">{drawing}</figure></div></div>'
    )


def _side(out: tamper.TamperOutcome | None) -> str:
    _, what, old = _target()
    if out is None:
        values = f"<span data-num>{_show(old)}</span>"
        rows = [("off", "Altered copy", "not made yet")]
    else:
        values = (
            f'<span data-num>{_show(out.old_value)}</span><span class="to">altered to</span>'
            f"<span data-num>{_show(out.new_value)}</span>"
        )
        rows = [
            (
                "on" if out.untouched.ok else "bad",
                "Untouched copy",
                "passes" if out.untouched.ok else "fails",
            ),
            (
                "bad" if not out.edited.ok else "on",
                "Altered copy",
                "rejected" if not out.edited.ok else "accepted",
            ),
            (
                "on" if out.committed_unchanged else "bad",
                "Saved files",
                "unchanged" if out.committed_unchanged else "changed",
            ),
            (
                "on" if out.temp_deleted else "bad",
                "Temporary copy",
                "deleted" if out.temp_deleted else "left behind",
            ),
        ]
    return (
        '<div class="stack" data-mock><h2 class="legend">The number to alter</h2>'
        f'<div class="change"><span class="what">{escape(what)}</span>'
        f'<span class="vals">{values}</span>{kit.tag(claims.MOCK_TAG)}</div>'
        + kit.lamps(rows, "What happened")
        + "</div>"
    )


def render() -> None:
    out = st.session_state.get(KEY)
    page.head("tamper", LOOKING)
    with st.container(key="fm-tam-top"):
        page.html(_screen(out))
        with st.container(key="fm-tam-side"):
            page.html(_side(out))
            if out is None:
                st.button(
                    "Alter one number",
                    key="tamper-go",
                    width="stretch",
                    on_click=_alter,
                )
            else:
                st.button("Reset", key="tamper-reset", width="stretch", on_click=_reset)
    page.html(
        '<p class="foot-note">Rewriting the summary and the fingerprints as well would pass this file check. '
        "The project's change history, which a person checks outside this page, would still show the edit.</p>"
    )
