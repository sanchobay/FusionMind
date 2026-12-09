"""Results: the outcome of the final comparison, shown only from a verified run.

The screen is in the developer view only: a visitor (the jury view) never
reaches it (ui/page.py keeps it out of the top bar, and its address opens the
Overview). With ``EVIDENCE`` from ``backend.results``, exactly one final-test
run that passed every check, it shows ONE comparison,
cross-entropy search against the equal-budget grid search, tracking error only:
one of four fixed sentences (``claims.OUTCOME_*``, chosen by ``results.decide``),
the numbers behind it, and the line ``claims.RESULT_SCOPE``. No number is typed
here; every one is read from the run's verified ``summary.json``. There is no
table of the controllers' own scores: side by side they would read as a
ranking, and a paired difference is never derived from pooled medians.

The other states (nothing recorded, a rejected record) have a screen only in
the developer view (backend/mode.py). There, ``FM_DEMO_STATES=1`` also lets a
designer look at them with ``?demo=infra|invalid|evidence``. A demo is stamped
as a design preview and shows digit placeholders, never numbers.
"""

from __future__ import annotations

import os
from html import escape

import streamlit as st

from dashboard.backend import claims, mode
from dashboard.backend import results as R
from dashboard.ui import art, kit, page

DEMO_ENV = "FM_DEMO_STATES"
DEMO_TAG = "design preview · not a result"

# Plain words for the eight checks of the loader (same order as R.CHECK_NAMES).
CHECK_LABELS = dict(
    zip(
        R.CHECK_NAMES,
        (
            "Record is in the current format",
            "Test used the unseen cases",
            "Code matches a saved version",
            "Record names the fixed rules and settings",
            "Record is marked as the final test",
            "Attempt is recorded, start to finish",
            "Files match their fingerprints",
            "Summary matches the single runs",
        ),
        strict=True,
    )
)
LAMP = {"pass": "on", "fail": "bad", "not run": "off"}
SENTENCE = {
    R.Outcome.CROSS_ENTROPY: claims.OUTCOME_CROSS_ENTROPY,
    R.Outcome.GRID: claims.OUTCOME_GRID,
    R.Outcome.NO_DIFFERENCE: claims.OUTCOME_NO_DIFFERENCE,
    R.Outcome.UNCLEAR: claims.OUTCOME_UNCLEAR,
}
# The numbers under the sentence (label, small print). The small print of the
# last two is completed from the run (cases left out, cases where both failed).
CELL_LABELS = (
    (
        "Median paired difference",
        "cross-entropy minus grid, case by case; below zero favours cross-entropy search",
    ),
    (
        "95% interval",
        f"of that difference; within ±{R.MARGIN:g} counts as no practical difference",
    ),
    ("Cases", "each run by both searches on identical inputs"),
    ("Failed runs", "cross-entropy search · grid search"),
)
METHOD = (
    (
        "Two searches tune the same controller on one simplified model, each with the same "
        "number of tries: a grid search and cross-entropy search."
    ),
    (
        "Identical inputs: both get the same model, target, disturbance "
        "and sensor noise. The inputs are fingerprinted."
    ),
    (
        "Score: tracking error, the gap between the output and its target added up over a run. "
        "Lower is better."
    ),
    "Final test: one recorded attempt on cases neither search had seen, shown only after all eight file checks pass.",
)
LOOKING = {
    R.ResultsState.NO_RESULTS: "where the result of the final test will appear. The final test has not been run yet.",
    R.ResultsState.INFRA_ONLY: "where the result of the final test will appear. The final test has not been run yet.",
    R.ResultsState.INVALID: "a recorded final test that failed a check. None of its numbers is shown.",
    R.ResultsState.EVIDENCE: "the result of the final comparison: one test on cases neither search had seen, "
    "shown because every file check passed.",
}


def _demo() -> str:
    if mode.jury() or os.environ.get(DEMO_ENV) != "1":
        return ""
    name = st.query_params.get("demo", "")
    return name if name in ("infra", "invalid", "evidence") else ""


def _demo_view(name: str) -> R.ResultsView:
    """A view for a design preview. It carries no numbers."""
    if name == "infra":
        return R.ResultsView(R.ResultsState.INFRA_ONLY)
    names = R.CHECK_NAMES
    if name == "invalid":
        detail = "payload hash mismatch: episodes.csv"
        checks = (
            *(R.Check(n, "pass") for n in names[:6]),
            R.Check(names[6], "fail", detail),
            R.Check(names[7], "not run"),
        )
        return R.ResultsView(R.ResultsState.INVALID, checks=checks, message=detail)
    return R.ResultsView(
        R.ResultsState.EVIDENCE, checks=tuple(R.Check(n, "pass") for n in names)
    )


def _number(value: object) -> str:
    """A number of the summary with its sign; what is not a number is said in words.

    Missing (``None``) is "not available". The core's strings stand for a value
    beyond any number, which a failed run causes: an interval end ("-unbounded",
    "+unbounded") is "unbounded", a median ("-inf", "+inf") is "no finite value".
    """
    if value is None:
        return "not available"
    if isinstance(value, str):
        return "unbounded" if "unbounded" in value else "no finite value"
    return f"{value:+.3f}".replace("-", "−")  # a true minus sign, as on the bench


def _cells(values: tuple[str, ...], notes: tuple[str, ...]) -> str:
    items = "".join(
        f'<div class="cell"><dt>{label}</dt><dd data-num>{escape(value)}</dd>'
        f'<dd class="unit">{escape(note or unit)}</dd></div>'
        for (label, unit), value, note in zip(CELL_LABELS, values, notes, strict=True)
    )
    return f'<dl class="cells">{items}</dl>'


def _result(p: R.Primary) -> str:
    """The outcome sentence, the numbers behind it, and what the test covers."""
    left = (
        f"; {p.omitted_na} more left out, the score does not apply to them"
        if p.omitted_na
        else ""
    )
    both = f"; both failed in the same case: {p.both_failed}" if p.both_failed else ""
    missing = p.low is None and p.high is None
    # No-break spaces: a long interval wraps only before "to" ("−12.345" over "to +10.678"),
    # and the two failure counts never part.
    values = (
        _number(p.median_delta),
        _number(None) if missing else f"{_number(p.low)} to {_number(p.high)}",
        str(p.n),
        f"{p.ce_only_failed + p.both_failed} · {p.grid_only_failed + p.both_failed}",
    )
    notes = ("", "", CELL_LABELS[2][1] + left, CELL_LABELS[3][1] + both)
    reason = f'<p class="why">{escape(p.reason)}</p>' if p.reason else ""
    return (
        f'<p class="say outcome" role="status">{escape(SENTENCE[p.outcome])}</p>{reason}'
        + _cells(values, notes)
        + f'<p class="scope-line">{escape(claims.RESULT_SCOPE)}</p>'
    )


def _screen(view: R.ResultsView, demo: str) -> str:
    state = view.state
    if state is R.ResultsState.NO_RESULTS:
        seal = kit.stamp("open", "not sealed", "nothing recorded yet")
        body = (
            '<p class="say">No final result yet.</p>'
            '<p class="why">It appears here after one recorded attempt on cases the searches never saw, '
            "once the test rules and the controller settings are fixed.</p>"
        )
    elif state is R.ResultsState.INFRA_ONLY:
        seal = kit.stamp("open", "pending", "infrastructure only")
        body = (
            '<p class="say">Experiments pending.</p>'
            '<p class="why">This build shows the infrastructure only. No number from the protected data appears anywhere.</p>'
        )
    elif state is R.ResultsState.INVALID:
        seal = kit.stamp("bad", "seal broken", "attempt rejected")
        failed = next((c for c in (view.checks or ()) if c.status == "fail"), None)
        reason = claims.plain_reason(
            view.message, CHECK_LABELS[failed.name] if failed else None
        )
        body = (
            '<p class="say">The recorded attempt did not pass the checks.</p>'
            '<p class="why">No number from it is shown.</p>'
            + (f'<p class="verifier">{escape(reason)}</p>' if reason else "")
        )
    else:
        # the last part of the run's name: the short code that tells one run from another
        code = (view.run_id or "").rsplit("__", 1)[-1][-16:]
        seal = kit.stamp(
            "sealed", "sealed · file checks passed", f"run {code}" if code else "run"
        )
        p = R.primary(view.summary)
        if demo:
            # digit placeholders show the format; no number and no outcome is invented
            body = (
                '<p class="say outcome">One of four fixed sentences stands here.</p>'
                + _cells(("−#.###", "−#.### to +#.###", "##", "# · #"), ("",) * 4)
                + f'<p class="scope-line">{escape(claims.RESULT_SCOPE)}</p>'
            )
        elif (
            p is None
        ):  # the loader lets no such run through; said plainly all the same
            body = '<p class="say">The saved summary holds no main comparison. Nothing is shown.</p>'
        else:
            body = _result(p)
    if demo:
        seal += kit.tag(DEMO_TAG)
    # the source of what this screen shows: a design preview, a verified run, or nothing
    source = (
        " data-preview"
        if demo
        else " data-evidence"
        if state is R.ResultsState.EVIDENCE
        else ""
    )
    return (
        f'<div class="bezel fill"><div class="lcd res-lcd"{source}>'
        f'<div class="res-head">{seal}</div>{body}</div></div>'
    )


def _checks(view: R.ResultsView) -> str:
    checks = view.checks or tuple(R.Check(name, "not run") for name in R.CHECK_NAMES)
    rows = [(LAMP[c.status], CHECK_LABELS[c.name], c.status) for c in checks]
    passed = sum(c.status == "pass" for c in checks)
    ran = sum(c.status != "not run" for c in checks)
    # before anything has run, "passed: 0 of 8" would read as eight failures
    title = (
        f"File checks passed: {passed} of {len(checks)}"
        if ran
        else f"File checks run: 0 of {len(checks)}"
    )
    note = (
        "The checks run in this order; after a failure the rest do not run. "
        "A person also checks the change history, outside this page."
    )
    return (
        f'<div class="stack"><h2 class="legend">{title}</h2>'
        + kit.lamps(rows, "File checks on the final test")
        + f'<p class="note">{note}</p></div>'
    )


def _method() -> str:
    items = "".join(f"<li><span>{escape(text)}</span></li>" for text in METHOD)
    return (
        '<section class="method" aria-labelledby="method-title"><div class="method-text">'
        f'<h2 class="legend" id="method-title">How the test works</h2><ol>{items}</ol></div>'
        f"<figure>{art.splits()}</figure></section>"
    )


def render(view: R.ResultsView) -> None:
    demo = _demo()
    if demo:
        view = _demo_view(demo)
    page.head("results", LOOKING[view.state])
    with st.container(key="fm-res-top"):
        page.html(_screen(view, demo))
        with st.container(key="fm-res-side"):
            page.html(_checks(view))
    page.html(_method())
