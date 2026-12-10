"""Step 4 of the lab: check your own comparison, answered as a certificate.

Pick one of three made-up example files or upload a CSV (the rail on the left). The judge's
answer is a sheet: the three rules, the reason, the error per case of the file, the seal,
and the verdict stamped on it. The file format and the judge's full findings sit behind
"More detail".
"""

from __future__ import annotations

from html import escape

import streamlit as st

from dashboard.backend import lab, lab_check
from dashboard.ui import kit, page
from dashboard.views import lab_sheet
from fusionmind_judge import check as judge

DEMO_KEY = "lab_check_demo"  # the lab_check.CheckDemo of this visit
LAST_KEY = "lab_check_last"  # the lab_check.Checked shown now
UPLOAD_KEY = "lab-check-file"
TEXT_KEY = "lab_check_text"  # text of the last upload, for the drawing on the sheet
RUN_KEY = "lab_check_run"  # counts the checks of this visit: the sheet's opening sequence replays on each


def _demo() -> lab_check.CheckDemo:
    demo = st.session_state.get(DEMO_KEY)
    if demo is None or demo.closed:
        demo = lab_check.CheckDemo()
        st.session_state[DEMO_KEY] = demo
    return demo


def _new_run() -> None:
    st.session_state[RUN_KEY] = st.session_state.get(RUN_KEY, 0) + 1


def _pick(key: str) -> None:
    st.session_state[LAST_KEY] = _demo().example(key)
    _new_run()


def _uploaded() -> None:
    file = st.session_state.get(UPLOAD_KEY)
    if file is not None:
        data = file.getvalue()
        st.session_state[LAST_KEY] = _demo().upload(file.name, data)
        st.session_state[TEXT_KEY] = data.decode("utf-8", errors="replace")
        _new_run()


def _current() -> lab_check.Checked:
    last = st.session_state.get(LAST_KEY)
    if last is None:
        last = _demo().example(lab_check.DEFAULT_EXAMPLE)
        st.session_state[LAST_KEY] = last
    return last


def _num(value) -> str:
    if isinstance(value, str):
        return escape(value)
    return f"<span data-num>{value:+.3f}</span>"


def _text(c: lab_check.Checked) -> str:
    """The checked file's text: an example from disk, an upload from this visit."""
    if c.source in lab_check.EXAMPLE_FILES:
        return lab_check.example_path(c.source).read_text(encoding="utf-8")
    return st.session_state.get(TEXT_KEY, "")


def _exhibit(c: lab_check.Checked, stamp: str) -> str:
    """The error per case of the file; for a fair file, where the difference lies.

    The verdict's stamp lands on the drawing; without a drawing it stands on the sheet.
    """
    data = lab_sheet.strips(_text(c), c.result)
    if not data:
        return stamp
    o = c.result.outcome
    diff = lab_sheet.diff_svg(o, *c.result.methods) if c.result.fair and o else ""
    note = (
        "Error per case, lower is better. Red dots are cases the method was tuned on."
        if any(bad for pts in data.values() for _, bad in pts)
        else "Error per case, lower is better. A tick marks the middle case."
    )
    return f'<figure class="sh-exhibit">{lab_sheet.strip_svg(data)}{diff}<figcaption>{note}</figcaption>{stamp}</figure>'


def _sheet(c: lab_check.Checked) -> str:
    """The judge's answer as a certificate: rules, reason, drawing, seal and the stamp."""
    if c.result is None:
        word, kind = "Cannot check", "bad"
        rows = [("off", r.name, "not checked") for r in judge.RULES]
        why = escape(c.error)
    elif c.result.fair:
        word, kind = "Fair", "fair"
        rows = lab_check.rule_rows(c.result)
        terms = lab_check.fair_terms(c.result)
        why = escape(c.result.outcome.words) + (
            f'<span class="sh-terms">{escape(terms)}</span>' if terms else ""
        )
    else:
        word, kind = "Caught", "bad"
        rows = lab_check.rule_rows(c.result)
        why = "<br>".join(escape(line) for line in lab_check.where_lines(c.result))
    methods = (
        f'<span class="sh-methods">{escape(c.result.methods[0])} against {escape(c.result.methods[1])}</span>'
        if c.result
        else ""
    )
    foot = (
        '<div class="sh-foot">'
        f"{lab_sheet.print_svg(c.seal)}"
        f'<dl class="sh-facts"><div><dt>Seal</dt><dd class="sh-hash">{c.seal[:32]}<br>{c.seal[32:]}</dd></div></dl>'
        f"{lab_sheet.seal_svg(c.seal, word)}</div>"
        if c.seal
        else ""
    )
    stamp = f'<p class="sh-stamp is-{kind}" role="status">{escape(word)}</p>'
    return (
        f'<article class="sh-sheet is-{kind} is-run-{st.session_state.get(RUN_KEY, 0) % 2}">'
        '<div class="sh-guilloche" aria-hidden="true"></div>'
        '<div class="sh-head"><p class="sh-kicker">FusionMind judge</p>'
        '<h2 class="sh-title">Certificate of comparison</h2>'
        f'<p class="sh-file">{escape(c.name)}{methods}</p>{kit.tag(c.label)}</div>'
        f"{kit.lamps(rows, 'The rules the judge checks')}"
        f'<p class="sh-why">{why}</p>'
        f"{_exhibit(c, stamp) if c.result else stamp}{foot}"
        "</article>"
    )


def _found(c: lab_check.Checked) -> str:
    r = c.result
    if r is None:
        return ""
    items = []
    for rule in r.rules:
        lines = [
            f"{escape(f.why)}" + (f" ({escape(f.lines)})" if f.lines else "")
            for f in rule.findings
        ]
        if rule.not_checked:
            lines.append(f"Not checked: {escape(rule.not_checked)}")
        text = "<br>".join(lines) or "Holds."
        items.append(f"<div><dt>{escape(rule.name)}</dt><dd>{text}</dd></div>")
    runs = "; ".join(
        f"{escape(run.method)}: run {escape(run.run_id)}, seed {escape(', '.join(s or '—' for s in run.seeds))}, "
        f"{escape('/'.join(map(str, run.budgets)))} tries, {run.tune_rows} tuning cases, {run.check_rows} check cases"
        for run in r.runs
    )
    items.append(f"<div><dt>Runs</dt><dd>{runs}</dd></div>")
    o = r.outcome
    if o is not None:
        low, high = o.interval
        a, b = r.methods
        items.append(
            "<div><dt>Answer</dt><dd>"
            f"Middle of the case-by-case differences ({escape(a)} minus {escape(b)}): {_num(o.median)}, "
            f"likely between {_num(low)} and {_num(high)}. A difference smaller than {o.margin:g} "
            f"counts as too small to matter. Failed cases: only {escape(a)} {o.a_only_failed}, "
            f"only {escape(b)} {o.b_only_failed}, both {o.both_failed}.</dd></div>"
        )
    items.append(f"<div><dt>Seal</dt><dd>{escape(c.seal)}</dd></div>")
    return (
        '<details class="adv"><summary>More detail: what the judge found</summary>'
        f'<div class="lab-more-body"><dl class="facts">{"".join(items)}</dl></div></details>'
    )


FORMAT = (
    '<details class="adv"><summary>More detail: the file format</summary>'
    '<div class="lab-more-body">'
    "<p>One row per case of each run. Columns: method, run_id, seed, budget_used, split, "
    "case_id, error.</p>"
    "<p>split is tune (the method was tuned on the case) or check (the case scores the "
    "comparison). error is the per-case error, lower is better; empty means the case "
    "failed. Two methods per file. Full description: docs/CHECK-YOUR-OWN.md.</p>"
    "<p>To check a file on any computer: python -m fusionmind_judge check FILE.csv</p>"
    "</div></details>"
)


def render() -> None:
    page.html(f'<p class="lab-headline">{escape(lab.QUESTIONS["check"])}</p>')
    c = _current()
    with st.container(key="lab-desk"):
        with st.container(key="lab-rail"):
            with st.container(key="lab-tabs"):
                for key, title, _ in lab_check.EXAMPLES:
                    st.button(
                        title,
                        key=f"lab-ex-{key}",
                        type="primary" if c.source == key else "secondary",
                        on_click=_pick,
                        args=(key,),
                        width="stretch",
                    )
            with st.container(key="lab-upload-row"):
                st.file_uploader(
                    "Or upload your own CSV",
                    type=["csv"],
                    key=UPLOAD_KEY,
                    on_change=_uploaded,
                )
            if c.seal:
                st.download_button(
                    "Download the certificate",
                    data=c.printable,
                    file_name=f"certificate-{c.name.removesuffix('.csv')}.html",
                    mime="text/html",
                    key="lab-check-download",
                    width="stretch",
                )
        page.html(_sheet(c))
    page.html(_found(c) + FORMAT)
