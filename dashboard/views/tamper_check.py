"""Try to cheat: the file check of the science owner's live-demo checklist, step by step.

One orange key takes a visitor through the checklist's steps, in its order
(``backend/tamper.Demonstration``):

1. "Check an unchanged copy": a fresh practice copy matches the reference;
2. "Add one newline to the episode file": a second copy, one newline at the
   end of its episode file, no longer matches; the screen names the file and
   says the checklist's sentence (``claims.CHECK_SAY``);
3. "Make the episode file unreadable", then 4. "Remove the episode file": the
   check cannot finish and says so;
5. "Restore the copy from the original": it matches again, and the temporary
   folder is deleted. Then "Start again".

The reference is the manifest saved with the practice run, copied once into the
temporary folder, apart from the copies; the screen shows its fingerprint at
every step. The saved run under ``results/`` is only read. Nothing here
compares controllers or shows a result. Everything from the practice run is on
the display, under one label (``claims.PRACTICE_TAG``); the scope of the check
is under it (``claims.CHECK_SCOPE``).
"""

from __future__ import annotations

from html import escape

import streamlit as st

from dashboard.backend import claims, tamper
from dashboard.backend import results as R
from dashboard.ui import art, kit, page

LOOKING = "copies of a saved practice run, each checked against the file fingerprints in a trusted manifest."
DEMO = "fm_cheat_demo"  # the tamper.Demonstration under way, if any
TROUBLE = "fm_cheat_trouble"  # set when a step could not be done
# The orange key: what the next press does.
KEY = {
    "unchanged": "Check an unchanged copy",
    "newline": "Add one newline to the episode file",
    "unreadable": "Make the episode file unreadable",
    "missing": "Remove the episode file",
    "restored": "Restore the copy from the original",
}
AGAIN = "Start again"
# The steps in the list beside the display.
STEP_NAMES = {
    "unchanged": "Unchanged copy",
    "newline": "One newline added",
    "unreadable": "Episode file unreadable",
    "missing": "Episode file missing",
    "restored": "Copy restored",
}
PLAIN = {"episodes.csv": "the episode file", "summary.json": "the summary"}
CANNOT = {"unreadable": "cannot be read", "missing": "is missing"}
STOPPED = "The check stops with this error. It does not report a match."


def _demo() -> tamper.Demonstration | None:
    return st.session_state.get(DEMO)


def _advance() -> None:
    """The orange key: the next step, or back to the start after the last one."""
    ss = st.session_state
    ss.pop(TROUBLE, None)
    demo = _demo()
    if demo is not None and demo.complete:
        demo.close()
        ss.pop(DEMO)
        return
    if demo is None:
        demo = ss[DEMO] = tamper.Demonstration()
    try:
        demo.next_step()
    except (
        OSError,
        RuntimeError,
    ):  # the temporary folder went missing between two steps
        demo.close()
        ss.pop(DEMO, None)
        ss[TROUBLE] = True


def _num(text: str) -> str:
    return f"<span data-num>{escape(text)}</span>"


def _facts(rows: list[tuple[str, str]]) -> str:
    items = "".join(f"<div><dt>{name}</dt><dd>{text}</dd></div>" for name, text in rows)
    return f'<dl class="facts">{items}</dl>'


def _head() -> str:
    """The label of everything this display shows from the practice run."""
    return f'<div class="tam-head">{kit.tag(claims.PRACTICE_TAG)}</div>'


def _drawing(
    label: str, found: dict[str, str], reference: str, edited: bool = False
) -> str:
    """The drawing twice: beside the reference, and stacked (a phone shows that one)."""
    return art.file_check(label, found, reference, edited) + art.file_check(
        label, found, reference, edited, stacked=True
    )


def _start(trouble: bool) -> tuple[str, str, bool]:
    """Nothing checked yet: the reference and the plan. Returns (text, drawing, ready)."""
    saved = tamper.committed_run()
    intact = tamper.verify(saved)
    reference = kit.short_hash(tamper.sha256_file(saved / "manifest.json"))
    history = {
        True: "the same as in the project's history",
        False: "not the same as in the project's history",
        None: "not compared with the project's history",
    }[tamper.committed_run_is_clean(saved)]
    if trouble:
        say = "That step could not be done: the temporary folder was gone. Start again."
    elif intact.ok:
        say = "Copies of the practice run are checked against this reference, one step at a time."
    else:
        say = "The saved practice run does not pass its own file check, so there is nothing to show."
    facts = _facts(
        [
            (
                "Reference",
                f"manifest.json {_num(reference)}, saved with a {claims.PRACTICE_RUN}; {history}",
            ),
            (
                "Listed files",
                "episodes.csv, the episode file, and summary.json, the summary",
            ),
            (
                "Copies",
                "made in a temporary folder, deleted after the last step. The saved run is only read.",
            ),
        ]
    )
    text = (
        f'{_head()}<p class="say" role="status">{say}</p>'
        f'<p class="why">{escape(claims.CHECKER)}</p>{facts}'
    )
    return text, _drawing("saved practice run", {}, reference), intact.ok


def _first_unread(out: tamper.StepOutcome) -> tamper.FileState | None:
    return next((f for f in out.files if f.state in CANNOT), None)


def _what_was_done(out: tamper.StepOutcome) -> tuple[str, str]:
    """The first row of the facts: the copy that was checked and what was done to it."""
    copy = "practice copy 1" if out.copy == "copy-1" else "practice copy 2"
    episode = out.file(tamper.EPISODE_FILE)
    if out.step == "newline" and episode is not None and episode.sha256:
        recorded = _num(kit.short_hash(episode.recorded))
        found = _num(kit.short_hash(episode.sha256))
        return (
            "Episode file",
            f"in {copy}, one newline added at the end. Fingerprint recorded {recorded}, found {found}.",
        )
    if out.step == "unreadable":
        how = (
            "read permission removed"
            if out.how == "permission"
            else "a folder put in its place"
        )
        return "Episode file", f"in {copy}, made unreadable: {how}."
    if out.step == "missing":
        return "Episode file", f"removed from {copy}."
    if out.step == "restored":
        return (
            "Checked",
            f"{copy}, restored from the original: both files copied again from the saved run.",
        )
    return (
        "Checked",
        f"{copy}, a fresh copy of the saved files: episodes.csv and summary.json.",
    )


def _after(out: tamper.StepOutcome) -> tuple[str, str]:
    """One step done: what the check answered, in words and in the drawing."""
    title = why = ""
    unread = _first_unread(out)
    if out.problem:
        what = (
            "is not the manifest of a practice run"
            if "practice" in out.problem
            else "cannot be used"
        )
        say, why = (
            f"Verification could not finish: the reference manifest {what}.",
            STOPPED,
        )
    elif unread is not None:
        say = f"Verification could not finish: {PLAIN.get(unread.name, unread.name)} {CANNOT[unread.state]}."
        why = STOPPED
    elif out.matches:
        say = {
            "unchanged": claims.COPY_MATCHES,
            "restored": "Restored practice copy: matches the reference.",
        }.get(out.step, "Practice copy: matches the reference.")
    else:
        title = f'<h2 class="tam-title">{claims.CHANGE_DETECTED}</h2>'
        wrong = [f for f in out.files if f.state == "mismatch"]
        say = (
            claims.COPY_MISMATCH
            if wrong[0].name == tamper.EPISODE_FILE
            else f"Edited practice copy: {PLAIN.get(wrong[0].name, wrong[0].name)} fingerprint mismatch."
        )
        why = claims.CHECK_SAY
    reference = kit.short_hash(out.reference_sha256)
    rows = [
        _what_was_done(out),
        (
            "Reference",
            f"manifest.json {_num(reference)}, "
            + (
                "kept apart, unchanged"
                if out.reference_unchanged
                else "changed: start again"
            ),
        ),
    ]
    if out.step == tamper.STEPS[-1] or not out.saved_unchanged:
        rows.append(
            (
                "Saved files",
                (
                    "only read, unchanged."
                    if out.saved_unchanged
                    else "changed: check them before going on."
                )
                + (" The temporary folder is deleted." if out.folder_deleted else ""),
            )
        )
    text = (
        f"{title}{_head()}"
        f'<p class="say" role="status">{escape(say)}</p>'
        + (f'<p class="why">{escape(why)}</p>' if why else "")
        + _facts(rows)
    )
    label = "practice copy 1" if out.copy == "copy-1" else "practice copy 2"
    found = {f.name: f.state for f in out.files}
    return text, _drawing(label, found, reference, out.step == "newline")


def _screen(text: str, drawing: str) -> str:
    return (
        '<div class="bezel fill"><div class="lcd tam-lcd" data-practice>'
        f'<div class="tam-text">{text}</div>'
        f'<figure class="tam-art">{drawing}</figure></div></div>'
    )


def _steps(demo: tamper.Demonstration | None) -> str:
    """The steps beside the display, each with what the check answered once it is done."""
    done = {out.step: out for out in demo.done} if demo else {}
    rows = []
    for step in tamper.STEPS:
        out = done.get(step)
        if out is None:
            rows.append(("off", STEP_NAMES[step], ""))
        elif out.matches:
            rows.append(("on", STEP_NAMES[step], "matches"))
        elif out.finished:
            rows.append(("bad", STEP_NAMES[step], "mismatch"))
        else:
            rows.append(("bad", STEP_NAMES[step], "could not finish"))
    return '<h2 class="legend">The check, step by step</h2>' + kit.lamps(
        rows, "The check, step by step"
    )


def render(
    view: R.ResultsView,
) -> None:  # every screen takes the loader's view; this one needs nothing from it
    demo = _demo()
    last = demo.done[-1] if demo is not None and demo.done else None
    ready = True
    if last is None:
        text, drawing, ready = _start(bool(st.session_state.get(TROUBLE)))
    else:
        text, drawing = _after(last)
    if demo is not None and demo.complete:
        label = AGAIN
    else:
        label = KEY[tamper.STEPS[len(demo.done) if demo is not None else 0]]
    page.head("tamper", LOOKING)
    with st.container(key="fm-tam-top"):
        page.html(_screen(text, drawing))
        with st.container(key="fm-tam-side"):
            page.html(_steps(demo))
            st.button(
                label,
                key="cheat-check",
                width="stretch",
                disabled=not ready,
                on_click=_advance,
            )
    page.html(f'<p class="foot-note">{escape(claims.CHECK_SCOPE)}</p>')
