"""Step 4 of the lab: check your own comparison (look 2: verdict and rules side by side).

Pick one of three made-up example files or upload a CSV. The judge's answer is on the
left; the three rules and the certificate of the checked file are on the right. The
file format and the judge's full findings sit behind "More detail".
"""

from __future__ import annotations

from html import escape

import streamlit as st

from dashboard.backend import lab, lab_check
from dashboard.ui import kit, page
from fusionmind_judge import check as judge

DEMO_KEY = "lab_check_demo"  # the lab_check.CheckDemo of this visit
LAST_KEY = "lab_check_last"  # the lab_check.Checked shown now
UPLOAD_KEY = "lab-check-file"


def _demo() -> lab_check.CheckDemo:
    demo = st.session_state.get(DEMO_KEY)
    if demo is None or demo.closed:
        demo = lab_check.CheckDemo()
        st.session_state[DEMO_KEY] = demo
    return demo


def _pick(key: str) -> None:
    st.session_state[LAST_KEY] = _demo().example(key)


def _uploaded() -> None:
    file = st.session_state.get(UPLOAD_KEY)
    if file is not None:
        st.session_state[LAST_KEY] = _demo().upload(file.name, file.getvalue())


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


def _answer(c: lab_check.Checked) -> str:
    """The left panel: what the judge says about the file.

    A caught file gets a red screen (``is-caught``); the theme picks pale or muted red.
    """
    screen = "lcd lab-lcd"
    if c.result is None:
        body = (
            '<div class="lab-verdict is-bad is-big" role="status">'
            f'<p class="lab-verdict-word">{kit.lamp("bad")}<span>Cannot check</span></p>'
            f'<p class="lab-verdict-why">{escape(c.error)}</p></div>'
        )
    elif c.result.fair:
        o = c.result.outcome
        body = (
            '<div class="lab-verdict is-fair is-big" role="status">'
            f'<p class="lab-verdict-word">{kit.lamp("on")}<span>Fair</span></p></div>'
            f'<p class="lab-check-answer">{escape(o.words)}</p>'
            f'<p class="lab-dim">{escape(lab_check.fair_terms(c.result))}</p>'
        )
    else:
        whys = "".join(
            f'<li class="lab-check-where">{escape(line)}</li>'
            for line in lab_check.where_lines(c.result)
        )
        body = (
            '<div class="lab-verdict is-bad is-big" role="status">'
            f'<p class="lab-verdict-word">{kit.lamp("bad")}<span>Caught</span></p></div>'
            f'<ul class="lab-check-list">{whys}</ul>'
        )
        screen += f" is-caught on-{page.current_theme()}"
    return (
        f'<div class="bezel fill"><div class="{screen}">'
        '<h2 class="lab-panel-title">The judge says</h2>'
        f'<p class="lab-check-file"><span class="tag">{escape(c.label)}</span> '
        f"{escape(c.name)}</p>{body}</div></div>"
    )


def _rules(c: lab_check.Checked) -> str:
    if c.result is None:
        rows = [("off", r.name, "not checked") for r in judge.RULES]
    else:
        rows = lab_check.rule_rows(c.result)
    seal = (
        kit.stamp("sealed", "Certificate", kit.short_hash(c.seal))
        if c.seal
        else kit.stamp("open", "No certificate", "----")
    )
    return (
        '<div class="lab-paper">'
        '<h2 class="lab-panel-title">The rules</h2>'
        f"{kit.lamps(rows, 'The rules the judge checks')}{seal}</div>"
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
    with st.container(key="lab-tabs", horizontal=True):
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
    with st.container(key="lab-pair"):
        page.html(_answer(c))
        with st.container(key="lab-check-side"):
            page.html(_rules(c))
            if c.seal:
                st.download_button(
                    "Download the certificate",
                    data=c.printable,
                    file_name=f"certificate-{c.name.removesuffix('.csv')}.html",
                    mime="text/html",
                    key="lab-check-download",
                    width="stretch",
                )
    page.html(_found(c) + FORMAT)
