"""Build the FusionMind WISPO deck, version 4 (11 slides, 16:9, editable shapes and text).

Version 4 keeps the look of version 3 (deck_v1_lib.py: grey body, green display panels, Barlow and
Martian Mono, one orange mark per slide) and follows the science owner's package of 8 December:
his main line word for word, no result and no result slots, engineering numbers only from
Engineering-evidence.md (see v4/slides/slide-sources.md), no internal codes. Team data come from
_tools/TEAM.toml (team.py).

Usage:
    python build_deck_v4.py --fonts <font folder> --out <deck.pptx> --text-dir <folder>
                            --screenshot <try-to-cheat png> [--speech <Speech-3min.md>]
Writes the deck, <text-dir>/slide-text.md and <text-dir>/word-counts.md.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE

import deck_v1_lib as d
import team as t
from deck_v1_lib import (
    BEZEL, BLUE, BODY, INK, INK2, KEY, LCD_DIM, LCD_GRAT, LCD_INK, MONO, MONO_M, RUN, RUN_EDGE,
    SANS, SANS_M, SANS_SB, X0, X1,
    box, keycap, lamp, lcd, new_slide, oval, path, px, rich, seg, txt,
)

TOTAL = 11
FOOTER = "FusionMind · research prototype · experiments pending"
MAIN_LINE_BROKEN = "A fair, checkable way to compare\ntwo methods of tuning a controller,\nshown on a one-equation model."
# The research question in four even lines (no single word left on the last line)
QUESTION_BROKEN = (
    "Can cross-entropy search find PID settings\nwith lower tracking error than a grid search\n"
    "with the same budget, when both are judged\non simulated cases they have not seen?"
)
assert QUESTION_BROKEN.replace("\n", " ") == t.QUESTION
# canon b (sanzhar-2026-12-08b): the planned test instead of a predicted effect, Proposed-offline-wording.md line 19
TEST_LINE = ("The planned comparison asks whether cross-entropy search reduces tracking error enough to meet "
             "the preregistered decision rule, which also accounts for failures.")
PENDING_LINE = "The comparison is pending."
PLACEHOLDERS = ("[role]", "[QR link]")


def slide_1(prs, team: t.Team):
    s = new_slide(
        prs, 1, None, "\n".join(d.TITLE_LINES), title_size=40,
        title_box=(X0, 130, X1 - X0, 284), title_line=0.96, footer=False,
    )
    # Elzhan, 9 Dec: only the title, the main line, the team and the status in one line
    py, ph = 470, 320
    lcd(s, X0, py, X1 - X0, ph, "main line panel")
    txt(s, X0 + 44, py + 20, 600, 36, "what we built", MONO, 15, LCD_DIM, anchor="m", role="label")
    txt(s, X0 + 44, py + 64, X1 - X0 - 88, 244, MAIN_LINE_BROKEN, SANS_SB, 36, LCD_INK, line=0.98, name="main line")
    lamp(s, X0 + 12, 836, 11, "on", RUN, RUN_EDGE)  # the single orange mark: experiments pending
    txt(s, X0 + 40, 814, X1 - X0 - 40, 44, "Research prototype · no fusion or plasma simulation · experiments pending",  # Manuscript.html:93, one line
        SANS_M, 22, INK, anchor="m", name="status")
    txt(s, X0, 884, X1 - X0, 50, team.names, SANS_M, 26, INK, anchor="m", name="team names")
    txt(s, X0, 940, X1 - X0, 40, f"{team.event} · team {team.name} · {team.team_id} · {team.country}", MONO, 15, INK2,
        anchor="m", name="event and team", role="label")
    return s


def slide_2(prs):
    s = new_slide(prs, 2, "the problem", "A tuning claim is easy\nto make look good")
    py, ph = 392, 560
    lcd(s, X0, py, X1 - X0, ph, "unfair ways panel")
    txt(s, X0 + 44, py + 22, 900, 36, "four unfair shortcuts, and our answer", MONO, 15, LCD_DIM, anchor="m", role="label")
    items = (
        ("More tries", "Same budget\nfor both"),
        ("A test seen\nbefore", "Separate\nunseen cases"),
        ("The best of\nmany runs", "Every attempt\nlogged"),
        ("An edited\nresult file", "Files checked\nby fingerprint"),
    )
    col_w = (X1 - X0 - 88) / 4
    for i, (problem, answer) in enumerate(items):
        cx = X0 + 44 + i * col_w
        if i:
            seg(s, cx - 22, py + 84, cx - 22, py + ph - 40, LCD_GRAT, 2)
        txt(s, cx, py + 74, 200, 110, str(i + 1), MONO_M, 48, LCD_INK, anchor="m", record=False, role="label")
        txt(s, cx, py + 196, col_w - 44, 160, problem, SANS_M, 32, LCD_INK, line=0.98)
        seg(s, cx, py + 372, cx + col_w - 66, py + 372, LCD_GRAT, 2)
        txt(s, cx, py + 392, col_w - 44, 120, answer, SANS, 24, LCD_INK, line=1.0)
    return s


def slide_3(prs):
    s = new_slide(prs, 3, "the question", "What we want to find out")
    py, ph = 296, 404
    lcd(s, X0, py, X1 - X0, ph, "question panel")
    txt(s, X0 + 44, py + 22, 900, 36, "research question", MONO, 15, LCD_DIM, anchor="m", role="label")
    txt(s, X0 + 44, py + 70, X1 - X0 - 88, 300, QUESTION_BROKEN, SANS_SB, 32, LCD_INK, line=1.0, name="research question")
    # canon b: the prediction is a test question (Proposed-offline-wording.md line 19, word for word)
    box(s, X0, 738, 20, 20, RUN, RUN_EDGE, 2, 0, "pending mark")  # the single orange mark: pending
    txt(s, X0 + 40, 728, 900, 40, "the planned test", MONO, 15, INK2, anchor="m", role="label")
    rich(
        s, X0 + 40, 774, X1 - X0 - 80, 210,
        [[(TEST_LINE + " ", SANS_M, 24, INK, 0), (PENDING_LINE, SANS_SB, 24, INK, 0)]],
        line=1.0, name="the planned test",
    )
    return s


def slide_4(prs):
    s = new_slide(prs, 4, "the model", "One model, one feedback loop")
    y = 490  # centre line of the forward path
    bw, bh = 340, 124
    by = y - bh / 2
    oval(s, 190, y, 9, BODY, INK, 3)
    txt(s, 110, y - 88, 160, 54, "target", SANS_M, 24, INK, align="c", anchor="m")
    oval(s, 330, y, 28, BODY, INK, 3, "compare")
    # summing junctions drawn as a circle with "+" (critique R11: a cross in a circle reads as multiplication)
    seg(s, 312, y, 348, y, INK, 3)
    seg(s, 330, y - 18, 330, y + 18, INK, 3)
    txt(s, 280, y + 28, 36, 54, "−", SANS_M, 24, INK, align="c", anchor="m", record=False, role="label")
    for bx, label in ((430, "controller"), (850, "limit + delay"), (1270, "model")):
        box(s, bx, by, bw, bh, KEY, INK, 3, 0, label)
        txt(s, bx, by, bw, bh, label, SANS_SB, 28, INK, align="c", anchor="m")
    # the equation itself is on the handout (the slide fonts have no Greek letters)
    txt(s, 390, by + bh + 10, bw + 80, 54, "PID · 3 settings", SANS, 22, INK2, align="c", anchor="m")
    txt(s, 1270, by + bh + 10, bw, 54, "one equation", SANS, 24, INK2, align="c", anchor="m")
    seg(s, 199, y, 300, y, INK, 3, arrow=True)
    seg(s, 358, y, 428, y, INK, 3, arrow=True)
    seg(s, 430 + bw, y, 848, y, INK, 3, arrow=True)
    seg(s, 850 + bw, y, 1268, y, INK, 3, arrow=True)
    seg(s, 1270 + bw, y, 1800, y, INK, 3, arrow=True)
    txt(s, 1630, y - 88, 170, 54, "output", SANS_M, 24, INK, align="c", anchor="m")
    seg(s, 1440, y - 170, 1440, by - 3, INK, 3, arrow=True)
    txt(s, 1464, y - 180, 300, 54, "disturbance", SANS_M, 24, INK, anchor="m")
    fy = y + 226
    oval(s, 1710, y, 7, INK)
    oval(s, 1020, fy, 28, BODY, INK, 3, "noise enters")
    path(s, [(1710, y), (1710, fy), (1050, fy)])
    seg(s, 1002, fy, 1038, fy, INK, 3)
    seg(s, 1020, fy - 18, 1020, fy + 18, INK, 3)
    path(s, [(992, fy), (330, fy), (330, y + 30)])
    seg(s, 1020, fy + 98, 1020, fy + 30, INK, 3, arrow=True)
    txt(s, 1044, fy + 60, 200, 54, "noise", SANS_M, 24, INK, anchor="m")
    txt(s, 430, fy - 62, 400, 54, "measurement", SANS_M, 24, INK2, anchor="m")
    txt(s, X0, 900, X1 - X0, 60, "No plasma, reactor or engine is simulated. All values are dimensionless.", SANS, 26, INK2, anchor="m")
    return s


def slide_5(prs):
    s = new_slide(prs, 5, "fair comparison", "Two searches, the same budget")
    pw, ph, py = 760, 452, 290
    left, right = X0, X1 - pw
    ax, ay, aw, ah = 60, 74, pw - 120, 240
    captions = {"A": "Evenly spaced tries", "B": "Keeps the best, looks around them"}
    for x, tag, label in ((left, "A", "grid search"), (right, "B", "cross-entropy search")):
        lcd(s, x, py, pw, ph, f"panel {tag}")
        txt(s, x + 36, py + 20, pw - 72, 38, f"{tag} · {label}", MONO_M, 16, LCD_INK, anchor="m", role="label")
        for i in range(5):
            gx = x + ax + i * aw / 4
            seg(s, gx, py + ay, gx, py + ay + ah, LCD_GRAT, 1.5)
        for j in range(4):
            gy = py + ay + j * ah / 3
            seg(s, x + ax, gy, x + ax + aw, gy, LCD_GRAT, 1.5)
        txt(s, x + 36, py + 330, pw - 72, 58, captions[tag], SANS_M, 22, LCD_INK, anchor="m")
        txt(s, x + 36, py + 394, pw - 72, 34, "16 tries · schematic · not data", MONO, 13, LCD_DIM, anchor="m", role="label")
    for i in range(4):
        for j in range(4):
            oval(s, left + ax + aw * (0.125 + i * 0.25), py + ay + ah * (0.125 + j * 0.25), 11, LCD_INK)
    rounds = (
        ((0.47, 0.50), 0.46, ((0.10, 0.30), (0.22, 0.80), (0.40, 0.14), (0.62, 0.88), (0.80, 0.24), (0.90, 0.66)), "off"),
        ((0.56, 0.47), 0.27, ((0.38, 0.46), (0.50, 0.70), (0.58, 0.26), (0.70, 0.60), (0.74, 0.36)), "half"),
        ((0.60, 0.46), 0.11, ((0.555, 0.40), (0.57, 0.55), (0.61, 0.46), (0.645, 0.36), (0.65, 0.54)), "on"),
    )
    for (cx, cy), radius, dots, state in rounds:
        rx_, ry_ = radius * aw * 0.62, radius * ah * 1.05
        shape = s.shapes.add_shape(
            MSO_SHAPE.OVAL, px(right + ax + cx * aw - rx_), px(py + ay + cy * ah - ry_), px(2 * rx_), px(2 * ry_),
        )
        d._strip_style(shape)
        shape.fill.background()
        d._line(shape, BLUE, 2.5, "dash")
        for dx, dy in dots:
            lamp(s, right + ax + dx * aw, py + ay + dy * ah, 11, state, BLUE)
    mid = (left + pw + right) / 2
    cy = py + ay + ah / 2
    oval(s, mid, cy, 46, RUN, RUN_EDGE, 3, "equal budget")
    txt(s, mid - 50, cy - 56, 100, 106, "=", SANS_SB, 44, INK, align="c", anchor="m", record=False, role="label")
    rows = ("Same budget", "Same bounds", "Same cases", "Same score")
    for i, label in enumerate(rows):
        x = X0 + i * (X1 - X0) / 4
        box(s, x, 830, 20, 20, INK, None, 0, 0)
        txt(s, x + 40, 806, 360, 68, label, SANS_M, 28, INK, anchor="m")
    txt(s, X0, 900, X1 - X0, 56, "Budget: the number of simulator calls, the same for both searches.", SANS, 24, INK2, anchor="m")
    return s


def slide_6(prs):
    s = new_slide(prs, 6, "the order", "Rules before results")
    steps = ("Freeze the\nrules", "Tune both\nsearches", "Freeze the\nsettings", "Test once, on\nunseen cases")
    pitch = (X1 - X0) / 4
    box(s, X0, 316, 780, 56, RUN, RUN_EDGE, 3, 8, "today marker")  # the single orange mark: where we are
    txt(s, X0, 316, 780, 56, "today: rules drafted, not yet frozen", MONO_M, 15, INK, align="c", anchor="m", role="label")
    seg(s, X0 + 36, 373, X0 + 36, 422, RUN_EDGE, 3)
    for i, label in enumerate(steps):
        x = X0 + i * pitch
        keycap(s, x, 424, 72, str(i + 1), 24)
        if i < len(steps) - 1:
            seg(s, x + 72 + 14, 460, x + pitch - 14, 460, INK, 3, arrow=True)
        txt(s, x, 528, pitch - 24, 150, label, SANS_SB, 30, INK, line=0.98)
    txt(s, X0, 730, X1 - X0, 116, "Then report the outcome, its uncertainty and every failure,\nwhatever it shows.", SANS_M, 28, INK, line=1.0)
    txt(s, X0, 880, X1 - X0, 56, "Every attempt is recorded. A procedure with teammate review, not a lock.", SANS, 24, INK2, anchor="m")
    return s


def slide_7(prs):
    s = new_slide(prs, 7, "the test", "Paired cases, one score")
    col_w = (X1 - X0) / 3
    cols = (
        ("Pair", "Both tuned controllers run the same unseen case: same model, disturbance and noise."),
        ("Score", "The total gap between target and true state over the whole run. Lower means less tracking error."),
        ("Compare", "Cross-entropy minus grid, per case. Report the median difference, its bootstrap interval and all failures."),
    )
    for i, (head, text) in enumerate(cols):
        x = X0 + i * col_w
        keycap(s, x, 318, 64, str(i + 1), 22)
        txt(s, x + 86, 318, col_w - 120, 64, head, SANS_SB, 34, INK, anchor="m")
        txt(s, x, 410, col_w - 48, 300, text, SANS, 24, INK, line=1.02)
        if i < 2:
            seg(s, x + col_w - 24, 330, x + col_w - 24, 690, d.EDGE, 2)
    lcd(s, X0, 724, X1 - X0, 92, "formula")
    txt(s, X0 + 36, 724, 900, 92, "IAE = dt × sum of |r[k] − y[k]|", MONO_M, 22, LCD_INK, anchor="m", name="IAE formula")
    txt(s, X0 + 960, 724, X1 - X0 - 996, 92, "r target · y true state · dt time step", MONO, 14, LCD_DIM, align="r", anchor="m", role="label")
    box(s, X0, 890, 20, 20, RUN, RUN_EDGE, 2, 0, "rule mark")
    txt(s, X0 + 40, 866, X1 - X0 - 40, 68, "The rule for reading the outcome is fixed before the test.", SANS_M, 28, INK, anchor="m")
    return s


def slide_8(prs):
    s = new_slide(prs, 8, "engineering checks", "What the checks show")
    py, ph = 290, 580
    lcd(s, X0, py, X1 - X0, ph, "readouts")
    # the same four numbers as the poster and the handout (canon b: Manuscript.html lines 104, 220, 234-236, 241)
    col_w = (X1 - X0) / 4
    for i in (1, 2, 3):
        seg(s, X0 + i * col_w, py + 40, X0 + i * col_w, py + ph - 40, LCD_GRAT, 2)
    columns = (
        ("tests", "331", "automated tests passed; 42 earlier reference cases matched."),
        ("exact repeat", "3", "synthetic run pairs from 2 test setups matched byte for byte."),
        ("one computer", "1", "Mac and macOS build: the exact repeats ran on it."),
        ("file check", "1", "added newline in a saved-run copy: rejected. The unchanged copy: accepted."),
    )
    for i, (label, readout, caption) in enumerate(columns):
        c = X0 + i * col_w + 40
        txt(s, c, py + 32, col_w - 80, 38, label, MONO, 15, LCD_DIM, anchor="m", role="label")
        txt(s, c, py + 72, col_w - 80, 190, readout, MONO_M, 84, LCD_INK, anchor="m")
        txt(s, c, py + 276, col_w - 80, 280, caption, SANS_M, 24, LCD_INK, line=1.02)
    txt(s, X0, 900, X1 - X0, 56, "Other computers are not shown. Tests check the code, not the comparison.", SANS, 24, INK2, anchor="m")
    return s


def crop_screenshot(source: Path, out: Path, frac: tuple[float, float, float, float]) -> tuple[int, int]:
    """Cut the dashboard page out of a full-window frame (fractions of width and height)."""
    from PIL import Image

    with Image.open(source) as im:
        w, h = im.size
        box_ = (round(frac[0] * w), round(frac[1] * h), round(frac[2] * w), round(frac[3] * h))
        part = im.crop(box_)
        out.parent.mkdir(parents=True, exist_ok=True)
        part.save(out)
        return part.size


def slide_9(prs, screenshot: Path, crop: tuple[float, float, float, float], work: Path):
    s = new_slide(prs, 9, "try it yourself", "Try to cheat")
    picture = work / "try-to-cheat-crop.png"
    cw, ch = crop_screenshot(screenshot, picture, crop)
    sw = 640  # the crop is enlarged about 1.4 times: readable from the back of the room
    sh = round(sw * ch / cw)
    sx, sy = X0, 300
    txt(s, sx, 254, 1000, 36, "our dashboard · practice data · demo copy", MONO, 13, INK2, anchor="m", role="label")
    box(s, sx - 6, sy - 6, sw + 12, sh + 12, BEZEL, None, 0, 10, "screen frame")
    s.shapes.add_picture(str(picture), px(sx), px(sy), px(sw), px(sh))
    steps = (  # (text, lines it takes at this width): the gap after each step stays the same
        ("Check an unchanged copy: it matches", 2),
        ("Add one newline to the episode file", 2),
        ("Rejected: the fingerprint does not match", 2),
        ("Restore the copy: it matches again", 2),
    )
    rx = sx + sw + 56
    y = 300
    for i, (label, lines) in enumerate(steps):
        keycap(s, rx, y, 60, str(i + 1), 20)
        if i == 2:  # the single orange mark: the moment the change is caught
            box(s, rx + 80, y + 4, 12, 52, RUN, None, 0, 0, "caught mark")
        txt(s, rx + 104, y - 4, X1 - rx - 104, 112, label, SANS_M, 24, INK, line=1.0)
        y += 96 if lines == 1 else 124
    txt(s, rx, 806, X1 - rx, 64, "Try it at our table.", SANS_SB, 28, INK, anchor="m")
    txt(s, X0, 918, X1 - X0, 50, "A demo copy of a saved practice run. The real files are only read.", SANS, 22, INK2, anchor="m")
    return s


def slide_10(prs):
    s = new_slide(prs, 10, "status and limits", "Where it stands today")
    py, ph = 300, 560
    pw = (X1 - X0 - 56) / 2
    lcd(s, X0, py, pw, ph, "status panel")
    txt(s, X0 + 40, py + 22, pw - 80, 36, "status", MONO, 15, LCD_DIM, anchor="m", role="label")
    status = (
        ("on", "Simulator and PID built"),
        ("on", "Both searches built"),
        ("on", "Paired test harness built"),
        ("on", "Engineering checks recorded"),
        ("pending", "Rules not frozen yet"),
        ("off", "Final comparison pending"),  # canon b: no claim about attempts until the operator's Form 04
    )
    for i, (mark, label) in enumerate(status):
        y = py + 84 + i * 76
        if mark == "pending":
            lamp(s, X0 + 58, y + 30, 13, "on", RUN, RUN_EDGE)
        else:
            lamp(s, X0 + 58, y + 30, 13, mark, LCD_INK)
        txt(s, X0 + 92, y, pw - 130, 60, label, SANS_M, 24, LCD_INK, anchor="m")
    lx = X0 + pw + 56
    lcd(s, lx, py, pw, ph, "limits panel")
    txt(s, lx + 40, py + 22, pw - 80, 36, "limits", MONO, 15, LCD_DIM, anchor="m", role="label")
    limits = (
        "One state, no units",
        "No plasma, reactor or engine",
        "No hardware data",
        "Exact repeats: one computer",
        "Unseen cases kept apart by\na procedure, not a lock",
    )
    y = py + 84
    for label in limits:
        lines = label.count("\n") + 1
        box(s, lx + 50, y + 22, 16, 16, LCD_INK, None, 0, 0)
        txt(s, lx + 92, y, pw - 130, 60 * lines, label, SANS_M, 24, LCD_INK, line=1.0, anchor="m" if lines == 1 else "t")
        y += 76 if lines == 1 else 110
    txt(s, X0, 900, X1 - X0, 56, "Physical modeling and hardware data are future work.", SANS, 24, INK2, anchor="m")
    return s


def slide_11(prs, team: t.Team):
    s = new_slide(prs, 11, "next", "What comes next")
    txt(s, X0, 286, 800, 36, "the comparison", MONO, 15, INK2, anchor="m", role="label")
    steps = (
        "Freeze the rules",
        "Tune both searches, same budget",
        "Freeze the settings",
        "Run the unseen-case test once",
        "Report the outcome, whatever it shows",
    )
    for i, label in enumerate(steps):
        y = 334 + i * 58
        if i == 0:  # the single orange mark: the next step
            lamp(s, X0 + 16, y + 28, 13, "on", RUN, RUN_EDGE)
        else:
            lamp(s, X0 + 16, y + 28, 13, "off", INK)
        txt(s, X0 + 56, y, 850, 56, label, SANS_M, 24, INK, anchor="m")
    rx = 1040
    txt(s, rx, 286, X1 - rx, 36, "possible use", MONO, 15, INK2, anchor="m", role="label")
    txt(s, rx, 328, X1 - rx, 140, "Teaching how to compare tuning methods fairly. Still to be evaluated.", SANS_M, 24, INK, line=1.0)
    txt(s, rx, 470, X1 - rx, 36, "ask us about", MONO, 15, INK2, anchor="m", role="label")
    txt(s, rx, 512, X1 - rx, 110, "The feedback loop, the paired test or the file check.", SANS_M, 24, INK, line=1.0)

    by, bh = 636, 352
    lcd(s, X0, by, X1 - X0, bh, "team panel")
    txt(s, X0 + 40, by + 14, 1300, 36, f"team {team.name} · {team.team_id} · {team.country}", MONO, 15, LCD_DIM, anchor="m", role="label")
    qr = 204
    qx = X1 - 28 - qr
    # Members with the same affiliation and role share one column, as in the manuscript byline
    # (canon b: TEAM-ROSTER.md lines 13-17, Jury-Q29-Q30-EN-RU.md line 7).
    groups: list[tuple[list[str], str, str]] = []
    for m in team.members:
        if groups and groups[-1][1:] == (m.place, m.role):
            groups[-1][0].append(m.name)
        else:
            groups.append(([m.name], m.place, m.role))
    gap = 48
    col_w = (qx - X0 - 80 - gap * (len(groups) - 1)) / len(groups)
    gh = bh - 64 - (40 if team.ai_tools else 0)
    for i, (names, place, role) in enumerate(groups):
        # Elzhan, 9 Dec: readable from 5 m, so nothing in the panel below 24 pt
        paragraphs = [[(name, SANS_SB, 26, LCD_INK, 0)] for name in names]
        paragraphs += [[(place, SANS, 24, LCD_INK, 0)], [(role, SANS, 24, LCD_INK, 0)]]
        rich(s, X0 + 40 + i * (col_w + gap), by + 58, col_w, gh, paragraphs, line=1.0, name=f"team column {i + 1}")
    if team.ai_tools:
        txt(s, X0 + 40, by + bh - 50, qx - X0 - 80, 30, team.ai_tools, MONO, 12, LCD_DIM, anchor="m", name="AI tools", role="label")
    qy = by + (bh - qr) / 2
    if team.qr_ready:
        box(s, qx - 8, qy - 8, qr + 16, qr + 16, "FFFFFF", None, 0, 6, "QR backing")
        s.shapes.add_picture(str(t.QR_PNG), px(qx), px(qy), px(qr), px(qr))
    else:
        slot = box(s, qx, qy, qr, qr, None, None, 0, 6, "QR slot")
        d._line(slot, LCD_DIM, 2, "dash")
        txt(s, qx, qy, qr, qr, team.qr, MONO, 15, LCD_DIM, align="c", anchor="m", name="QR placeholder", role="label")
    return s


# ---------------------------------------------------------------- word counts
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’/-]*")
HOLE = re.compile(r"\[[^\]]*\]")


def count_slide(texts: list[str]) -> dict:
    title = len(WORD.findall(HOLE.sub(" ", texts[0])))
    body = sum(len(WORD.findall(HOLE.sub(" ", x))) for x in texts[1:])
    slots = sorted({slot for x in texts for slot in PLACEHOLDERS if slot in x})
    return {"title": title, "body": body, "slots": slots}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fonts", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--text-dir", required=True)
    parser.add_argument("--screenshot", required=True)
    parser.add_argument("--speech", default="")
    # the part of the 1920x1080 frame that holds the dashboard page (fractions: left, top, right, bottom)
    # the answer only: "Change detected", the mismatch line, the SHA-256 sentence and the Episode file / Reference rows
    parser.add_argument("--crop", default="0.1396,0.2778,0.3854,0.6685")
    args = parser.parse_args(argv)
    crop = tuple(float(v) for v in args.crop.split(","))

    team = t.load()
    d._font_dir = Path(args.fonts)
    d.FOOTER = FOOTER
    d.TOTAL = TOTAL
    prs = Presentation()
    prs.slide_width = px(d.W)
    prs.slide_height = px(d.H)
    slides = [
        slide_1(prs, team), slide_2(prs), slide_3(prs), slide_4(prs), slide_5(prs), slide_6(prs),
        slide_7(prs), slide_8(prs), slide_9(prs, Path(args.screenshot), crop, Path(args.out).parent), slide_10(prs),
        slide_11(prs, team),
    ]
    for slide, number in d._footers:
        d.add_footer(slide, number)
    if args.speech and Path(args.speech).exists():
        notes = d.speech_blocks(Path(args.speech))
        for number, slide in enumerate(slides, start=1):
            slide.notes_slide.notes_text_frame.text = notes.get(number, "")
    d.set_theme_fonts(prs)
    props = prs.core_properties
    props.title = "FusionMind · WISPO 2026 · v4"
    props.subject = t.SUBTITLE
    props.author = f"Team {team.name}"
    props.keywords = t.STATUS_LINE
    props.comments = "Built by v4/_tools/build_deck_v4.py from v4/_tools/TEAM.toml. Fonts: v4/slides/fonts."
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)

    text_dir = Path(args.text_dir)
    text_dir.mkdir(parents=True, exist_ok=True)
    lines = ["# On-screen text of the v4 slides (built from _tools/build_deck_v4.py)", ""]
    for number, texts in enumerate(d._slide_text, start=1):
        lines.append(f"## Slide {number}")
        lines.extend(f"- {x}" for x in texts)
        lines.append("")
    (text_dir / "slide-text.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    table = [
        "# Words on each slide (v4)",
        "",
        "Counted: every text a viewer reads. Not counted: the corner label, the footer, the page number,",
        "the numbers on the step keys and the drawings. A placeholder in square brackets is not counted.",
        "",
        "| Slide | Title | Body | Total | Placeholders |",
        "|---|---|---|---|---|",
    ]
    print("saved", out, "| slides:", len(slides))
    for number, texts in enumerate(d._slide_text, start=1):
        c = count_slide(texts)
        table.append(f"| {number} | {c['title']} | {c['body']} | {c['title'] + c['body']} | {', '.join(c['slots']) or 'none'} |")
        print(f"   slide {number:2d}: title {c['title']:2d}, body {c['body']:2d}, placeholders {len(c['slots'])}")
    table.append("")
    (text_dir / "word-counts.md").write_text("\n".join(table), encoding="utf-8", newline="\n")
    print("layout report:")
    problems = d.layout_report()
    print("   problems:", problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
