"""Results: exactly one of four states, decided by backend.results.

No number is typed here. NO_RESULTS, INFRA_ONLY and INVALID show no readout at
all (one calm line says what will appear, and when); EVIDENCE shows numbers
taken from the verified run only.

``FM_DEMO_STATES=1`` (off by default, never set by the launcher) lets a
designer look at the other states with ``?demo=infra|invalid|evidence``. A demo
is stamped as a design preview and shows digit placeholders, never numbers.
"""

from __future__ import annotations

import os
from html import escape

import streamlit as st

from dashboard.backend import claims
from dashboard.backend import results as R
from dashboard.ui import art, kit, page

DEMO_ENV = "FM_DEMO_STATES"

# Plain words for the eight checks of the loader (same order as R.CHECK_NAMES).
CHECK_LABELS = dict(
    zip(
        R.CHECK_NAMES,
        (
            "Record is in the current format",
            "Test used the unseen data",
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
# The controllers of a verified run, by the names the bench uses (the summary carries the protocol's codes).
CONTROLLER_NAMES = {
    "legacy_ffp": claims.LEGACY,
    "B1": claims.CLASSIC,
    "B2": claims.GRID,
    "C": claims.CEM,
}
# The four readouts of a verified final test, in plain words (label, small print).
CELL_LABELS = (
    (
        "Typical difference in total error",
        "CEM minus grid; below zero means CEM did better",
    ),
    (
        "Likely range of that difference",
        "95% interval, from resampling the paired runs",
    ),
    ("Worst case", "largest paired difference"),
    ("Runs where CEM did worse", "out of all paired runs"),
)
METHOD = (
    (
        "Four controllers on one simplified model: a legacy controller, a classic formula, "
        "and two computer searches (grid and CEM)."
    ),
    (
        "Identical inputs: every controller gets the same model, target, disturbance "
        "and sensor noise. The inputs are fingerprinted."
    ),
    (
        "Score: total error over the whole run. Lower is better. "
        "Main comparison: CEM against grid."
    ),
    "Final test: one recorded attempt on runs the searches never saw, shown only after all eight checks pass.",
)
LOOKING = {
    R.ResultsState.NO_RESULTS: "where the result of the final test will appear. The final test has not been run yet.",
    R.ResultsState.INFRA_ONLY: "where the result of the final test will appear. The final test has not been run yet.",
    R.ResultsState.INVALID: "a recorded final test that failed a check. None of its numbers is shown.",
    R.ResultsState.EVIDENCE: "the result of the final test: one recorded attempt on runs the searches never saw, "
    "shown because every check passed.",
}


def _demo() -> str:
    if os.environ.get(DEMO_ENV) != "1":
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


def _cells(values: tuple[str, ...]) -> str:
    items = "".join(
        f'<div class="cell"><dt>{label}</dt><dd data-num>{escape(value)}</dd><dd class="unit">{unit}</dd></div>'
        for (label, unit), value in zip(CELL_LABELS, values, strict=True)
    )
    return f'<dl class="cells">{items}</dl>'


def _evidence_values(view: R.ResultsView) -> tuple[str, ...] | None:
    panel = R.evidence_panel(view)
    if panel is None:
        return None
    interval = (
        f"[{R.fmt_bound(panel.ci95[0])}, {R.fmt_bound(panel.ci95[1])}]"
        if panel.ci95
        else "N/A"
    )
    worst = R.fmt_bound(panel.worst_case) if panel.worst_case is not None else "N/A"
    # a true minus sign, as on the bench
    return tuple(
        text.replace("-", "\u2212")
        for text in (
            R.fmt_bound(panel.median_delta),
            interval,
            worst,
            f"{panel.failures} of {panel.n}",
        )
    )


def _medians(view: R.ResultsView) -> str:
    if view.summary is None:
        return ""
    rows = "".join(
        f"<tr><td>{escape(CONTROLLER_NAMES.get(str(m['controller']), str(m['controller'])))}</td>"
        f"<td data-num>{m['metrics']['iae']['lower_median']:.3f}</td>"
        f"<td data-num>{m['metrics']['iae']['n_failed']}</td></tr>"
        for m in R.medians(view.summary)
    )
    if not rows:
        return ""
    return (
        f'<table class="medians"><caption title="Protocol block {R.PRIMARY_BLOCK}">Per controller, over the runs of the main comparison</caption>'
        '<thead><tr><th scope="col">Controller</th><th scope="col">Total error, median</th>'
        f'<th scope="col">Failed runs</th></tr></thead><tbody>{rows}</tbody></table>'
    )


def _screen(view: R.ResultsView, demo: str) -> str:
    state = view.state
    body = ""
    if state is R.ResultsState.NO_RESULTS:
        seal = kit.stamp("open", "not sealed", "nothing recorded yet")
        say = "No final result yet."
        why = (
            "It appears here after one recorded attempt on runs the searches never saw, "
            "once the test rules and the controller settings are fixed."
        )
    elif state is R.ResultsState.INFRA_ONLY:
        seal = kit.stamp("open", "pending", "infrastructure only")
        say = "Experiments pending."
        why = "This build shows the infrastructure only. No number from the protected data appears anywhere."
    elif state is R.ResultsState.INVALID:
        seal = kit.stamp("bad", "seal broken", "attempt rejected")
        say = "The recorded attempt did not pass the checks."
        why = "No number from it is shown."
        failed = next((c for c in (view.checks or ()) if c.status == "fail"), None)
        reason = claims.plain_reason(
            view.message, CHECK_LABELS[failed.name] if failed else None
        )
        body = f'<p class="verifier">{escape(reason)}</p>' if reason else ""
    else:
        run_id = view.run_id or ""
        seal = kit.stamp(
            "sealed", "sealed · verified", f"run {run_id[-16:]}" if run_id else "run"
        )
        say = "One recorded final test, verified."
        why = "Main comparison: computer search (CEM) against computer search (grid)."
        values = _evidence_values(view)
        if demo:
            # digit placeholders show the format; no number is invented
            values = ("−#.###", "[−#.###, +#.###]", "+#.###", "# of ##")
        body = (_cells(values) if values else "") + _medians(view)
    if demo:
        seal += kit.tag("MOCK · design preview, not a result")
    # the source of what this screen shows: a design preview, a verified run, or nothing
    source = (
        " data-mock"
        if demo
        else " data-evidence"
        if state is R.ResultsState.EVIDENCE
        else ""
    )
    return (
        f'<div class="bezel fill"><div class="lcd res-lcd"{source}>'
        f'<div class="res-head">{seal}</div>'
        f'<p class="say">{say}</p><p class="why">{why}</p>{body}</div></div>'
    )


def _checks(view: R.ResultsView) -> str:
    checks = view.checks or tuple(R.Check(name, "not run") for name in R.CHECK_NAMES)
    rows = [(LAMP[c.status], CHECK_LABELS[c.name], c.status) for c in checks]
    passed = sum(c.status == "pass" for c in checks)
    ran = sum(c.status != "not run" for c in checks)
    # before anything has run, "passed: 0 of 8" would read as eight failures
    title = (
        f"Checks passed: {passed} of {len(checks)}"
        if ran
        else f"Checks run: 0 of {len(checks)}"
    )
    note = (
        "The checks run in this order and stop at the first failure. "
        "A person also checks the change history, outside this page."
    )
    return (
        f'<div class="stack"><h2 class="legend">{title}</h2>'
        + kit.lamps(rows, "Checks on the final test")
        + f'<p class="note">{note}</p></div>'
    )


def _method() -> str:
    items = "".join(f"<li><span>{escape(text)}</span></li>" for text in METHOD)
    return (
        '<section class="method" aria-labelledby="method-title"><div class="method-text">'
        f'<h2 class="legend" id="method-title">How the test works</h2><ol>{items}</ol></div>'
        f"<figure>{art.splits()}</figure></section>"
    )


def render() -> None:
    demo = _demo()
    view = _demo_view(demo) if demo else R.load_results()
    page.head("results", LOOKING[view.state])
    with st.container(key="fm-res-top"):
        page.html(_screen(view, demo))
        with st.container(key="fm-res-side"):
            page.html(_checks(view))
    page.html(_method())
