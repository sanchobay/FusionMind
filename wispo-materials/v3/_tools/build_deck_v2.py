"""Build the FusionMind WISPO deck, version 2 (10 slides, 16:9, editable).

Version 2 keeps the drawing helpers and slides 3, 5 and 6 of version 1:
deck_v1_lib.py is an unchanged copy of scratch/tools/build_deck.py.
This file replaces slides 1, 2, 4, 7, 8, 9 and 10.

What changed against version 1:
- slide 2 carries the contribution line (option 1 of SANZHAR-BRIEF-RU.md, section 2);
- slides 1, 4, 7, 9 and 10 are cut to about 25 words;
- slide 7 no longer counts the pairs of repeated runs;
- slide 8 is the live illustration, labelled "dev split · illustrative · not evidence";
- slide 10 has a slot for the date of the final test: "[date from Sanzhar]".

Usage: python build_deck_v2.py <v2 folder> <package folder> <font folder> [output.pptx]
Writes the draft deck, <v2>/slides/slide-text.md and <v2>/slides/word-counts.md.
Speaker notes come from <v2>/speech/Speech-3min.md.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from pptx import Presentation

import deck_v1_lib as d
from deck_v1_lib import (
    BEZEL, BODY, EDGE, INK, INK2, KEY, LCD_DIM, LCD_GRAT, LCD_INK, MONO, MONO_M, RUN, RUN_EDGE,
    SANS, SANS_M, SANS_SB, X0, X1,
    box, keycap, lamp, lcd, new_slide, oval, path, px, seg, text_width, txt,
)

# ---------------------------------------------------------------- team (edit here)
# Replace the text in square brackets. The same slots are listed in v2/STATUS.md.
TEAM = ("Sanzhar Kuralbay", "Yelzhan Turatbek", "[name]", "[name]")
DATE_SLOT = "[date from Sanzhar]"
SLOTS = ("[name]", "[school, city]", DATE_SLOT)

CONTRIBUTION = (
    "A fair, checkable way to compare\n"
    "two methods of tuning a controller,\n"
    "shown on a one-equation model."
)
LIVE_LABEL = "dev split · illustrative · not evidence"


def slide_1(prs):
    s = new_slide(
        prs, 1, None, "\n".join(d.TITLE_LINES), title_size=44,
        title_box=(X0, 196, X1 - X0, 312), title_line=0.96, footer=False,
    )
    txt(s, X0, 116, 1400, 40, f"WISPO 2026 · team {d.TEAM_CODE}", MONO_M, 15, INK2, anchor="m", name="event and team code", role="label")
    txt(s, X0, 524, X1 - X0, 60, d.SUBTITLE, SANS, 24, INK, anchor="m", name="subtitle")

    # status panel: four lamps, the pending one is the single orange mark
    lcd(s, X0, 640, X1 - X0, 216, "status panel")
    txt(s, X0 + 40, 660, 600, 36, "status", MONO, 15, LCD_DIM, anchor="m", role="label")
    cells = ((0, 0, d.STATUS[0], "on"), (0, 1, d.STATUS[1], "on"), (1, 0, d.STATUS[2], "on"), (1, 1, d.STATUS[3], "pending"))
    for col, row, label, state in cells:
        cx = X0 + 54 + col * 830
        cy = 736 + row * 64
        if state == "on":
            lamp(s, cx, cy, 13, "on", LCD_INK)
        else:
            lamp(s, cx, cy, 13, "on", RUN, RUN_EDGE)
        txt(s, cx + 36, cy - 32, 740, 64, label, SANS_M, 26, LCD_INK, anchor="m")

    txt(s, X0, 912, X1 - X0, 40, f"{d.COUNTRY} · {d.SCHOOL}", MONO, 15, INK2, anchor="m", name="country and school", role="label")
    return s


def slide_2(prs):
    s = new_slide(
        prs, 2, "our contribution", CONTRIBUTION, title_size=44,
        title_box=(X0, 112, X1 - X0, 312), title_line=0.96,
    )
    py = 480
    lcd(s, X0, py, X1 - X0, 400, "unfair ways panel")
    txt(s, X0 + 44, py + 22, 1200, 36, "three unfair ways to win", MONO, 15, LCD_DIM, anchor="m", role="label")
    items = ("More tries", "A test it has\nalready seen", "A file changed\nafterwards")
    col_w = (X1 - X0 - 88) / 3
    for i, label in enumerate(items):
        cx = X0 + 44 + i * col_w
        if i:
            seg(s, cx - 22, py + 84, cx - 22, py + 368, LCD_GRAT, 2)
        txt(s, cx, py + 74, 200, 136, str(i + 1), MONO_M, 56, LCD_INK, anchor="m", record=False, role="label")
        txt(s, cx, py + 220, col_w - 44, 156, label, SANS_M, 32, LCD_INK, line=0.98)
    return s


def slide_4(prs):
    s = new_slide(prs, 4, "the model", "One model, one feedback loop")
    y = 490  # centre line of the forward path
    bw, bh = 340, 124
    by = y - bh / 2
    # input and comparison
    oval(s, 190, y, 9, BODY, INK, 3)
    txt(s, 110, y - 88, 160, 54, "target", SANS_M, 24, INK, align="c", anchor="m")
    oval(s, 330, y, 28, BODY, INK, 3, "compare")
    seg(s, 310, y - 20, 350, y + 20, INK, 3)
    seg(s, 310, y + 20, 350, y - 20, INK, 3)
    txt(s, 280, y + 28, 36, 54, "−", SANS_M, 24, INK, align="c", anchor="m", record=False, role="label")
    for bx, label in ((430, "controller"), (850, "limit + delay"), (1270, "model")):
        box(s, bx, by, bw, bh, KEY, INK, 3, 0, label)
        txt(s, bx, by, bw, bh, label, SANS_SB, 28, INK, align="c", anchor="m")
    # the formula itself is on the handout: the slide only says how small the model is
    txt(s, 1270, by + bh + 10, bw, 54, "one equation", SANS, 24, INK2, align="c", anchor="m")
    # forward path
    seg(s, 199, y, 300, y, INK, 3, arrow=True)
    seg(s, 358, y, 428, y, INK, 3, arrow=True)
    seg(s, 430 + bw, y, 848, y, INK, 3, arrow=True)
    seg(s, 850 + bw, y, 1268, y, INK, 3, arrow=True)
    seg(s, 1270 + bw, y, 1800, y, INK, 3, arrow=True)
    txt(s, 1630, y - 88, 170, 54, "output", SANS_M, 24, INK, align="c", anchor="m")
    # disturbance
    seg(s, 1440, y - 170, 1440, by - 3, INK, 3, arrow=True)
    txt(s, 1464, y - 180, 300, 54, "disturbance", SANS_M, 24, INK, anchor="m")
    # feedback path with measurement noise
    fy = y + 226
    oval(s, 1710, y, 7, INK)
    oval(s, 1020, fy, 28, BODY, INK, 3, "noise enters")
    path(s, [(1710, y), (1710, fy), (1050, fy)])
    seg(s, 1000, fy - 20, 1040, fy + 20, INK, 3)
    seg(s, 1000, fy + 20, 1040, fy - 20, INK, 3)
    path(s, [(992, fy), (330, fy), (330, y + 30)])
    seg(s, 1020, fy + 98, 1020, fy + 30, INK, 3, arrow=True)
    txt(s, 1044, fy + 60, 200, 54, "noise", SANS_M, 24, INK, anchor="m")
    txt(s, 430, fy - 62, 400, 54, "measurement", SANS_M, 24, INK2, anchor="m")

    txt(
        s, X0, 900, X1 - X0, 60,
        "No plasma, reactor or engine is simulated. All values are dimensionless.",
        SANS, 26, INK2, anchor="m",
    )
    return s


def slide_7(prs):
    s = new_slide(prs, 7, "what already works", "Three checks already work")
    py, ph = 300, 560
    lcd(s, X0, py, X1 - X0, ph, "readouts")
    col_w = (X1 - X0) / 3
    for i in (1, 2):
        seg(s, X0 + i * col_w, py + 40, X0 + i * col_w, py + ph - 40, LCD_GRAT, 2)
    columns = (
        ("test suite", "331", "automated tests pass"),
        ("file check", "1", "added blank line\nis caught"),
        ("repeat check", "=", "synthetic runs repeat\nbyte for byte,\non one computer"),
    )
    for i, (label, readout, caption) in enumerate(columns):
        c = X0 + i * col_w + 48
        txt(s, c, py + 32, col_w - 96, 38, label, MONO, 15, LCD_DIM, anchor="m", role="label")
        txt(s, c, py + 84, col_w - 96, 240, readout, MONO_M, 100, LCD_INK, anchor="m")
        txt(s, c, py + 350, col_w - 96, 180, caption, SANS_M, 24, LCD_INK)
    return s


def slide_8(prs, package: Path):
    s = new_slide(prs, 8, "practice data", "Live illustration, offline")
    iw, ih = 1024, 576
    ix, iy = X0 + 12, 302
    box(s, ix - 12, iy - 12, iw + 24, ih + 24, BEZEL, None, 0, 14, "screen bezel")
    picture = s.shapes.add_picture(
        str(package / "02-Offline-demo" / "legacy-disturbance.png"), px(ix), px(iy), px(iw), px(ih)
    )
    picture.name = "offline demo screenshot"
    picture._element.nvPicPr.cNvPr.set(
        "descr",
        "Screenshot of the offline demo: a simulated response follows a dashed target, dips during a shaded "
        "disturbance and returns. Stamped: dev split, illustrative, not evidence.",
    )
    d._slide_text[-1].append("[screenshot: legacy-disturbance.png from the offline demo]")
    txt(s, ix - 12, iy + ih + 24, iw + 24, 46, LIVE_LABEL, MONO_M, 18, INK, anchor="m", role="label")

    rx = ix + iw + 12 + 56
    rw = X1 - rx
    steps = ("Step to a new target", "Temporary disturbance", "File check")
    for i, label in enumerate(steps):
        y = 290 + i * 104
        keycap(s, rx, y, 64, str(i + 1), 22)
        txt(s, rx + 86, y, rw - 86, 64, label, SANS_M, 24, INK, anchor="m")
    txt(s, rx, 640, rw, 124, "Practice cases only.\nNo comparison is shown.", SANS, 24, INK2)
    return s


def slide_9(prs):
    s = new_slide(prs, 9, "status and limits", "Where it stands today")
    py, ph = 290, 590
    lw, gap = 880, 56
    rw = X1 - X0 - lw - gap
    pitch = 160

    lcd(s, X0, py, lw, ph, "status panel")
    txt(s, X0 + 44, py + 28, 400, 36, "status", MONO, 15, LCD_DIM, anchor="m", role="label")
    rows = (("on", "Test bench built"), ("half", "Rules written, not signed"), ("pending", "Final comparison not run"))
    for i, (state, label) in enumerate(rows):
        cx = X0 + 66
        cy = py + 180 + i * pitch
        if state == "pending":  # the single orange mark
            lamp(s, cx, cy, 18, "off", RUN, RUN_EDGE)
            oval(s, cx, cy, 6, RUN, None, 0)
        else:
            lamp(s, cx, cy, 18, state, LCD_INK)
        txt(s, cx + 50, cy - 44, lw - 116 - 36, 88, label, SANS_M, 30, LCD_INK, anchor="m")

    lx = X0 + lw + gap
    txt(s, lx, py + 28, 400, 36, "limits", MONO, 15, INK2, anchor="m", role="label")
    limits = ("One equation, no units", "No plasma, nozzle, heat", "Unseen cases: procedure,\nnot a lock")
    for i, value in enumerate(limits):
        y = py + 100 + i * pitch
        seg(s, lx, y, lx + rw, y, EDGE, 2)
        txt(s, lx, y + 4, rw, pitch - 8, value, SANS, 30, INK, anchor="m", line=0.98)
    seg(s, lx, py + 100 + 3 * pitch, lx + rw, py + 100 + 3 * pitch, EDGE, 2)
    return s


def slide_10(prs):
    s = new_slide(prs, 10, "next", "What comes next")
    steps = (
        "Sign the rules",
        "Tune both searches, once",
        "Run the final test, once",
        "Report the outcome, whatever it is",
    )
    for i, label in enumerate(steps):
        y = 300 + i * 96
        keycap(s, X0, y, 64, str(i + 1), 22)
        txt(s, X0 + 92, y, 890, 64, label, SANS_M, 28, INK, anchor="m")

    # the date of the final test: an empty slot until Sanzhar gives a date both teammates approved
    y3 = 300 + 2 * 96
    sx = X0 + 92 + text_width(steps[2], SANS_M, 28) + 40
    slot = box(s, sx, y3 + 8, 390, 48, None, None, 0, 6, "date slot")
    d._line(slot, INK2, 2, "dash")
    txt(s, sx, y3 + 8, 390, 48, DATE_SLOT, MONO, 15, INK2, align="c", anchor="m", name="date placeholder", role="label")

    lx = 1310
    row = 84
    lcd(s, lx, 290, X1 - lx, 76 + len(TEAM) * row + 8, "team panel")
    txt(s, lx + 36, 310, X1 - lx - 72, 36, "team", MONO, 14, LCD_DIM, anchor="m", role="label")
    for i, name in enumerate(TEAM):
        y = 364 + i * row
        if i:
            seg(s, lx + 36, y - 2, X1 - 36, y - 2, LCD_GRAT, 2)
        txt(s, lx + 36, y + 8, X1 - lx - 72, 64, name, SANS_SB, 26, LCD_INK, anchor="m")

    box(s, X0, 884, 28, 28, RUN, RUN_EDGE, 3, 0, "closing mark")
    txt(s, X0 + 56, 844, 1000, 108, "Thank you.", SANS_SB, 44, INK, anchor="m")
    return s


# ---------------------------------------------------------------- word counts
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’/-]*")
HOLE = re.compile(r"\[[^\]]*\]")


def count_slide(texts: list[str]) -> dict:
    """Words a viewer reads on one slide. Not counted: the corner label, the footer
    line, the page number, the numbers on the step keys, pictures and formulas."""
    title = len(WORD.findall(texts[0]))
    body = sum(len(WORD.findall(HOLE.sub(" ", t))) for t in texts[1:] if not t.startswith("["))
    slots = [slot for t in texts[1:] for slot in SLOTS for _ in range(t.count(slot))]
    other = [t for t in texts[1:] if t.startswith("[") and t not in SLOTS]
    return {"title": title, "body": body, "slots": slots, "other": other}


def main(root: str, package: str, fonts: str, out_path: str | None = None) -> None:
    base = Path(root)
    d._font_dir = Path(fonts)
    prs = Presentation()
    prs.slide_width = px(d.W)
    prs.slide_height = px(d.H)
    builders = (slide_1, slide_2, d.slide_3, slide_4, d.slide_5, d.slide_6, slide_7, None, slide_9, slide_10)
    slides = []
    for builder in builders:
        slides.append(slide_8(prs, Path(package)) if builder is None else builder(prs))
    for slide, number in d._footers:
        d.add_footer(slide, number)
    notes = d.speech_blocks(base / "speech" / "Speech-3min.md")
    for number, slide in enumerate(slides, start=1):
        slide.notes_slide.notes_text_frame.text = notes.get(number, "")
    d.set_theme_fonts(prs)
    props = prs.core_properties
    props.title = "FusionMind · WISPO 2026 · v2"
    props.subject = d.SUBTITLE
    props.author = "Team FusionMind"
    props.keywords = "research prototype; experiments pending"
    props.comments = "Built by v2/_tools/build_deck_v2.py. Fonts: v2/slides/fonts."
    out = Path(out_path) if out_path else base / "_tools" / "build" / "FusionMind-WISPO-v2.pptx"
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)

    lines = []
    for number, texts in enumerate(d._slide_text, start=1):
        lines.append(f"## Slide {number}")
        lines.extend(f"- {t}" for t in texts)
        lines.append("")
    (base / "slides" / "slide-text.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    print("saved", out, "| slides:", len(slides))
    table = [
        "# Words on each slide (v2)",
        "",
        "Counted: every text a viewer reads on the slide. Not counted: the corner label, the footer line,",
        "the page number, the numbers on the step keys, pictures and formulas. A slot in square brackets",
        "is not a word yet: it becomes one or more words when it is filled.",
        "",
        "| Slide | Title | Body | Title + body | Slots to fill | Not counted |",
        "|---|---|---|---|---|---|",
    ]
    for number, texts in enumerate(d._slide_text, start=1):
        c = count_slide(texts)
        slots = ", ".join(c["slots"]) or "none"
        other = "; ".join(t.strip("[]").split(":")[0] for t in c["other"]) or "none"
        table.append(f"| {number} | {c['title']} | {c['body']} | {c['title'] + c['body']} | {slots} | {other} |")
        print(f"   slide {number:2d}: title {c['title']:2d}, body {c['body']:2d}, total {c['title'] + c['body']:2d}, slots {len(c['slots'])}, other {len(c['other'])}")
    table.append("")
    (base / "slides" / "word-counts.md").write_text("\n".join(table), encoding="utf-8", newline="\n")
    print("layout report:")
    problems = d.layout_report()
    print("   problems:", problems)


if __name__ == "__main__":
    main(*sys.argv[1:5])
