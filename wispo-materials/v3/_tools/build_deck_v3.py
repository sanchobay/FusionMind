"""Build the FusionMind WISPO deck, version 3 (10 slides, 16:9, editable).

Version 3 keeps the drawing helpers of version 1 (deck_v1_lib.py), slides 3 and 5 of
version 1 and slides 4 and 7 of version 2 (build_deck_v2.py). New or changed:
- slide 1 carries the contribution line under the registered title and its subtitle;
- slide 2 states the problem: four unfair ways to win a tuning comparison;
- slide 8 is the 30-second "try to cheat" moment (a drawing, no data);
- slides 1, 6, 9 and 10 depend on the result of the final test: with no result they
  say "pending", with a result slide 9 shows the outcome sentence and its numbers.

Usage:
    python build_deck_v3.py --fonts <font folder> --state <state> --out <deck.pptx>
                            --text-dir <folder> [--speech <Speech-3min.md>]
                            [--accept-stated-outcome] [--no-exploratory]
    <state>: pending | preview:<outcome> | the path of result-slots/RESULT.toml
Writes the deck, <text-dir>/slide-text.md and <text-dir>/word-counts.md.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from pptx import Presentation

import build_deck_v2 as v2
import deck_v1_lib as d
import kit
from deck_v1_lib import (
    BEZEL, EDGE, INK, INK2, KEY, LCD_DIM, LCD_GRAT, LCD_INK, MONO, MONO_M, RUN, RUN_EDGE,
    SANS, SANS_M, SANS_SB, X0, X1,
    box, keycap, lamp, lcd, new_slide, oval, px, seg, text_width, txt,
)

# ---------------------------------------------------------------- team and slots (edit here)
TEAM = ("Sanzhar Kuralbay", "Yelzhan Turatbek", "[name]", "[name]")
DATE_SLOT = "[date from Sanzhar]"
SLOTS = ("[name]", "[school, city]", DATE_SLOT, *kit.PLACEHOLDERS)

# The contribution line of v3/REFRAME.md, broken for the slide.
CONTRIBUTION = (
    "A fair, checkable comparison of two ways\n"
    "to tune a controller, built to catch\n"
    "cherry-picked results and edited files."
)
# Outcome sentences of kit.OUTCOME_SENTENCES, broken for the slide.
RESULT_TITLES = {
    "ce-better": "Cross-entropy search gave lower tracking error\nthan the equal-budget grid search.",
    "grid-better": "The equal-budget grid search gave lower\ntracking error than cross-entropy search.",
    "no-difference": "No practical difference in tracking error\nbetween the two searches.",
    "unclear": "The test does not settle the question.",
}
EXPLORATORY_LABEL = "exploratory · dev split · not evidence"
FOOTER_PENDING = "FusionMind · research prototype · experiments pending"
FOOTER_RESULT = "FusionMind · research prototype · no fusion or plasma simulation"


def fit(text: str, font: str, size: float, width: float, smallest: float = 20) -> float:
    """The largest size, not above `size`, at which one line of text fits the width."""
    while size > smallest and text_width(text, font, size) > width * 0.96:
        size -= 2
    return size


def slide_1(prs, state: kit.State):
    s = new_slide(
        prs, 1, None, "\n".join(d.TITLE_LINES), title_size=40,
        title_box=(X0, 130, X1 - X0, 284), title_line=0.96, footer=False,
    )
    txt(s, X0, 78, 1400, 40, f"WISPO 2026 · team {d.TEAM_CODE}", MONO_M, 15, INK2, anchor="m", name="event and team code", role="label")
    txt(s, X0, 416, X1 - X0, 56, d.SUBTITLE, SANS, 24, INK, anchor="m", name="subtitle")

    py, ph = 494, 446
    lcd(s, X0, py, X1 - X0, ph, "contribution and status panel")
    txt(s, X0 + 44, py + 20, 600, 36, "what we built", MONO, 15, LCD_DIM, anchor="m", role="label")
    txt(s, X0 + 44, py + 64, X1 - X0 - 88, 232, CONTRIBUTION, SANS_SB, 32, LCD_INK, line=0.98, name="contribution line")
    seg(s, X0 + 44, py + 304, X1 - 44, py + 304, LCD_GRAT, 2)

    # status line: the pending item is the single orange mark
    if state.has_result:
        cells = (
            (0, 0, d.STATUS[0], "on"),
            (1, 0, d.STATUS[1], "on"),
            (0, 1, "Controller tuners implemented and evaluated on unseen cases", "on"),
        )
    else:
        cells = (
            (0, 0, d.STATUS[0], "on"), (1, 0, d.STATUS[1], "on"),
            (0, 1, d.STATUS[2], "on"), (1, 1, d.STATUS[3], "pending"),
        )
    for col, row, label, mark in cells:
        cx = X0 + 58 + col * 810
        cy = py + 344 + row * 54
        if mark == "on":
            lamp(s, cx, cy, 11, "on", LCD_INK)
        else:
            lamp(s, cx, cy, 11, "on", RUN, RUN_EDGE)
        txt(s, cx + 32, cy - 25, 1500 if (state.has_result and row) else 740, 50, label, SANS_M, 24, LCD_INK, anchor="m")

    txt(s, X0, 958, X1 - X0, 40, f"{d.COUNTRY} · {d.SCHOOL}", MONO, 15, INK2, anchor="m", name="country and school", role="label")
    return s


def slide_2(prs):
    s = new_slide(prs, 2, "the problem", "A tuning claim is easy\nto make look good")
    py, ph = 420, 460
    lcd(s, X0, py, X1 - X0, ph, "unfair ways panel")
    txt(s, X0 + 44, py + 22, 1200, 36, "four unfair ways to win", MONO, 15, LCD_DIM, anchor="m", role="label")
    items = ("More tries", "A test seen\nbefore", "The best of\nmany runs", "An edited\nresult file")
    col_w = (X1 - X0 - 88) / 4
    for i, label in enumerate(items):
        cx = X0 + 44 + i * col_w
        if i:
            seg(s, cx - 22, py + 84, cx - 22, py + ph - 40, LCD_GRAT, 2)
        txt(s, cx, py + 80, 200, 136, str(i + 1), MONO_M, 56, LCD_INK, anchor="m", record=False, role="label")
        txt(s, cx, py + 244, col_w - 44, 170, label, SANS_M, 32, LCD_INK, line=0.98)
    return s


def slide_6(prs, state: kit.State):
    s = new_slide(prs, 6, "the order", "Rules before results")
    steps = ("Fix the\nrules", "Tune both\nsearches", "Fix the\nsettings", "Test once, on\nunseen cases")
    pitch = (X1 - X0) / 4
    # where the project is today: the single orange mark
    if state.has_result:
        box(s, X0, 316, X1 - X0 - 24, 56, RUN, RUN_EDGE, 3, 8, "today marker")
        txt(s, X0, 316, X1 - X0 - 24, 56, "today: all four steps done, in this order", MONO_M, 15, INK, align="c", anchor="m", role="label")
    else:
        box(s, X0, 316, 548, 56, RUN, RUN_EDGE, 3, 8, "today marker")
        txt(s, X0, 316, 548, 56, "today: written, not signed", MONO_M, 15, INK, align="c", anchor="m", role="label")
        seg(s, X0 + 36, 373, X0 + 36, 422, RUN_EDGE, 3)
    for i, label in enumerate(steps):
        x = X0 + i * pitch
        keycap(s, x, 424, 72, str(i + 1), 24)
        if i < len(steps) - 1:
            seg(s, x + 72 + 14, 460, x + pitch - 14, 460, INK, 3, arrow=True)
        txt(s, x, 528, pitch - 24, 150, label, SANS_SB, 30, INK, line=0.98)
    txt(s, X0, 788, X1 - X0, 72, "A procedure with teammate review, not a lock.", SANS, 30, INK, anchor="m")
    return s


def slide_8(prs):
    s = new_slide(prs, 8, "try it yourself", "Try to cheat")
    py, ph = 300, 400
    lw = 700
    # left: a saved result file, drawn without numbers; one value is changed
    lcd(s, X0, py, lw, ph, "saved file")
    txt(s, X0 + 40, py + 20, lw - 80, 36, "saved practice run · demo copy", MONO, 15, LCD_DIM, anchor="m", role="label")
    for row in range(5):
        y = py + 92 + row * 56
        box(s, X0 + 40, y, 250, 22, LCD_GRAT, None, 0, 4)
        if row == 2:  # the single orange mark: the value somebody changed
            box(s, X0 + 380, y - 12, 250, 46, RUN, RUN_EDGE, 3, 6, "changed value")
            txt(s, X0 + 380, y - 12, 250, 46, "changed", MONO_M, 15, INK, align="c", anchor="m", role="label")
        else:
            box(s, X0 + 380, y, 250, 22, LCD_GRAT, None, 0, 4)

    # middle: the check
    mx = X0 + lw
    rx = X1 - lw
    seg(s, mx + 30, py + ph / 2, rx - 30, py + ph / 2, INK, 3, arrow=True)
    txt(s, mx + 10, py + ph / 2 - 72, rx - mx - 20, 54, "file check", SANS_M, 24, INK, align="c", anchor="m")

    # right: what the check says
    box(s, rx, py, lw, ph, KEY, BEZEL, 3, 14, "check result")
    txt(s, rx + 40, py + 96, lw - 80, 130, "Rejected", SANS_SB, 64, INK, anchor="m")
    txt(s, rx + 40, py + 240, lw - 80, 120, "The file no longer matches\nits fingerprint.", SANS, 26, INK, line=1.0)

    steps = ((X0, "Change one saved number"), (rx, "The change is caught"))
    for i, (x, label) in enumerate(steps):
        keycap(s, x, py + ph + 40, 64, str(i + 1), 22)
        txt(s, x + 86, py + ph + 40, lw - 86, 64, label, SANS_M, 24, INK, anchor="m")
    txt(s, X0, 880, X1 - X0, 60, "A demo copy. The real result files are not touched.", SANS, 26, INK2, anchor="m")
    return s


def slide_9_result(prs, state: kit.State):
    s = new_slide(
        prs, 9, "the result", RESULT_TITLES[state.outcome], title_size=38,
        title_box=(X0, 112, X1 - X0, 190), title_line=0.98,
    )
    py, ph = 322, 348
    lcd(s, X0, py, X1 - X0, ph, "result panel")
    half = (X1 - X0) / 2
    seg(s, X0 + half, py + 40, X0 + half, py + ph - 40, LCD_GRAT, 2)
    interval = f"{state.get('[CI low]')} to {state.get('[CI high]')}"
    cells = (
        ("median difference in tracking error", state.get("[IAE diff]"), "cross-entropy minus grid;\nbelow zero favours cross-entropy"),
        ("95% interval", interval, f"margin for a practical\ndifference: ±{state.get('[margin]')}"),
    )
    for i, (label, value, caption) in enumerate(cells):
        x = X0 + i * half + 48
        w = half - 96
        txt(s, x, py + 26, w, 38, label, MONO, 15, LCD_DIM, anchor="m", role="label")
        txt(s, x, py + 72, w, 130, value, MONO_M, fit(value, MONO_M, 60, w), LCD_INK, anchor="m")
        txt(s, x, py + 212, w, 96, caption, SANS_M, 22, LCD_INK, line=1.0)

    facts = (
        f"{state.get('[n cases]')} unseen cases",
        f"Failed runs: cross-entropy {state.get('[failures C]')}, grid {state.get('[failures B]')}",
    )
    y = py + ph + 22
    widths = (520, X1 - X0 - 520)
    x = X0
    for label, w in zip(facts, widths):
        box(s, x, y + 22, 20, 20, INK, None, 0, 0)
        txt(s, x + 40, y, w - 60, 64, label, SANS_M, fit(label, SANS_M, 28, w - 60, 16), INK, anchor="m", role="label")
        x += w
    txt(s, X0, y + 78, X1 - X0, 64, kit.RESULT_LINE, SANS_SB, 32, INK, anchor="m")
    tail = "One equation, no units. No plasma, reactor or engine is simulated."
    if state.outcome == "unclear":
        tail = state.get("[unclear reason]")
    txt(s, X0, y + 148, X1 - X0, 56, tail, SANS, 26, INK2, anchor="m")
    txt(
        s, X0, y + 222, X1 - X0, 40, f"final test: {state.get('[date of test]')}", MONO, 15, INK2,
        anchor="m", name="date of the final test", role="label",
    )
    return s


def slide_10(prs, state: kit.State, exploratory: bool = True):
    title = "Done, and what comes next" if state.has_result else "What comes next"
    s = new_slide(prs, 10, "next", title)
    steps = (
        "Sign the rules",
        "Tune both searches, once",
        "Run the final test, once",
        "Report the outcome, whatever it is",
    )
    marks = ("on",) * 4 if state.has_result else ("half", "off", "off", "off")
    txt(s, X0, 290, 800, 36, "the comparison", MONO, 15, INK2, anchor="m", role="label")
    for i, (label, mark) in enumerate(zip(steps, marks)):
        y = 342 + i * 78
        lamp(s, X0 + 18, y + 32, 16, mark, INK)
        txt(s, X0 + 64, y, 820, 64, label, SANS_M, 26, INK, anchor="m")
    dy = 342 + 4 * 78 + 10
    if state.has_result:
        txt(s, X0 + 64, dy, 820, 48, f"final test: {state.get('[date of test]')}", MONO, 15, INK2, anchor="m", name="date of the final test", role="label")
    else:
        # an empty slot until the science owner gives a date both teammates approved
        slot = box(s, X0 + 64, dy, 660, 48, None, None, 0, 6, "date slot")
        d._line(slot, INK2, 2, "dash")
        txt(s, X0 + 64, dy, 660, 48, f"final test: {DATE_SLOT}", MONO, 15, INK2, align="c", anchor="m", name="date placeholder", role="label")

    if exploratory:
        lx = 1010
        lcd(s, lx, 290, X1 - lx, 388, "after the comparison")
        txt(s, lx + 36, 310, X1 - lx - 72, 36, "after it · already started", MONO, 15, LCD_DIM, anchor="m", role="label")
        items = ("Plug in your own search", "A third search method", "A harder model")
        for i, label in enumerate(items):
            y = 366 + i * 84
            if i:
                seg(s, lx + 36, y - 2, X1 - 36, y - 2, LCD_GRAT, 2)
            lamp(s, lx + 54, y + 40, 14, "half", LCD_INK)
            txt(s, lx + 92, y + 8, X1 - lx - 128, 64, label, SANS_M, 28, LCD_INK, anchor="m")
        txt(s, lx + 36, 626, X1 - lx - 72, 34, EXPLORATORY_LABEL, MONO, 13, LCD_DIM, anchor="m", role="label")

    box(s, X0, 884, 28, 28, RUN, RUN_EDGE, 3, 0, "closing mark")
    txt(s, X0 + 56, 844, 460, 108, "Thank you.", SANS_SB, 44, INK, anchor="m")
    names = " · ".join(TEAM)
    txt(s, 640, 866, X1 - 640, 64, names, SANS_M, 24, INK, align="r", anchor="m", name="team names")
    return s


# ---------------------------------------------------------------- word counts
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’/-]*")
HOLE = re.compile(r"\[[^\]]*\]")


def count_slide(texts: list[str]) -> dict:
    """Words a viewer reads on one slide. Not counted: the corner label, the footer
    line, the page number, the numbers on the step keys, pictures and formulas."""
    title = len(WORD.findall(HOLE.sub(" ", texts[0])))
    body = sum(len(WORD.findall(HOLE.sub(" ", t))) for t in texts[1:])
    slots = sorted({slot for t in texts for slot in SLOTS if slot in t})
    return {"title": title, "body": body, "slots": slots}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fonts", required=True)
    parser.add_argument("--state", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--text-dir", required=True)
    parser.add_argument("--speech", default="")
    parser.add_argument("--accept-stated-outcome", action="store_true")
    parser.add_argument("--no-exploratory", action="store_true")
    args = parser.parse_args(argv)

    try:
        state = kit.state_from_arg(args.state, args.accept_stated_outcome)
    except kit.ResultError as error:
        print("RESULT FILE PROBLEM:", error)
        return 2
    d._font_dir = Path(args.fonts)
    d.FOOTER = FOOTER_RESULT if state.has_result else FOOTER_PENDING
    prs = Presentation()
    prs.slide_width = px(d.W)
    prs.slide_height = px(d.H)
    slides = [
        slide_1(prs, state),
        slide_2(prs),
        d.slide_3(prs),
        v2.slide_4(prs),
        d.slide_5(prs),
        slide_6(prs, state),
        v2.slide_7(prs),
        slide_8(prs),
        slide_9_result(prs, state) if state.has_result else v2.slide_9(prs),
        slide_10(prs, state, exploratory=not args.no_exploratory),
    ]
    for slide, number in d._footers:
        d.add_footer(slide, number)
    if args.speech and Path(args.speech).exists():
        notes = d.speech_blocks(Path(args.speech))
        for number, slide in enumerate(slides, start=1):
            slide.notes_slide.notes_text_frame.text = notes.get(number, "")
    d.set_theme_fonts(prs)
    props = prs.core_properties
    props.title = "FusionMind · WISPO 2026 · v3"
    props.subject = d.SUBTITLE
    props.author = "Team FusionMind"
    props.keywords = state.status_line
    props.comments = "Built by v3/_tools/build_deck_v3.py. Fonts: v3/slides/fonts."
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)

    text_dir = Path(args.text_dir)
    text_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"<!-- state: {state.outcome} -->", ""]
    for number, texts in enumerate(d._slide_text, start=1):
        lines.append(f"## Slide {number}")
        lines.extend(f"- {t}" for t in texts)
        lines.append("")
    (text_dir / "slide-text.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    print("saved", out, "| slides:", len(slides), "| state:", state.outcome, "|", state.note)
    table = [
        "# Words on each slide (v3)",
        "",
        f"State of the kit: {kit.STATE_TITLES[state.outcome]}.",
        "",
        "Counted: every text a viewer reads on the slide. Not counted: the corner label, the footer line,",
        "the page number, the numbers on the step keys and drawings. A slot in square brackets is not a",
        "word yet: it becomes one or more words when it is filled.",
        "",
        "| Slide | Title | Body | Title + body | Slots to fill |",
        "|---|---|---|---|---|",
    ]
    for number, texts in enumerate(d._slide_text, start=1):
        c = count_slide(texts)
        slots = ", ".join(c["slots"]) or "none"
        table.append(f"| {number} | {c['title']} | {c['body']} | {c['title'] + c['body']} | {slots} |")
        print(f"   slide {number:2d}: title {c['title']:2d}, body {c['body']:2d}, total {c['title'] + c['body']:2d}, slots {len(c['slots'])}")
    table.append("")
    (text_dir / "word-counts.md").write_text("\n".join(table), encoding="utf-8", newline="\n")
    print("layout report:")
    problems = d.layout_report()
    print("   problems:", problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
