"""The lab: three steps, one question each, one main key, one large answer.

Steps (backend/lab.py): "Rig it", "The judge", "Certificate", and "Check your own"
(views/lab_check.py). The first step has
three looks (``?look=1|2|3``); look 2 is the default (chosen by Yelzhan,
``DEFAULT_LOOK`` in lab_app.py). Looks 1 and 3 redraw the first step only.

Everything a visitor reads here is in plain words. Details sit behind
"More detail" disclosures.
"""

from __future__ import annotations

from html import escape

import streamlit as st

from dashboard.backend import lab
from dashboard.ui import kit, page

LOOKS = ("1", "2", "3")
CHEAT_KEY = "lab_cheat"
CERT_KEY = "lab_cert"  # the lab.CertDemo under way, if any
DEFAULT_CHEAT = "budget"


# ---- state ------------------------------------------------------------------------


def current_cheat() -> str:
    key = st.session_state.get(CHEAT_KEY, DEFAULT_CHEAT)
    return key if key in lab.cheats.CHEAT else DEFAULT_CHEAT


def choose_cheat(key: str) -> None:
    st.session_state[CHEAT_KEY] = key


def knob_key(cheat: str) -> str:
    return f"lab_knob_{cheat}"


def knob_value(cheat: str) -> int:
    *_, start = lab.knob_range(cheat)
    value = st.session_state.get(knob_key(cheat), start)
    return int(value)


def current_trial():
    cheat = current_cheat()
    return lab.trial(cheat, knob_value(cheat))


# ---- small pieces ------------------------------------------------------------------


def _notice() -> str:
    return (
        '<div class="lab-notice" role="note">'
        f"{kit.tag(lab.DEMO_LABEL)}"
        f'<p class="lab-notice-text">{escape(lab.DEMO_NOTICE)}</p></div>'
    )


def _num(value: float) -> str:
    return f"<span data-num>{value:.2f}</span>"


def _readout(claim) -> str:
    return (
        '<dl class="lab-readout">'
        f"<div><dt>Method A error</dt><dd>{_num(claim.error_a)}</dd></div>"
        f"<div><dt>Method B error</dt><dd>{_num(claim.error_b)}</dd></div>"
        "</dl>"
    )


def _verdict_block(t, big: bool = True) -> str:
    cls = "lab-verdict is-bad" if t.caught else "lab-verdict is-fair"
    word = "Caught" if t.caught else "Fair"
    lamp = kit.lamp("bad" if t.caught else "on")
    size = " is-big" if big else ""
    reasons = (
        " ".join(escape(b.why) for b in t.broken) if t.caught else "Every rule holds."
    )
    return (
        f'<div class="{cls}{size}" role="status">'
        f'<p class="lab-verdict-word">{lamp}<span>{word}</span></p>'
        f'<p class="lab-verdict-why">{reasons}</p></div>'
    )


def _details(summary: str, body: str) -> str:
    return (
        f'<details class="adv lab-more"><summary>{escape(summary)}</summary>'
        f'<div class="lab-more-body">{body}</div></details>'
    )


def _protocol_details(v) -> str:
    low, high = v.interval
    return _details(
        "More detail: how the judge decides",
        "<p>The judge runs both methods again by its rules and compares them case by case "
        f"on {v.cases} new cases. Mean error: Method A {_num(v.claim.error_a)}, "
        f"Method B {_num(v.claim.error_b)}. It looks at the middle of the case-by-case differences "
        f"(Method A minus Method B): {_num(v.median_gap)}, likely between "
        f"{_num(low)} and {_num(high)}. A difference smaller than {v.margin:g} "
        "is too small to matter in this made-up world.</p>"
        "<p>It has four possible answers: Method A has lower error, Method B has lower "
        "error, no practical difference, or unclear. The rule is the project's own "
        "decision rule, used here on made-up data.</p>",
    )


# ---- step 1, look 1: the instrument, one step at a time -------------------------------


def _cheat_keys(prefix: str) -> None:
    active = current_cheat()
    for c in lab.cheats.CHEATS:
        st.button(
            c.title,
            key=f"{prefix}-{c.key}",
            type="primary" if c.key == active else "secondary",
            on_click=choose_cheat,
            args=(c.key,),
            width="stretch",
        )


def _knob(cheat: str, prefix: str = "") -> None:
    low, high, start = lab.knob_range(cheat)
    c = lab.cheat(cheat)
    key = knob_key(cheat)
    if key not in st.session_state:
        st.session_state[key] = start
    if cheat == "peek":
        st.toggle(c.knob, key=key)
    else:
        st.slider(c.knob, min_value=low, max_value=high, key=key)


def _go(step: str) -> None:
    st.session_state["lab_step"] = step
    st.query_params["step"] = step


def _rig_look1() -> None:
    t = current_trial()
    c = lab.cheat(current_cheat())
    screen = (
        '<div class="bezel fill"><div class="lcd lab-lcd">'
        f'<p class="lab-q">{escape(c.question)}</p>'
        f'<p class="lab-say">{escape(lab.claim_sentence(t.claim))}</p>'
        f"{_readout(t.claim)}"
        f'<p class="lab-dim">{escape(lab.SAME_SEARCH)}</p>'
        "</div></div>"
    )
    with st.container(key="lab-top"):
        page.html(screen)
        with st.container(key="lab-side"):
            page.html('<h2 class="legend">Choose a way to cheat</h2>')
            _cheat_keys("lab-cheat")
            _knob(current_cheat())
            st.button(
                "Ask the judge",
                key="lab-go",
                width="stretch",
                on_click=_go,
                args=("judge",),
            )


# ---- step 1, look 2: claim and judge side by side --------------------------------------


def _rig_look2() -> None:
    """Pick a cheat, turn its one knob, and see the claim and the judge side by side."""
    t = current_trial()
    with st.container(key="lab-tabs", horizontal=True):
        _cheat_keys("lab-cheat")
    with st.container(key="lab-knob-row"):
        _knob(current_cheat())
    left = (
        '<div class="bezel fill"><div class="lcd lab-lcd">'
        '<h2 class="lab-panel-title">The cheater says</h2>'
        f'<p class="lab-say">{escape(lab.claim_sentence(t.claim))}</p>'
        f"{_readout(t.claim)}</div></div>"
    )
    right = (
        '<div class="lab-paper">'
        '<h2 class="lab-panel-title">The judge says</h2>'
        f"{_verdict_block(t)}"
        f"{kit.lamps(lab.rule_rows(t), 'The rules the judge checks')}</div>"
    )
    with st.container(key="lab-pair"):
        page.html(left)
        page.html(right)
    with st.container(key="lab-next"):
        st.button(
            "See the fair re-run",
            key="lab-go",
            width="stretch",
            on_click=_go,
            args=("judge",),
        )


# ---- step 1, look 3: three cards on paper -----------------------------------------------


def _rig_look3() -> None:
    page.html(
        f'<p class="lab-headline">{escape(lab.QUESTIONS["rig"])}</p>'
        f'<p class="lab-sub">{escape(lab.SAME_SEARCH)}</p>'
    )
    with st.container(key="lab-cards", horizontal=True):
        for c in lab.cheats.CHEATS:
            with st.container(key=f"lab-card-{c.key}"):
                t = lab.trial(c.key, knob_value(c.key))
                page.html(
                    f'<h2 class="lab-card-title">{escape(c.title)}</h2>'
                    f'<p class="lab-card-claim">{escape(lab.claim_sentence(t.claim))}</p>'
                )
                _knob(c.key)
                page.html(_verdict_block(t, big=False))


RIG = {"1": _rig_look1, "2": _rig_look2, "3": _rig_look3}


# ---- step 2: the judge -----------------------------------------------------------------


def _judge() -> None:
    """The judge's own run by its rules: one large answer."""
    t = current_trial()
    v = t.verdict
    yours = (
        f"Your comparison: caught. {' '.join(b.why for b in t.broken)}"
        if t.caught
        else "Your comparison: fair."
    )
    screen = (
        '<div class="bezel fill"><div class="lcd lab-lcd">'
        '<h2 class="lab-panel-title">Fair re-run</h2>'
        f'<p class="lab-big">{escape(v.words)}</p>'
        f'<p class="lab-dim">{escape(lab.fair_terms(v))}</p>'
        "</div></div>"
    )
    with st.container(key="lab-top"):
        page.html(screen)
        with st.container(key="lab-side"):
            page.html(
                f'<p class="lab-yours{" is-bad" if t.caught else ""}">{escape(yours)}</p>'
                '<h2 class="legend">The judge\'s rules</h2>'
                + kit.lamps(
                    [("on", r.name, "kept") for r in lab.cheats.RULES],
                    "The judge's rules",
                )
            )
            st.button(
                "Next: the certificate",
                key="lab-go",
                width="stretch",
                on_click=_go,
                args=("cert",),
            )
            st.button(
                "Back to the cheat",
                key="lab-back",
                width="stretch",
                on_click=_go,
                args=("rig",),
            )
    page.html(_protocol_details(v))


# ---- step 3: the certificate -------------------------------------------------------------


def _demo() -> lab.CertDemo | None:
    return st.session_state.get(CERT_KEY)


def _make(method: str) -> None:
    old = _demo()
    if old is not None:
        old.close()
    st.session_state[CERT_KEY] = lab.CertDemo(method)


def _toggle_byte() -> None:
    demo = _demo()
    if demo is None:
        return
    if demo.changed:
        demo.restore()
    else:
        demo.change_one_byte()


def _cert_rows(state: lab.CertState) -> list[tuple[str, str, str]]:
    words = {
        "ok": ("on", "matches"),
        "changed": ("bad", "changed"),
        "missing": ("bad", "missing"),
        "added": ("bad", "not listed"),
    }
    rows = []
    for f in state.check.files:
        kind, status = words[f.state]
        rows.append((kind, escape(f.name), status))
    return rows


def _cert_details(state: lab.CertState) -> str:
    c = state.body["conditions"]
    env = c["environment"]
    items = [
        ("Method", lab.TUNER_NAMES[state.method]),
        ("Cases", f"{c['practice_cases']} practice cases"),
        ("Budget", f"{c['budget_candidates']} tries"),
        ("Seed", str(c["seed"])),
        ("Verification policy", c["verification_policy"]),
        (
            "Computer",
            (
                f"Python {env['python']}, {env['os_family']}, {env['cpu_architecture']}; "
                f"fingerprint {kit.short_hash(env['fingerprint_sha256'])}"
            ),
        ),
        ("Code version", c["code_commit"][:12]),
        ("All files together", kit.short_hash(state.body["files_sha256"])),
        ("Seal", state.seal),
    ]
    rows = "".join(
        f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in items
    )
    return _details(
        "More detail: what the certificate records",
        f'<dl class="facts">{rows}</dl>'
        "<p>To check it on any computer: python -m fusionmind_judge verify FOLDER "
        "--expect SEAL</p>",
    )


def _cert() -> None:
    demo = _demo()
    with st.container(key="lab-top"):
        if demo is None:
            screen = (
                '<div class="bezel fill"><div class="lcd lab-lcd">'
                f'<p class="lab-q">{escape(lab.QUESTIONS["cert"])}</p>'
                '<p class="lab-say">Pick a method on the right. Its run gets '
                "a fingerprint for every file and one seal.</p>"
                f'<p class="stamp is-open"><span>No certificate yet</span>'
                '<span class="stamp-hash">----</span></p>'
                "</div></div>"
            )
        else:
            state = demo.state()
            label = escape(state.body["label"])
            if state.check.ok:
                say = "Every file matches the certificate."
                stamp = kit.stamp("sealed", "Seal matches", kit.short_hash(state.seal))
            else:
                wrong = [f.name for f in state.check.wrong()]
                say = (
                    f"Change detected in {', '.join(wrong)}."
                    if wrong and state.check.seal_ok
                    else " ".join(state.check.lines())
                )
                stamp = kit.stamp("bad", "Check failed", kit.short_hash(state.seal))
            screen = (
                '<div class="bezel fill"><div class="lcd lab-lcd">'
                f'<div class="lab-cert-head">{stamp}<span class="tag">{label}</span></div>'
                f'<p class="lab-say" role="status">{escape(say)}</p>'
                f"{kit.lamps(_cert_rows(state), 'Files of the run')}"
                "</div></div>"
            )
        page.html(screen)
        with st.container(key="lab-side"):
            page.html('<h2 class="legend">Pick a method</h2>')
            for name, words in lab.TUNERS:
                st.button(
                    words,
                    key=f"lab-make-{name}",
                    width="stretch",
                    type="primary"
                    if demo is not None and demo.method == name
                    else "secondary",
                    on_click=_make,
                    args=(name,),
                )
            if demo is not None:
                page.html('<h2 class="legend">Now try to cheat</h2>')
                st.button(
                    "Undo the change" if demo.changed else "Change one byte",
                    key="lab-go",
                    width="stretch",
                    on_click=_toggle_byte,
                )
                st.download_button(
                    "Download the certificate",
                    data=demo.printable(),
                    file_name=f"certificate-{demo.method}.html",
                    mime="text/html",
                    key="lab-download",
                    width="stretch",
                )
    if demo is not None:
        page.html(_cert_details(demo.state()))


# ---- the screen ---------------------------------------------------------------------------


def render(step: str, look: str) -> None:
    page.html(
        kit.head(lab.STEP_LABELS[step], lab.LOOKING[step]).replace(
            '<div class="head">', '<div class="head lab-head">', 1
        )
    )
    if step == "check":  # step 4 lives in views/lab_check.py
        from dashboard.views import lab_check

        lab_check.render()
        return
    if step != "cert":
        page.html(_notice())
    if step == "rig":
        if look in ("1", "2"):
            page.html(f'<p class="lab-headline">{escape(lab.QUESTIONS["rig"])}</p>')
        RIG.get(look, _rig_look2)()
    elif step == "judge":
        page.html(f'<p class="lab-headline">{escape(lab.QUESTIONS["judge"])}</p>')
        _judge()
    else:
        page.html(f'<p class="lab-headline">{escape(lab.QUESTIONS["cert"])}</p>')
        _cert()
