"""Overview: what the system is, what is tested, why it matters, where the study stands.

It opens with the team's main line and ends with the loop under test and a small
panel on what the study assumes and claims (claims.LIMITS).
"""

from __future__ import annotations

from html import escape

import streamlit as st

from dashboard.backend import claims
from dashboard.backend import results as R
from dashboard.ui import art, kit, page

LOOKING = claims.MAIN_LINE

# Three short lines: what the system is, what is tested, why it matters. The
# main comparison is the study's own (ADR-006): cross-entropy search against a
# grid search with the same budget (the same number of candidate settings
# tried). No direction is claimed: the second line asks the question.
LINES = (
    (
        "The system",
        (
            "A controller keeps one quantity on its target against outside pushes, as a thermostat does for a room. "
            "Here that quantity is the output of a simple one-equation model."
        ),
    ),
    (
        "The test",
        (
            "Two searches look for the controller's settings, each allowed the same number of tries: "
            "grid search checks a fixed grid of settings, cross-entropy search narrows in round by round. "
            "The question is which one leaves less tracking error: the gap between the output and its target."
        ),
    ),
    (
        "Why it matters",
        (
            "A search can look good just by memorising its practice cases. So the rules are written before the test, "
            "saved results are sealed with fingerprints, and the final comparison uses cases neither search has seen."
        ),
    ),
)
# The last row of "Where the study stands" and the note under the rows, by what the loader found.
FINAL = {
    R.ResultsState.NO_RESULTS: (
        claims.FINAL_NOT_RUN,
        "No result is shown before the final comparison is run and its record passes the file checks.",
    ),
    R.ResultsState.EVIDENCE: (
        claims.FINAL_RUN,
        "The result is on the Results screen.",
    ),
    R.ResultsState.INVALID: (
        claims.FINAL_REJECTED,
        "Nothing from that record is shown.",
    ),
}
FINAL[R.ResultsState.INFRA_ONLY] = FINAL[R.ResultsState.NO_RESULTS]
# The jury view has no result screen to point to (ui/page.py).
NOT_SHOWN = "Its result is not shown in this view."


def _limits() -> str:
    items = "".join(
        f"<li><b>{escape(lead)}</b> {escape(text)}</li>" for lead, text in claims.LIMITS
    )
    return (
        f'<aside class="limits" aria-label="{escape(claims.LIMITS_TITLE)}">'
        f'<h2 class="legend">{escape(claims.LIMITS_TITLE)}</h2><ul>{items}</ul></aside>'
    )


def render(view: R.ResultsView) -> None:
    (final, lamp), note = FINAL[view.state]
    if view.state is R.ResultsState.EVIDENCE and page.RESULT not in page.available():
        note = NOT_SHOWN
    rows = [(kind, words, "") for words, kind in claims.PROGRESS]
    rows.append((lamp, final, ""))
    lines = "".join(
        f"<div><dt>{name}</dt><dd>{text}</dd></div>" for name, text in LINES
    )
    page.head("overview", LOOKING)
    with st.container(key="fm-ov-top"):
        page.html(
            f'<div class="bezel fill"><div class="lcd ov-lcd"><dl class="ov-lines">{lines}</dl>'
            f'<p class="honest">{claims.HONEST_CAPTION}</p></div></div>'
        )
        with st.container(key="fm-ov-side"):
            page.html(
                '<div class="stack"><h2 class="legend">Where the study stands</h2>'
                + kit.lamps(rows, "Where the study stands")
                + f'<p class="note">{note}</p></div>'
            )
            st.button(
                "Try to break the controller",
                key="cta-break",
                width="stretch",
                on_click=page.go,
                args=("break",),
            )
    # a section, not a div: the layout's "div:has(.flow)" rule (streamlit.css) must not reach it
    page.html(
        '<section class="ov-bottom">'
        '<figure class="flow"><figcaption class="legend">The control loop under test, schematic</figcaption>'
        f'<div class="loopbox">{art.loop_wide()}{art.loop_compact()}</div></figure>'
        f"{_limits()}</section>"
    )
