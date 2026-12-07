"""Overview: what the system is, what is tested, why it matters, where the study stands."""

from __future__ import annotations

import streamlit as st

from dashboard.backend import claims
from dashboard.backend import results as R
from dashboard.ui import art, kit, page

LOOKING = "a study that compares two ways for a computer to find controller settings, and where that study stands today."

# Three short lines (round 4 brief, section 4): what the system is, what is tested,
# why it matters. The main comparison is the study's own (ADR-006): the search by
# CEM against a grid search with the same budget (the same number of candidate
# settings tried). No direction is claimed.
LINES = (
    (
        "The system",
        (
            "A controller keeps one quantity on its target against outside pushes, as a thermostat does for a room. "
            "Here that quantity is engine thrust, as an illustration only."
        ),
    ),
    (
        "The test",
        (
            "Two computer searches look for controller settings, each allowed the same number of tries: "
            "one checks a fixed grid of settings, the other narrows in round by round (CEM). "
            "The question is which one finds better settings."
        ),
    ),
    (
        "Why it matters",
        (
            "A search can look good just by memorising its practice runs. So the rules will be fixed in advance, "
            "any edit to the results leaves a trace, and the final test will use runs neither search has seen."
        ),
    ),
)
FINAL_TEST = {
    R.ResultsState.NO_RESULTS: ("off", "not run"),
    R.ResultsState.INFRA_ONLY: ("off", "not run"),
    R.ResultsState.EVIDENCE: ("on", "verified"),
    R.ResultsState.INVALID: ("bad", "invalid"),
}


def render() -> None:
    state = R.load_results().state
    kind, word = FINAL_TEST[state]
    today = (
        "Numbers marked MOCK are practice data. The final test result is on the Results screen."
        if state is R.ResultsState.EVIDENCE
        else "Every number shown today is MOCK: practice data, not the final result."
    )
    rows = [(k, name, status) for name, status, k in claims.GATES]
    rows.append((kind, "Final test on unseen data", word))
    lines = "".join(
        f"<div><dt>{name}</dt><dd>{text}</dd></div>" for name, text in LINES
    )
    page.head("overview", LOOKING)
    with st.container(key="fm-ov-top"):
        page.html(
            f'<div class="bezel fill"><div class="lcd ov-lcd"><dl class="ov-lines">{lines}</dl>'
            f'<p class="honest">{claims.HONEST_CAPTION} {today}</p></div></div>'
        )
        with st.container(key="fm-ov-side"):
            page.html(
                '<div class="stack"><h2 class="legend">Where the study stands</h2>'
                + kit.lamps(rows, "Where the study stands")
                + '<p class="note">No result is shown until the final test passes every check.</p></div>'
            )
            st.button(
                "Try to break the controller",
                key="cta-break",
                width="stretch",
                on_click=page.go,
                args=("break",),
            )
    page.html(
        '<figure class="flow"><figcaption class="legend">The control loop under test, schematic</figcaption>'
        f'<div class="loopbox">{art.loop_wide()}{art.loop_compact()}</div></figure>'
    )
