"""Build the FusionMind WISPO deck (10 slides, 16:9, editable shapes and text).

Layout is written on a 1920 x 1080 grid (1 px = 6350 EMU, 1 pt = 2 px).
Colours are the light theme of dashboard/ui/tokens.py. Fonts: Barlow and
Martian Mono (files in slides/fonts). Speaker notes come from
speech/Speech-3min.md, so the speech has one source.

The script also measures every text box with the real font files and prints
a layout report: overflow, tight lines, overlapping text, text outside the
margins, body text under 20 pt.

Usage: python build_deck.py <presentation folder> <package folder> [output.pptx]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

# ---------------------------------------------------------------- team (edit here)
# Names and roles shown on slides 1 and 10. Replace the text in square brackets.
TEAM_CODE = "KAZ-WISPO-2026-0001"
COUNTRY = "Kazakhstan"
SCHOOL = "[school, city]"
ROLES = (
    ("Sanzhar Kuralbay", "model, searches, test rules"),
    ("Yelzhan Turatbek", "dashboard, visual design"),
    ("[name]", "[role]"),
    ("[name]", "[role]"),
)

# ---------------------------------------------------------------- wording
TITLE_LINES = (
    "FusionMind: AI-Driven Optimization and",
    "Intelligent Control of Fusion Propulsion",
    "Systems for Deep Space Exploration",
)
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
STATUS = (
    "Research prototype",
    "No fusion or plasma simulation",
    "Controller tuners implemented",
    "Experiments pending",
)
FOOTER = "FusionMind · research prototype · experiments pending"

# ---------------------------------------------------------------- tokens (light theme)
BODY = "D9D9D5"
EDGE = "A3A4A0"
KEY = "E6E6E2"
KEY_DOWN = "C9C9C4"
BEZEL = "55575C"
INK = "1C1D20"
INK2 = "4A4C52"
LCD = "C3CAB5"
LCD_INK = "15180F"
LCD_DIM = "4A5040"
LCD_GRAT = "A3AC95"
BLUE = "1E3F9A"
RUN = "F05A0A"
RUN_EDGE = "B54000"

SANS = "Barlow"
SANS_M = "Barlow Medium"
SANS_SB = "Barlow SemiBold"
MONO = "Martian Mono SemiCond"
MONO_M = "Martian Mono SemiCond Medium"
FONT_FILES = {
    SANS: "Barlow-Regular.ttf",
    SANS_M: "Barlow-Medium.ttf",
    SANS_SB: "Barlow-SemiBold.ttf",
    MONO: "MartianMonoSemiCond-Regular.ttf",
    MONO_M: "MartianMonoSemiCond-Medium.ttf",
}

PX = 6350
W, H = 1920, 1080
X0, X1 = 112, 1808
TOTAL = 10
LINE = 1.2  # line box of both families: ascent 1.0 + descent 0.2 (hhea)

_metrics: dict[str, tuple[dict, dict, int]] = {}
_font_dir: Path | None = None
_slide_text: list[list[str]] = []
_checks: list[list[dict]] = []
_footers: list[tuple] = []


def px(value: float) -> Emu:
    return Emu(round(value * PX))


def rgb(code: str) -> RGBColor:
    return RGBColor.from_string(code)


# ---------------------------------------------------------------- text measuring
def _advance(ch: str, font: str) -> float:
    """Advance width of one character in em."""
    name = font if font in FONT_FILES else SANS
    if name not in _metrics:
        tt = TTFont(_font_dir / FONT_FILES[name])
        _metrics[name] = (tt.getBestCmap(), tt["hmtx"].metrics, tt["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[name]
    glyph = cmap.get(ord(ch), cmap[ord("n")])
    return hmtx[glyph][0] / upm


def text_width(text: str, font: str, size_pt: float, spc: int = 0) -> float:
    """Width of one line in grid px, from advance widths (no kerning)."""
    return sum(_advance(ch, font) * size_pt * 2 + spc / 100 * 2 for ch in text)


def _wrap(runs, max_w: float) -> list[float]:
    """Greedy word wrap of one paragraph. Returns the width of each line."""
    words: list[float] = []
    spaces: list[float] = []
    current = 0.0
    for item in runs:
        text, font, size = item[0], item[1], item[2]
        spc = item[4] if len(item) > 4 and item[4] else 0
        for ch in text:
            if ch == " ":
                words.append(current)
                spaces.append(text_width(" ", font, size, spc))
                current = 0.0
            else:
                current += text_width(ch, font, size, spc)
    words.append(current)
    lines: list[float] = []
    line = words[0]
    for word, space in zip(words[1:], spaces):
        if line + space + word > max_w and line > 0:
            lines.append(line)
            line = word
        else:
            line += space + word
    lines.append(line)
    return lines


def _measure(x, y, w, h, paragraphs, align, anchor, line, role, label):
    spacing = line or 1.0
    widths: list[float] = []
    heights: list[float] = []
    sizes: list[float] = []
    for runs in paragraphs:
        size = max(item[2] for item in runs)
        for width in _wrap(runs, w):
            widths.append(width)
            heights.append(size * 2 * LINE * spacing)
            sizes.append(size)
    block_h = sum(heights)
    block_w = max(widths)
    top = {"t": y, "m": y + (h - block_h) / 2, "b": y + h - block_h}[anchor]
    left = {"l": x, "c": x + (w - block_w) / 2, "r": x + w - block_w}[align]
    em_first, em_last = sizes[0] * 2, sizes[-1] * 2
    _checks[-1].append(
        {
            "label": label,
            "box": (x, y, w, h),
            "lines": len(widths),
            "widest": block_w,
            "ink": (left, top + 0.26 * em_first * spacing, left + block_w, top + block_h - 0.14 * em_last),
            "size": min(item[2] for runs in paragraphs for item in runs if item[0].strip()),
            "role": role,
        }
    )


def layout_report() -> int:
    problems = 0
    for number, items in enumerate(_checks, start=1):
        notes: list[str] = []
        for item in items:
            x, y, w, h = item["box"]
            left, top, right, bottom = item["ink"]
            name = item["label"][:44]
            if item["widest"] > w + 1:
                notes.append(f"WIDE   {name!r}: line {item['widest']:.0f} px in a {w:.0f} px box")
            elif item["widest"] > w * 0.97 and item["lines"] == 1:
                notes.append(f"tight  {name!r}: {item['widest']:.0f} of {w:.0f} px")
            if bottom - top > h + 1:
                notes.append(f"TALL   {name!r}: ink {bottom - top:.0f} px in a {h:.0f} px box ({item['lines']} lines)")
            if left < X0 - 1 or right > X1 + 1 or top < 40 or bottom > 1050:
                notes.append(f"MARGIN {name!r}: ink {left:.0f},{top:.0f} .. {right:.0f},{bottom:.0f}")
            if item["role"] == "body" and item["size"] < 20:
                notes.append(f"SMALL  {name!r}: {item['size']} pt body text")
        for i, a in enumerate(items):
            for b in items[i + 1 :]:
                al, at, ar, ab = a["ink"]
                bl, bt, br, bb = b["ink"]
                if al < br - 2 and bl < ar - 2 and at < bb - 2 and bt < ab - 2:
                    notes.append(f"OVERLAP {a['label'][:30]!r} x {b['label'][:30]!r}")
        problems += sum(1 for n in notes if not n.startswith("tight"))
        for note in notes:
            print(f"   slide {number:2d}: {note}")
    return problems


# ---------------------------------------------------------------- drawing helpers
def _strip_style(shape) -> None:
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)


def _line(shape, color: str | None, width_px: float, dash: str | None = None) -> None:
    if color is None:
        shape.line.fill.background()
        return
    shape.line.color.rgb = rgb(color)
    shape.line.width = px(width_px)
    if dash:
        ln = shape.line._get_or_add_ln()
        ln.append(ln.makeelement(qn("a:prstDash"), {"val": dash}))


def box(slide, x, y, w, h, fill: str | None, line: str | None = None, lw: float = 0, radius: float = 0, name: str = ""):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, px(x), px(y), px(w), px(h))
    _strip_style(shape)
    if radius:
        shape.adjustments[0] = min(0.5, radius / min(w, h))
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    _line(shape, line, lw)
    if name:
        shape.name = name
    return shape


def oval(slide, cx, cy, r, fill: str | None, line: str | None = None, lw: float = 0, name: str = ""):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, px(cx - r), px(cy - r), px(2 * r), px(2 * r))
    _strip_style(shape)
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    _line(shape, line, lw)
    if name:
        shape.name = name
    return shape


def seg(slide, x1, y1, x2, y2, color: str = INK, lw: float = 3, arrow: bool = False, dash: str | None = None):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2))
    _strip_style(shape)
    shape.line.color.rgb = rgb(color)
    shape.line.width = px(lw)
    ln = shape.line._get_or_add_ln()
    ln.set("cap", "flat" if (dash or arrow) else "sq")
    if dash:
        ln.append(ln.makeelement(qn("a:prstDash"), {"val": dash}))
    if arrow:
        ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "lg", "len": "lg"}))
    return shape


def path(slide, points, color: str = INK, lw: float = 3, arrow: bool = True):
    """A line through the points; the arrowhead sits on the last segment."""
    for i in range(len(points) - 1):
        (x1, y1), (x2, y2) = points[i], points[i + 1]
        seg(slide, x1, y1, x2, y2, color, lw, arrow=arrow and i == len(points) - 2)


def lamp(slide, cx, cy, r, state: str, color: str = INK, ring: str | None = None):
    """on = filled, half = left half filled, off = ring only."""
    ring = ring or color
    if state == "on":
        return oval(slide, cx, cy, r, color, ring, 3)
    oval(slide, cx, cy, r, None, ring, 3)
    if state == "half":
        shape = slide.shapes.add_shape(MSO_SHAPE.PIE, px(cx - r), px(cy - r), px(2 * r), px(2 * r))
        _strip_style(shape)
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(color)
        shape.line.fill.background()
        geom = shape._element.spPr.find(qn("a:prstGeom"))
        av = geom.find(qn("a:avLst"))
        if av is None:
            av = geom.makeelement(qn("a:avLst"), {})
            geom.append(av)
        for child in list(av):
            av.remove(child)
        av.append(av.makeelement(qn("a:gd"), {"name": "adj1", "fmla": "val 5400000"}))
        av.append(av.makeelement(qn("a:gd"), {"name": "adj2", "fmla": "val 16200000"}))
    return None


def lcd(slide, x, y, w, h, name: str = "panel"):
    return box(slide, x, y, w, h, LCD, BEZEL, 6, 14, name)


def keycap(slide, x, y, size, text, pt):
    box(slide, x, y, size, size, KEY, INK, 3, 8)
    txt(slide, x, y, size, size, text, MONO_M, pt, INK, align="c", anchor="m", record=False, role="label")


ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
ANCHOR = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}


def _fill_text(shape, x, y, w, h, paragraphs, align, anchor, line, record, role):
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = ANCHOR[anchor]
    for i, runs in enumerate(paragraphs):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.alignment = ALIGN[align]
        if line:
            para.line_spacing = line
        for item in runs:
            text, font, size, color = item[:4]
            run = para.add_run()
            run.text = text
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = False
            run.font.color.rgb = rgb(color)
            r_pr = run._r.get_or_add_rPr()
            r_pr.set("lang", "en-US")
            if len(item) > 4 and item[4]:
                r_pr.set("spc", str(item[4]))
            if font in (MONO, MONO_M):
                latin = r_pr.find(qn("a:latin"))
                if latin is not None:
                    latin.set("pitchFamily", "49")
    joined = " ".join("".join(item[0] for item in runs) for runs in paragraphs).strip()
    _measure(x, y, w, h, paragraphs, align, anchor, line, role, joined)
    if record and joined:
        _slide_text[-1].append(joined)


def rich(slide, x, y, w, h, paragraphs, align: str = "l", anchor: str = "t", line: float | None = None, record: bool = True, name: str = "", role: str = "body"):
    """paragraphs: list of lists of (text, font, size_pt, colour[, tracking])."""
    shape = slide.shapes.add_textbox(px(x), px(y), px(w), px(h))
    if name:
        shape.name = name
    _fill_text(shape, x, y, w, h, paragraphs, align, anchor, line, record, role)
    return shape


def txt(slide, x, y, w, h, text, font, size, color, align: str = "l", anchor: str = "t", line: float | None = None, spc: int = 0, record: bool = True, name: str = "", role: str = "body"):
    paragraphs = [[(part, font, size, color, spc)] for part in text.split("\n")]
    return rich(slide, x, y, w, h, paragraphs, align, anchor, line, record, name, role)


# ---------------------------------------------------------------- slide frame
def new_slide(prs, number: int, kicker: str | None, title: str, title_size: float = 56, title_box=(X0, 112, X1 - X0, 250), title_line: float = 0.92, footer: bool = True):
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # "Title Only": a real title for navigation
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(BODY)
    _slide_text.append([])
    _checks.append([])
    if kicker:
        rich(
            slide, X0, 60, 900, 46,
            [[(f"{number:02d}", MONO_M, 15, INK), ("   " + kicker, SANS_M, 19, INK2)]],
            anchor="m", record=False, name="kicker", role="label",
        )
    x, y, w, h = title_box
    holder = slide.shapes.title
    holder.left, holder.top, holder.width, holder.height = px(x), px(y), px(w), px(h)
    holder.name = "title"
    paragraphs = [[(part, SANS_SB, title_size, INK, 0)] for part in title.split("\n")]
    _fill_text(holder, x, y, w, h, paragraphs, "l", "t", title_line, True, "title")
    if footer:
        _footers.append((slide, number))
    return slide


def add_footer(slide, number: int) -> None:
    """Drawn after the slide content, so a screen reader meets the content first."""
    _checks.append([])
    seg(slide, X0, 1004, X1, 1004, EDGE, 2)
    txt(slide, X0, 1016, 1200, 34, FOOTER, MONO, 13, INK2, anchor="m", record=False, name="footer status", role="label")
    txt(slide, X1 - 200, 1016, 200, 34, f"{number:02d} / {TOTAL:02d}", MONO, 13, INK2, align="r", anchor="m", record=False, name="slide number", role="label")
    _checks.pop()


# ---------------------------------------------------------------- slides
def slide_1(prs):
    s = new_slide(
        prs, 1, None, "\n".join(TITLE_LINES), title_size=44,
        title_box=(X0, 170, X1 - X0, 312), title_line=0.96, footer=False,
    )
    txt(s, X0, 104, 1400, 40, f"WISPO 2026 · team {TEAM_CODE}", MONO_M, 15, INK2, anchor="m", name="event and team code", role="label")
    txt(s, X0, 494, X1 - X0, 60, SUBTITLE, SANS, 24, INK, anchor="m", name="subtitle")

    # status panel: four lamps, the pending one is the single orange mark
    lcd(s, X0, 596, X1 - X0, 216, "status panel")
    txt(s, X0 + 40, 616, 600, 36, "status today", MONO, 15, LCD_DIM, anchor="m", role="label")
    cells = ((0, 0, STATUS[0], "on"), (0, 1, STATUS[1], "on"), (1, 0, STATUS[2], "on"), (1, 1, STATUS[3], "pending"))
    for col, row, label, state in cells:
        cx = X0 + 54 + col * 830
        cy = 692 + row * 64
        if state == "on":
            lamp(s, cx, cy, 13, "on", LCD_INK)
        else:
            lamp(s, cx, cy, 13, "on", RUN, RUN_EDGE)
        txt(s, cx + 36, cy - 32, 740, 64, label, SANS_M, 26, LCD_INK, anchor="m")

    names = " · ".join(name for name, _ in ROLES)
    txt(s, X0, 860, X1 - X0, 68, names, SANS_M, 28, INK, anchor="m", name="team names")
    txt(s, X0, 930, X1 - X0, 40, f"{SCHOOL} · {COUNTRY}", MONO, 15, INK2, anchor="m", name="school and country", role="label")
    return s


def slide_2(prs):
    s = new_slide(prs, 2, "why it matters", "The title names the direction.\nThis study is one early step.")
    txt(s, X0, 380, X1 - X0, 72, "A fair test for controller tuning, on a simplified model.", SANS, 30, INK, anchor="m")

    lcd(s, X0, 496, X1 - X0, 400, "unfair ways panel")
    txt(s, X0 + 44, 518, 1200, 36, "three unfair ways to win", MONO, 15, LCD_DIM, anchor="m", role="label")
    items = ("More tries", "A test it has\nalready seen", "A file changed\nafterwards")
    col_w = (X1 - X0 - 88) / 3
    for i, label in enumerate(items):
        cx = X0 + 44 + i * col_w
        if i:
            seg(s, cx - 22, 580, cx - 22, 864, LCD_GRAT, 2)
        txt(s, cx, 570, 200, 136, str(i + 1), MONO_M, 56, LCD_INK, anchor="m", record=False, role="label")
        txt(s, cx, 716, col_w - 44, 156, label, SANS_M, 32, LCD_INK, line=0.98)
    return s


def slide_3(prs):
    s = new_slide(prs, 3, "the question", "Which search finds better\ncontroller settings?")

    # left: a controller with three settings, drawn as three faders
    box(s, X0, 400, 700, 400, KEY, BEZEL, 3, 16, "controller body")
    txt(s, X0 + 36, 420, 560, 36, "controller", MONO, 15, INK2, anchor="m", role="label")
    knobs = (0.30, 0.62, 0.45)
    for i, level in enumerate(knobs):
        fx = X0 + 180 + i * 170
        box(s, fx - 9, 486, 18, 230, KEY_DOWN, EDGE, 2, 9)
        for tick in range(6):
            ty = 496 + tick * 42
            seg(s, fx + 30, ty, fx + 46, ty, EDGE, 2)
        ky = 486 + (1 - level) * 230
        box(s, fx - 44, ky - 17, 88, 34, BODY, INK, 3, 6, f"fader {i + 1}")
        seg(s, fx - 26, ky, fx + 26, ky, INK, 3)
        txt(s, fx - 60, 730, 120, 50, "PID"[i], MONO_M, 20, INK, align="c", anchor="m", record=False, role="label")
    txt(s, X0, 818, 700, 60, "A PID controller: three settings", SANS, 24, INK2, anchor="m")

    # right: the two searches and the conditions
    rx = 900
    rows = (("A", "Grid search", INK), ("B", "Cross-entropy search", BLUE))
    for i, (tag, label, color) in enumerate(rows):
        y = 400 + i * 140
        box(s, rx, y, X1 - rx, 116, KEY, BEZEL, 3, 12, f"search {tag}")
        box(s, rx + 20, y + 20, 76, 76, color, None, 0, 8)
        txt(s, rx + 20, y + 20, 76, 76, tag, MONO_M, 28, KEY, align="c", anchor="m", record=False, role="label")
        txt(s, rx + 124, y, X1 - rx - 144, 116, label, SANS_SB, 38, INK, anchor="m")
    txt(
        s, rx, 692, X1 - rx, 160,
        "Same number of tries.\nJudged on cases neither has seen.",
        SANS, 30, INK, line=1.05,
    )
    return s


def slide_4(prs):
    s = new_slide(prs, 4, "the model", "One model, one feedback loop")
    y = 452  # centre line of the forward path
    bw, bh = 340, 150
    by = y - bh / 2
    # input and comparison
    oval(s, 190, y, 9, BODY, INK, 3)
    txt(s, 110, y - 88, 160, 54, "target", SANS_M, 22, INK, align="c", anchor="m")
    oval(s, 330, y, 28, BODY, INK, 3, "compare")
    seg(s, 310, y - 20, 350, y + 20, INK, 3)
    seg(s, 310, y + 20, 350, y - 20, INK, 3)
    txt(s, 280, y + 28, 36, 54, "−", SANS_M, 24, INK, align="c", anchor="m", record=False, role="label")
    blocks = (
        (430, "controller", "three settings"),
        (850, "limit + delay", "on the command"),
        (1270, "model", "one equation"),
    )
    for bx, label, sub in blocks:
        box(s, bx, by, bw, bh, KEY, INK, 3, 0, label)
        txt(s, bx, by + 16, bw, 66, label, SANS_SB, 26, INK, align="c", anchor="m")
        txt(s, bx, by + 82, bw, 52, sub, SANS, 20, INK2, align="c", anchor="m")
    # forward path
    seg(s, 199, y, 300, y, INK, 3, arrow=True)
    seg(s, 358, y, 428, y, INK, 3, arrow=True)
    seg(s, 430 + bw, y, 848, y, INK, 3, arrow=True)
    seg(s, 850 + bw, y, 1268, y, INK, 3, arrow=True)
    seg(s, 1270 + bw, y, 1800, y, INK, 3, arrow=True)
    txt(s, 1630, y - 88, 170, 54, "output", SANS_M, 22, INK, align="c", anchor="m")
    # disturbance
    seg(s, 1440, 292, 1440, by - 3, INK, 3, arrow=True)
    txt(s, 1464, 282, 300, 54, "disturbance", SANS_M, 22, INK, anchor="m")
    # feedback path with measurement noise
    fy = 664
    oval(s, 1710, y, 7, INK)
    oval(s, 1020, fy, 28, BODY, INK, 3, "noise enters")
    path(s, [(1710, y), (1710, fy), (1050, fy)])
    seg(s, 1000, fy - 20, 1040, fy + 20, INK, 3)
    seg(s, 1000, fy + 20, 1040, fy - 20, INK, 3)
    path(s, [(992, fy), (330, fy), (330, y + 30)])
    seg(s, 1020, 762, 1020, fy + 30, INK, 3, arrow=True)
    txt(s, 1044, 724, 200, 54, "noise", SANS_M, 22, INK, anchor="m")
    txt(s, 430, fy - 62, 400, 54, "measurement", SANS_M, 22, INK2, anchor="m")

    # the equation, exactly as in the technical document
    lcd(s, X0, 800, X1 - X0, 92, "equation panel")
    rich(
        s, X0, 800, X1 - X0, 92,
        [[
            ("x[k+1] = x[k] + ", MONO, 26, LCD_INK),
            ("α", "Arial", 28, LCD_INK),
            ("·(K·u_eff[k] − x[k]) + w[k]", MONO, 26, LCD_INK),
        ]],
        align="c", anchor="m", name="equation",
    )
    txt(
        s, X0, 908, X1 - X0, 60,
        "No plasma, reactor or engine is simulated. All values are dimensionless.",
        SANS, 24, INK2, anchor="m",
    )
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
        txt(s, x + 36, py + 394, pw - 72, 34, "schematic · not data", MONO, 13, LCD_DIM, anchor="m", role="label")
    # A: 16 evenly spaced tries
    for i in range(4):
        for j in range(4):
            oval(s, left + ax + aw * (0.125 + i * 0.25), py + ay + ah * (0.125 + j * 0.25), 11, LCD_INK)
    # B: 16 tries in three rounds that close in (hand-placed, not computed)
    rounds = (
        ((0.47, 0.50), 0.46, ((0.10, 0.30), (0.22, 0.80), (0.40, 0.14), (0.62, 0.88), (0.80, 0.24), (0.90, 0.66)), "off"),
        ((0.56, 0.47), 0.27, ((0.38, 0.46), (0.50, 0.70), (0.58, 0.26), (0.70, 0.60), (0.74, 0.36)), "half"),
        ((0.60, 0.46), 0.11, ((0.555, 0.40), (0.57, 0.55), (0.61, 0.46), (0.645, 0.36), (0.65, 0.54)), "on"),
    )
    for (cx, cy), radius, dots, state in rounds:
        rx_, ry_ = radius * aw * 0.62, radius * ah * 1.05
        shape = s.shapes.add_shape(
            MSO_SHAPE.OVAL,
            px(right + ax + cx * aw - rx_), px(py + ay + cy * ah - ry_), px(2 * rx_), px(2 * ry_),
        )
        _strip_style(shape)
        shape.fill.background()
        _line(shape, BLUE, 2.5, "dash")
        for dx, dy in dots:
            lamp(s, right + ax + dx * aw, py + ay + dy * ah, 11, state, BLUE)

    # the single orange mark: both sides get the same budget
    mid = (left + pw + right) / 2
    cy = py + ay + ah / 2
    oval(s, mid, cy, 46, RUN, RUN_EDGE, 3, "equal budget")
    txt(s, mid - 50, cy - 56, 100, 106, "=", SANS_SB, 44, INK, align="c", anchor="m", record=False, role="label")

    rows = ("Same tries", "Same inputs", "Same score")
    for i, label in enumerate(rows):
        x = X0 + i * (X1 - X0) / 3
        box(s, x, 830, 20, 20, INK, None, 0, 0)
        txt(s, x + 40, 806, 480, 68, label, SANS_M, 28, INK, anchor="m")
    return s


def slide_6(prs):
    s = new_slide(prs, 6, "the order", "Rules before results")
    steps = ("Fix the\nrules", "Tune both\nsearches", "Fix the\nsettings", "Test once, on\nunseen cases")
    pitch = (X1 - X0) / 4
    # where the project is today: the single orange mark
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


def slide_7(prs):
    s = new_slide(prs, 7, "what already works", "Three checks already work")
    py, ph = 290, 496
    lcd(s, X0, py, X1 - X0, ph, "readouts")
    col_w = (X1 - X0) / 3
    for i in (1, 2):
        seg(s, X0 + i * col_w, py + 40, X0 + i * col_w, py + ph - 40, LCD_GRAT, 2)
    columns = (
        ("test suite", "331", "automated tests pass"),
        ("file check", "1", "added blank line\nis caught"),
        ("repeat check", "3/3", "synthetic run pairs\nmatch, byte for byte"),
    )
    for i, (label, readout, caption) in enumerate(columns):
        c = X0 + i * col_w + 48
        txt(s, c, py + 28, col_w - 96, 38, label, MONO, 15, LCD_DIM, anchor="m", role="label")
        txt(s, c, py + 76, col_w - 96, 240, readout, MONO_M, 100, LCD_INK, anchor="m")
        txt(s, c, py + 336, col_w - 96, 124, caption, SANS_M, 24, LCD_INK)
    txt(s, X0, 816, X1 - X0, 60, "Exact repeats are shown on one computer only.", SANS, 24, INK2, anchor="m")
    return s


def slide_8(prs, package: Path):
    s = new_slide(prs, 8, "live demo", "Live demo: 90 seconds, offline")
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
    _slide_text[-1].append("[screenshot: legacy-disturbance.png from the offline demo]")
    txt(s, ix - 12, iy + ih + 24, iw + 24, 46, "legacy demo · illustrative · not evidence", MONO_M, 18, INK, anchor="m", role="label")

    rx = ix + iw + 12 + 56
    rw = X1 - rx
    steps = ("Step to a new target", "Temporary disturbance", "File check", "Repeat check")
    for i, label in enumerate(steps):
        y = 290 + i * 104
        keycap(s, rx, y, 64, str(i + 1), 22)
        txt(s, rx + 86, y, rw - 86, 64, label, SANS_M, 24, INK, anchor="m")
    txt(s, rx, 732, rw, 112, "Runs from a local file,\nno internet.", SANS, 22, INK2)
    return s


def slide_9(prs):
    s = new_slide(prs, 9, "status and limits", "Where it stands today")
    py, ph = 290, 290
    lcd(s, X0, py, X1 - X0, ph, "status panel")
    txt(s, X0 + 40, py + 20, 600, 36, "status", MONO, 15, LCD_DIM, anchor="m", role="label")
    rows = (
        ("on", "Test bench", "built"),
        ("half", "Comparison rules", "written, not signed"),
        ("off", "Tuned settings", "not fixed"),
        ("pending", "Final comparison", "not run"),
    )
    cell = (X1 - X0 - 80) / 4
    for i, (state, label, value) in enumerate(rows):
        x = X0 + 40 + i * cell
        if state == "pending":  # the single orange mark
            lamp(s, x + 14, py + 90, 14, "off", RUN, RUN_EDGE)
            oval(s, x + 14, py + 90, 5, RUN, None, 0)
        else:
            lamp(s, x + 14, py + 90, 14, state, LCD_INK)
        txt(s, x, py + 112, cell - 16, 62, label, SANS_M, 24, LCD_INK, anchor="m")
        txt(s, x, py + 166, cell - 16, 52, value, SANS, 21, LCD_DIM, anchor="m")
    txt(
        s, X0 + 40, py + 240, X1 - X0 - 80, 32,
        "team sign-off so far: project start, foundation", MONO, 13, LCD_DIM, anchor="m", role="label",
    )

    limits = (
        ("model", "One simplified equation, no units"),
        ("repeats", "Exact on one computer only"),
        ("test cases", "Guarded by procedure, not a lock"),
        ("future work", "Plasma, nozzle, heat, structure"),
    )
    half = (X1 - X0 - 56) / 2
    for i, (label, value) in enumerate(limits):
        x = X0 + (i % 2) * (half + 56)
        y = 618 + (i // 2) * 112
        seg(s, x, y, x + half, y, EDGE, 2)
        txt(s, x, y + 10, half, 34, label, MONO, 14, INK2, anchor="m", role="label")
        txt(s, x, y + 42, half, 62, value, SANS, 26, INK, anchor="m")

    txt(s, X0, 862, X1 - X0, 96, "No winner yet. No performance claim.", SANS_SB, 40, INK, anchor="m")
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

    lx = 1140
    rows = len(ROLES)
    lcd(s, lx, 290, X1 - lx, 76 + rows * 112 + 4, "team panel")
    txt(s, lx + 36, 310, X1 - lx - 72, 36, f"team · {TEAM_CODE}", MONO, 14, LCD_DIM, anchor="m", role="label")
    for i, (name, role) in enumerate(ROLES):
        y = 364 + i * 112
        if i:
            seg(s, lx + 36, y - 6, X1 - 36, y - 6, LCD_GRAT, 2)
        txt(s, lx + 36, y + 4, X1 - lx - 72, 54, name, SANS_SB, 25, LCD_INK, anchor="m")
        txt(s, lx + 36, y + 54, X1 - lx - 72, 46, role, SANS, 20, LCD_DIM, anchor="m")

    box(s, X0, 884, 28, 28, RUN, RUN_EDGE, 3, 0, "closing mark")
    txt(s, X0 + 56, 844, 1500, 108, "Thank you. Questions are welcome.", SANS_SB, 44, INK, anchor="m")
    return s


# ---------------------------------------------------------------- notes from the speech
def speech_blocks(path: Path) -> dict[int, str]:
    notes: dict[int, list[str]] = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"## Slide (\d+)", line)
        if match:
            current = int(match.group(1))
            notes[current] = []
        elif line.startswith("## "):
            current = None
        elif current is not None and line.strip():
            notes[current].append(line[2:] if line.startswith("> ") else line)
    return {number: "\n\n".join(lines) for number, lines in notes.items()}


def set_theme_fonts(prs) -> None:
    """New text typed in PowerPoint should start in the deck's fonts, not Calibri."""
    seen = set()
    masters = [prs.slide_masters[0].part]
    for part in masters:
        for rel in part.rels.values():
            if rel.reltype != RT.THEME or rel.target_part.partname in seen:
                continue
            theme = rel.target_part
            seen.add(theme.partname)
            xml = theme.blob.decode("utf-8")
            xml = re.sub(
                r'(<a:majorFont>\s*<a:latin typeface=")[^"]*(")', rf"\g<1>{SANS_SB}\g<2>", xml, count=1
            )
            xml = re.sub(
                r'(<a:minorFont>\s*<a:latin typeface=")[^"]*(")', rf"\g<1>{SANS}\g<2>", xml, count=1
            )
            theme._blob = xml.encode("utf-8")


def main(root: str, package: str, out_path: str | None = None) -> None:
    global _font_dir
    base = Path(root)
    _font_dir = base / "slides" / "fonts"
    prs = Presentation()
    prs.slide_width = px(W)
    prs.slide_height = px(H)
    builders = (slide_1, slide_2, slide_3, slide_4, slide_5, slide_6, slide_7, None, slide_9, slide_10)
    slides = []
    for builder in builders:
        slides.append(slide_8(prs, Path(package)) if builder is None else builder(prs))
    for slide, number in _footers:
        add_footer(slide, number)
    notes = speech_blocks(base / "speech" / "Speech-3min.md")
    for number, slide in enumerate(slides, start=1):
        slide.notes_slide.notes_text_frame.text = notes.get(number, "")
    set_theme_fonts(prs)
    props = prs.core_properties
    props.title = "FusionMind · WISPO 2026"
    props.subject = SUBTITLE
    props.author = "Team FusionMind"
    props.keywords = "research prototype; experiments pending"
    props.comments = "Built by scratch/tools/build_deck.py. Fonts: slides/fonts."
    out = Path(out_path) if out_path else base / "scratch" / "build" / "FusionMind-WISPO.pptx"
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)

    lines = []
    for number, texts in enumerate(_slide_text, start=1):
        lines.append(f"## Slide {number}")
        lines.extend(f"- {t}" for t in texts)
        lines.append("")
    (base / "scratch" / "slide-text.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("saved", out, "| slides:", len(slides))
    word = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’/-]*")
    for number, texts in enumerate(_slide_text, start=1):
        title_words = len(word.findall(texts[0]))
        body_words = sum(len(word.findall(t)) for t in texts[1:] if not t.startswith("["))
        print(f"   slide {number:2d}: title {title_words:2d} words, body {body_words:2d} words")
    print("layout report:")
    problems = layout_report()
    print("   problems:", problems)


if __name__ == "__main__":
    main(*sys.argv[1:4])
