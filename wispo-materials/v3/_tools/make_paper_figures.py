"""Draw the six figures of the paper as vector SVG files (standard library only).

Usage:
    python -B make_paper_figures.py [--out <folder>] [--explore <folder with the illustration files>]

Defaults: --out ../paper/figures, --explore build/explore/illustration (both next to this file).

Figures 1 to 4 are schematics and hold no data. Figures 5 and 6 are drawn from the files of the
exploratory illustration (search_trace.csv, model_response.csv and their JSON summaries). They are
drawn only if the top line of the CSV file carries the label `exploratory · dev split · not evidence`;
the same label is written inside each picture. If a file is missing, a framed "figure pending" box is
written instead, so the paper still builds; run this script again when the files exist.

Every picture is 628 units wide and is meant to be shown 166 mm wide, so one unit is one CSS pixel.
The pictures name the fonts Barlow and Martian Mono SemiCond; the paper's HTML file carries them.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import random
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = 628
WIDTH_MM = 166
INK, INK2, EDGE, PALE = "#1C1D20", "#4A4C52", "#A3A4A0", "#EEEEEA"
ACCENT, ACCENT_TEXT = "#F05A0A", "#B54000"
LABEL = "exploratory · dev split · not evidence"

# Advance widths per 1000 units of the font size, ASCII 32 to 126 (measured once from the kit fonts).
_REGULAR = (
    200,319,263,659,559,848,658,132,261,261,397,500,264,394,278,400,565,350,536,515,551,514,515,473,521,521,
    339,311,500,500,500,461,827,607,627,607,618,605,568,613,654,259,577,611,568,715,676,622,592,576,612,584,
    569,648,589,878,589,567,549,380,400,380,450,484,195,511,546,520,546,533,356,535,539,255,245,501,230,827,
    539,545,552,552,364,481,364,536,475,721,477,461,445,302,166,302,501,
)
_SEMIBOLD = (
    200,335,325,677,567,833,688,155,316,316,398,491,265,404,273,447,568,353,551,531,585,530,529,488,533,527,
    355,314,491,491,491,500,821,648,622,608,618,592,563,613,637,262,581,620,571,715,669,621,595,587,613,591,
    579,636,610,878,616,599,554,403,447,403,465,509,219,522,559,531,559,541,376,549,544,255,251,522,239,829,
    544,556,563,563,376,493,374,541,504,761,516,489,455,350,190,350,522,
)
_EXTRA = {"·": 220, "−": 500, "–": 460, "—": 680, "×": 430, "≤": 500, "≥": 500, "…": 800, "’": 160}
MONO_ADVANCE = 650


def text_width(text: str, size: float, bold: bool = False, mono: bool = False) -> float:
    if mono:
        return len(text) * MONO_ADVANCE * size / 1000
    table = _SEMIBOLD if bold else _REGULAR
    total = 0
    for ch in text:
        code = ord(ch)
        total += table[code - 32] if 32 <= code <= 126 else _EXTRA.get(ch, 560)
    return total * size / 1000


SIZES = {"pf-t": 11.5, "pf-s": 10.2, "pf-m": 8.2}
STYLE = (
    ".pf-t{font-family:Barlow,'Segoe UI',Arial,sans-serif;font-size:11.5px;fill:" + INK + "}"
    ".pf-s{font-family:Barlow,'Segoe UI',Arial,sans-serif;font-size:10.2px;fill:" + INK + "}"
    ".pf-b{font-weight:600}"
    ".pf-g{fill:" + INK2 + "}"
    ".pf-a{fill:" + ACCENT_TEXT + "}"
    ".pf-m{font-family:'Martian Mono SemiCond',Consolas,monospace;font-size:8.2px;fill:" + INK2 + "}"
)


class Svg:
    """A small collector of SVG elements for one figure."""

    def __init__(self, key: str, height: float, label: str):
        self.key, self.height, self.label = key, height, label
        self.parts: list[str] = []

    def add(self, element: str) -> None:
        self.parts.append(element)

    def text(self, x, y, text, cls="pf-t", anchor="start", bold=False, tone="", limit=None, rotate=False):
        classes = cls + (" pf-b" if bold else "") + (f" pf-{tone}" if tone else "")
        if limit is not None:
            width = text_width(text, SIZES[cls], bold=bold, mono=cls == "pf-m")
            if width > limit:
                raise SystemExit(f"{self.key}: the label {text!r} is {width:.0f} wide, the room is {limit:.0f}")
        turn = f' transform="rotate(-90 {x:.1f} {y:.1f})"' if rotate else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{classes}" text-anchor="{anchor}"{turn}>{escape(text)}</text>')

    def line(self, x1, y1, x2, y2, stroke=INK, width=1.1, dash="", arrow=""):
        extra = (f' stroke-dasharray="{dash}"' if dash else "") + self._marker(arrow)
        self.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
            f'stroke-width="{width}"{extra}/>'
        )

    def path(self, points, stroke=INK, width=1.1, dash="", arrow="", join="miter"):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
        extra = (f' stroke-dasharray="{dash}"' if dash else "") + self._marker(arrow)
        self.add(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linejoin="{join}"{extra}/>'
        )

    def rect(self, x, y, w, h, stroke=INK, width=1.1, fill="none", dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"{extra}/>'
        )

    def circle(self, x, y, r, stroke=INK, width=1.1, fill="none"):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def _marker(self, arrow: str) -> str:
        if not arrow:
            return ""
        return f' marker-end="url(#{self.key}-arrow{"-a" if arrow == "accent" else ""})"'

    def render(self) -> str:
        height_mm = self.height * WIDTH_MM / W
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.height:g}" width="{WIDTH_MM}mm" '
            f'height="{height_mm:.1f}mm" role="img" aria-label="{escape(self.label)}">'
        )
        markers = "".join(
            f'<marker id="{self.key}-arrow{suffix}" viewBox="0 0 10 10" refX="9.2" refY="5" markerWidth="6.5" '
            f'markerHeight="6.5" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="{colour}"/></marker>'
            for suffix, colour in (("", INK), ("-a", ACCENT))
        )
        return f"{head}<style>{STYLE}</style><defs>{markers}</defs>" + "".join(self.parts) + "</svg>\n"


# ---------------------------------------------------------------- figure 1: the loop
def figure_loop() -> Svg:
    s = Svg("f1", 136, "The feedback loop: controller, limit and delay, model, disturbance and noise")
    cy, feedback = 48, 100
    s.text(4, cy - 8, "target r")
    s.line(4, cy, 79, cy, arrow="ink")
    s.circle(88, cy, 9)
    s.text(72, cy - 6, "+", cls="pf-s")
    s.text(97, cy + 22, "−", cls="pf-s")
    s.line(97, cy, 130, cy, arrow="ink")
    s.text(113, cy - 7, "error", cls="pf-s", anchor="middle", tone="g")
    s.rect(130, cy - 26, 142, 52, stroke=ACCENT, width=1.6)
    s.text(201, cy - 3, "Controller (PID)", anchor="middle", bold=True, limit=130)
    s.text(201, cy + 13, "three gains: Kp, Ki, Kd", cls="pf-s", anchor="middle", tone="a", limit=134)
    # The label sits between the two boxes with room on both sides (the arrow is 58 units long).
    s.line(272, cy, 330, cy, arrow="ink")
    s.text(301, cy - 7, "command", cls="pf-s", anchor="middle", tone="g", limit=46)
    s.rect(330, cy - 22, 106, 44)
    s.text(383, cy + 4, "Limit and delay", anchor="middle", limit=96)
    s.line(436, cy, 470, cy, arrow="ink")
    s.rect(470, cy - 26, 100, 52)
    s.text(520, cy - 3, "Model", anchor="middle", bold=True)
    s.text(520, cy + 13, "one equation", cls="pf-s", anchor="middle", tone="g", limit=92)
    s.line(570, cy, 624, cy, arrow="ink")
    s.text(600, cy - 8, "state x", anchor="middle")
    s.line(520, 2, 520, cy - 26, arrow="ink")
    s.text(528, 11, "disturbance w")
    s.circle(598, cy, 2.3, fill=INK)
    s.path([(598, cy), (598, feedback), (392, feedback)], arrow="ink")
    s.circle(383, feedback, 9)
    s.line(383, feedback + 32, 383, feedback + 9, arrow="ink")
    s.text(391, feedback + 29, "noise v")
    s.path([(374, feedback), (88, feedback), (88, cy + 9)], arrow="ink")
    s.text(230, feedback - 7, "measurement y = x + v", anchor="middle")
    s.text(4, feedback + 29, "all quantities are dimensionless", cls="pf-m")
    return s


# ---------------------------------------------------------------- figure 2: two searches, one budget
def figure_searches() -> Svg:
    s = Svg("f2", 170, "Schematic: a grid search and cross-entropy search with the same number of tries")
    size, top = 120, 26
    left, right = 92, 386
    for x0, title in ((left, "Grid search"), (right, "Cross-entropy search")):
        s.rect(x0, top, size, size, width=0.9)
        s.text(x0 + size / 2, top - 10, title, anchor="middle", bold=True)
        s.text(x0 + size / 2, top + size + 16, "gain 1", cls="pf-s", anchor="middle", tone="g")
        s.text(x0 - 9, top + size / 2, "gain 2", cls="pf-s", anchor="middle", tone="g", rotate=True)
    count = 6
    for i in range(count):
        for j in range(count):
            s.circle(left + 12 + i * (size - 24) / (count - 1), top + 12 + j * (size - 24) / (count - 1), 2.6, fill=INK, width=0)
    # Schematic positions only: three groups of twelve draws that narrow step by step. Not data.
    rng = random.Random(11)
    groups = (((0.50, 0.50), 0.25), ((0.60, 0.41), 0.14), ((0.66, 0.35), 0.07))
    styles = ((INK2, "#FFFFFF", 0.9), (EDGE, EDGE, 0), (INK, INK, 0))

    def place(u: float, v: float) -> tuple[float, float]:
        return right + u * size, top + (1 - v) * size

    for (mean, spread), (stroke, fill, width) in zip(groups, styles, strict=True):
        cx, cy = place(*mean)
        s.add(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{min(2 * spread, 0.49) * size:.1f}" '
            f'ry="{min(2 * spread, 0.49) * size:.1f}" fill="none" stroke="{EDGE}" stroke-width="0.8" '
            'stroke-dasharray="3 3"/>'
        )
        for _ in range(12):
            u = min(0.96, max(0.04, rng.gauss(mean[0], spread)))
            v = min(0.96, max(0.04, rng.gauss(mean[1], spread)))
            x, y = place(u, v)
            s.circle(x, y, 2.6, stroke=stroke, fill=fill, width=width)
    s.path([place(*groups[0][0]), place(*groups[1][0]), place(*groups[2][0])], stroke=ACCENT, width=1.5, arrow="accent")
    legend_x = right + size + 12
    for n, (label, (stroke, fill, width)) in enumerate(zip(("tries 1 to 12", "tries 13 to 24", "tries 25 to 36"), styles, strict=True)):
        y = top + 12 + n * 16
        s.circle(legend_x + 3, y - 3.5, 2.6, stroke=stroke, fill=fill, width=width)
        s.text(legend_x + 11, y, label, cls="pf-s", limit=W - legend_x - 11)
    s.line(legend_x - 1, top + 59, legend_x + 9, top + 59, stroke=ACCENT, width=1.5)
    s.text(legend_x + 13, top + 62.5, "centre of", cls="pf-s")
    s.text(legend_x + 13, top + 74.5, "the draws", cls="pf-s")
    middle = (left + size + right) / 2
    s.text(middle, top + 44, "the same budget", anchor="middle", bold=True, limit=right - left - size - 8)
    s.text(middle, top + 60, "36 tries each", anchor="middle")
    s.text(middle, top + 82, "the same tuning cases", cls="pf-s", anchor="middle", tone="g", limit=right - left - size - 8)
    s.text(middle, top + 95, "the same score", cls="pf-s", anchor="middle", tone="g")
    s.text(middle, top + 122, "schematic · not data", cls="pf-m", anchor="middle")
    return s


# ---------------------------------------------------------------- figure 3: the order of work
def figure_order() -> Svg:
    s = Svg("f3", 170, "The order of work in five steps, with the four unfair ways to win and where each is answered")
    s.text(0, 9, "order of work", cls="pf-m")
    steps = (
        ("1  Rules freeze", "rules, cases and code", "version signed"),
        ("2  Tuning", "both searches run", "on the tuning cases"),
        ("3  Settings freeze", "the gains found", "are recorded"),
        ("4  Final test", "once, on the", "unseen cases"),
        ("5  Results commit", "result files checked", "and stored"),
    )
    width, gap, top, height = 116, 12, 16, 52
    centres = []
    for n, (title, first, second) in enumerate(steps):
        x = n * (width + gap)
        centres.append(x + width / 2)
        s.rect(x, top, width, height)
        s.text(x + width / 2, top + 17, title, anchor="middle", bold=True, limit=width - 8)
        s.text(x + width / 2, top + 32, first, cls="pf-s", anchor="middle", tone="g", limit=width - 6)
        s.text(x + width / 2, top + 44, second, cls="pf-s", anchor="middle", tone="g", limit=width - 6)
        if n:
            s.line(x - gap + 1, top + height / 2, x - 0.5, top + height / 2, arrow="ink")
    # Two levels for the connectors, so that no two horizontal runs lie on one line.
    answers = (
        ("More tries", "equal budget,", "enforced in code", centres[1], 90),
        ("A test seen before", "separate unseen cases,", "used once", centres[3] - 10, 82),
        ("The best of many runs", "one registered final run,", "every attempt logged", centres[3] + 10, 90),
        ("An edited result file", "fingerprints and", "a recomputation check", centres[4], 90),
    )
    box_width, box_gap, box_top, box_height = 148, 12, 100, 52
    for n, (title, first, second, target, level) in enumerate(answers):
        x = n * (box_width + box_gap)
        cx = x + box_width / 2
        s.rect(x, box_top, box_width, box_height, dash="4 3")
        s.text(cx, box_top + 17, title, anchor="middle", bold=True, limit=box_width - 8)
        s.text(cx, box_top + 31, first, cls="pf-s", anchor="middle", limit=box_width - 6)
        s.text(cx, box_top + 43, second, cls="pf-s", anchor="middle", limit=box_width - 6)
        s.path([(cx, box_top), (cx, level), (target, level), (target, top + height + 1.5)], stroke=ACCENT, width=1.4, arrow="accent")
    s.text(0, 166, "an unfair way to win (bold) · the answer of the bench · the step where it applies", cls="pf-m", limit=W)
    return s


# ---------------------------------------------------------------- figure 4: the outcome rule
def figure_rule() -> Svg:
    s = Svg("f4", 186, "Schematic number line: how the outcome rule reads an interval against the margin")
    x_left, x_right, zero, m = 30, 362, 196, 60
    band_top, axis_y = 20, 128
    s.rect(zero - m, band_top, 2 * m, axis_y - band_top, stroke="none", width=0, fill=PALE)
    for x in (zero - m, zero + m):
        s.line(x, band_top, x, axis_y, stroke=INK, width=0.9, dash="4 3")
    s.line(zero, band_top, zero, axis_y, stroke=EDGE, width=0.8)
    s.line(x_left, axis_y, x_right, axis_y, width=1.1)
    for x, label in ((zero - m, "−m"), (zero, "0"), (zero + m, "+m")):
        s.line(x, axis_y, x, axis_y + 4)
        s.text(x, axis_y + 16, label, anchor="middle")
    s.text(zero, band_top - 6, "margin", cls="pf-s", anchor="middle", tone="g")
    rows = (
        (46, 112, 80, False, "lower error with cross-entropy search (step 3)"),
        (282, 344, 312, False, "lower error with the grid search (step 4)"),
        (162, 236, 200, False, "no practical difference (step 5)"),
        (104, 176, 142, False, "unclear: the interval crosses the margin (step 6)"),
        (222, 356, 268, True, "unclear: an end of the interval is unbounded (step 2)"),
    )
    label_x = 376
    for n, (low, high, median, open_end, label) in enumerate(rows):
        y = 34 + n * 20
        if open_end:
            s.line(low, y, high, y, stroke=INK, width=2.2, arrow="ink")
        else:
            s.line(low, y, high, y, stroke=INK, width=2.2)
            s.line(high, y - 4.5, high, y + 4.5, width=1.3)
        s.line(low, y - 4.5, low, y + 4.5, width=1.3)
        s.circle(median, y, 3.1, stroke="#FFFFFF", width=1, fill=ACCENT)
        s.text(label_x, y + 3.6, label, cls="pf-s", limit=W - label_x)
    notes = (
        "Also unclear: a search fails on too many cases (step 1),",
        "or the search with the lower error also failed alone",
        "more often than the other (step 6).",
    )
    for n, note in enumerate(notes):
        s.text(label_x, 136 + n * 12.5, note, cls="pf-s", tone="g", limit=W - label_x)
    s.path([(x_left + 14, 155.5), (x_left, 155.5)], arrow="ink")
    s.text(x_left + 19, 159, "favours cross-entropy search", cls="pf-s", tone="g")
    s.path([(x_right - 14, 155.5), (x_right, 155.5)], arrow="ink")
    s.text(x_right - 19, 159, "favours the grid search", cls="pf-s", anchor="end", tone="g")
    s.text(zero, 177, "median paired difference in tracking error, cross-entropy minus grid", cls="pf-s", anchor="middle", limit=x_right - x_left + 30)
    s.circle(label_x + 4, 177.5, 3.1, stroke="#FFFFFF", width=1, fill=ACCENT)
    s.text(label_x + 12, 181, "median", cls="pf-s", tone="g")
    s.line(label_x + 58, 177.5, label_x + 84, 177.5, width=2.2)
    s.text(label_x + 90, 181, "95% interval", cls="pf-s", tone="g")
    s.text(W, 12, "schematic · not data", cls="pf-m", anchor="end")
    return s


# ---------------------------------------------------------------- data for figures 5 and 6
def read_labelled_csv(path: Path) -> list[dict[str, str]] | None:
    """Rows of a CSV file whose top line is the label. None if the file is missing or unlabelled."""
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or LABEL not in lines[0]:
        return None
    return list(csv.DictReader(io.StringIO("\n".join(line for line in lines if not line.startswith("#")))))


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def pending(key: str, what: str) -> Svg:
    s = Svg(key, 112, f"Figure pending: {what}")
    s.rect(1, 1, W - 2, 110, dash="6 4")
    s.text(W / 2, 44, "Figure pending", anchor="middle", bold=True)
    s.text(W / 2, 62, what, cls="pf-s", anchor="middle", limit=W - 20)
    s.text(W / 2, 78, "The exploratory illustration files were not found, or they do not carry the label.", cls="pf-s", anchor="middle", tone="g", limit=W - 20)
    s.text(W / 2, 98, LABEL, cls="pf-m", anchor="middle")
    return s


def nice_ticks(low: float, high: float, target: int = 4) -> list[float]:
    span = high - low
    if span <= 0:
        return [low]
    raw = span / target
    power = 10 ** math.floor(math.log10(raw))
    step = min((m * power for m in (1, 2, 2.5, 5, 10)), key=lambda value: abs(value - raw))
    first = math.ceil(low / step - 1e-9) * step
    ticks = []
    value = first
    while value <= high + 1e-9:
        ticks.append(round(value, 10))
        value += step
    return ticks


def tick_label(value: float) -> str:
    return f"{value:g}".replace("-", "−")


# ---------------------------------------------------------------- figure 5: the search trace
def figure_trace(folder: Path) -> Svg:
    rows = read_labelled_csv(folder / "search_trace.csv")
    if not rows:
        return pending("f5", "trace of one run of the exploratory search on the practice cases")
    s = Svg("f5", 180, "Exploratory: trace of one search run on the practice cases, one method only")
    scores = [float(row["score"]) for row in rows]
    lowest = [float(row["lowest_score_so_far"]) for row in rows]
    random_start = [row["chosen_by"].startswith("initial") for row in rows]
    finite = [value for value in scores if math.isfinite(value)]
    n = len(rows)
    x0, x1, y0, y1 = 46, 612, 16, 142
    top = max(nice_ticks(0, max(finite) * 1.04)[-1], max(finite))
    ticks = nice_ticks(0, top)
    top = max(top, ticks[-1])

    def px(i: int) -> float:
        return x0 + 10 + (i - 1) * (x1 - x0 - 20) / max(n - 1, 1)

    def py(value: float) -> float:
        return y1 - (value / top) * (y1 - y0 - 6)

    for tick in ticks:
        s.line(x0, py(tick), x1, py(tick), stroke=PALE, width=1)
        s.text(x0 - 6, py(tick) + 3.5, tick_label(tick), cls="pf-s", anchor="end")
    s.line(x0, y0, x0, y1)
    s.line(x0, y1, x1, y1)
    marks = sorted({1, n, *range(8, n, 8)})
    for i in marks:
        s.line(px(i), y1, px(i), y1 + 4)
        s.text(px(i), y1 + 16, str(i), cls="pf-s", anchor="middle")
    s.text((x0 + x1) / 2, y1 + 32, "try, in the order tried", cls="pf-s", anchor="middle", tone="g")
    s.text(12, (y0 + y1) / 2, "score (mean IAE)", cls="pf-s", anchor="middle", tone="g", rotate=True)
    steps: list[tuple[float, float]] = []
    for i, value in enumerate(lowest, start=1):
        if not math.isfinite(value):
            continue
        if steps:
            steps.append((px(i), steps[-1][1]))
        steps.append((px(i), py(value)))
    if steps:
        steps.append((x1 - 4, steps[-1][1]))
        s.path(steps, stroke=ACCENT, width=1.6, join="round")
    failed = 0
    for i, (value, start) in enumerate(zip(scores, random_start, strict=True), start=1):
        if not math.isfinite(value):
            failed += 1
            s.text(px(i), y0 + 8, "×", cls="pf-s", anchor="middle")
        elif start:
            s.circle(px(i), py(value), 2.7, stroke=INK, fill="#FFFFFF", width=1)
        else:
            s.circle(px(i), py(value), 2.3, stroke=INK, fill=INK, width=0)
    legend_x, legend_y = x1 - 190, y0 + 12
    s.circle(legend_x, legend_y - 3.5, 2.7, stroke=INK, fill="#FFFFFF", width=1)
    s.text(legend_x + 9, legend_y, "random starting tries", cls="pf-s")
    s.circle(legend_x, legend_y + 10.5, 2.3, stroke=INK, fill=INK, width=0)
    s.text(legend_x + 9, legend_y + 14, "tries chosen with the model", cls="pf-s")
    s.line(legend_x - 5, legend_y + 24.5, legend_x + 5, legend_y + 24.5, stroke=ACCENT, width=1.6)
    s.text(legend_x + 9, legend_y + 28, "lowest score so far", cls="pf-s")
    if failed:
        s.text(legend_x + 9, legend_y + 42, f"× failed tries: {failed}", cls="pf-s")
    summary = read_json(folder / "search_trace.json")
    detail = f"one method only · {n} tries"
    if isinstance(summary.get("practice_cases"), list):
        detail += f" · {len(summary['practice_cases'])} practice cases"
    if "seed" in summary:
        detail += f" · seed {summary['seed']}"
    # The label sits under the legend, right-aligned, clear of the low scores along the bottom.
    label_y = legend_y + (56 if failed else 42)
    s.text(x1 - 4, label_y, LABEL, cls="pf-m", anchor="end")
    s.text(x1 - 4, label_y + 12, detail, cls="pf-m", anchor="end")
    return s


# ---------------------------------------------------------------- figure 6: two models, the same inputs
def figure_models(folder: Path) -> Svg:
    rows = read_labelled_csv(folder / "model_response.csv")
    panels = []
    if rows:
        for family, title in (("step", "a step of the target"), ("pulse", "a disturbance pulse")):
            samples = sorted({int(row["sample"]) for row in rows if row["family"] == family})
            if not samples:
                continue
            chosen = [row for row in rows if row["family"] == family and int(row["sample"]) == samples[0]]
            chosen.sort(key=lambda row: int(row["time"]))
            panels.append((family, samples[0], title, chosen))
    if len(panels) != 2:
        return pending("f6", "the one-equation model and the harder model for the same practice inputs")
    s = Svg("f6", 186, "Exploratory: two simplified models answer the same practice inputs under one fixed controller")
    top, bottom = 26, 136
    frames = ((44, 300), (360, 616))
    series = (
        ("target", "target", INK2, 0.9, "4 3"),
        ("one_equation_model", "one-equation model", INK, 1.4, ""),
        ("second_order_model", "second-order model", ACCENT, 1.7, ""),
    )
    for (x0, x1), (family, sample, title, chosen) in zip(frames, panels, strict=True):
        values = [float(row[column]) for row in chosen for column, *_ in series]
        low, high = min(values), max(values)
        pad = (high - low) * 0.12 or 0.5
        ticks = nice_ticks(low - pad, high + pad, 4)
        low, high = min(low - pad, ticks[0]), max(high + pad, ticks[-1])
        times = [int(row["time"]) for row in chosen]
        last = max(times) or 1

        def px(t: float, x0=x0, x1=x1, last=last) -> float:
            return x0 + 4 + t * (x1 - x0 - 8) / last

        def py(value: float, low=low, high=high) -> float:
            return bottom - (value - low) * (bottom - top) / (high - low)

        for tick in ticks:
            s.line(x0, py(tick), x1, py(tick), stroke=PALE, width=1)
            s.text(x0 - 6, py(tick) + 3.5, tick_label(tick), cls="pf-s", anchor="end")
        s.line(x0, top, x0, bottom)
        s.line(x0, bottom, x1, bottom)
        for t in range(0, last + 1, 10):
            s.line(px(t), bottom, px(t), bottom + 4)
            s.text(px(t), bottom + 16, str(t), cls="pf-s", anchor="middle")
        s.text((x0 + x1) / 2, bottom + 31, "time step", cls="pf-s", anchor="middle", tone="g")
        s.text(x0, top - 9, title, bold=True)
        s.text(x1, top - 9, f"practice case {family} {sample}", cls="pf-m", anchor="end")
        for column, _, colour, width, dash in series:
            points = [(px(int(row["time"])), py(float(row[column]))) for row in chosen]
            s.path(points, stroke=colour, width=width, dash=dash, join="round")
    s.text(12, (top + bottom) / 2, "state (dimensionless)", cls="pf-s", anchor="middle", tone="g", rotate=True)
    legend_x, legend_y = frames[0][0] + 124, bottom - 36
    for n, (_, label, colour, width, dash) in enumerate(series):
        y = legend_y + n * 13.5
        s.line(legend_x, y - 3.5, legend_x + 18, y - 3.5, stroke=colour, width=width, dash=dash)
        s.text(legend_x + 23, y, label, cls="pf-s", limit=frames[0][1] - legend_x - 23)
    summary = read_json(folder / "model_response.json")
    controller = summary.get("controller", {})
    detail = LABEL + " · one fixed, hand-set controller"
    if all(key in controller for key in ("Kp", "Ki", "Kd")):
        detail += f" (Kp {controller['Kp']:g}, Ki {controller['Ki']:g}, Kd {controller['Kd']:g})"
    s.text(W / 2, 182, detail, cls="pf-m", anchor="middle", limit=W)
    return s


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=HERE.parent / "paper" / "figures")
    parser.add_argument("--explore", type=Path, default=HERE / "build" / "explore" / "illustration")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    args.out.mkdir(parents=True, exist_ok=True)
    figures = (
        ("fig1-loop.svg", figure_loop()),
        ("fig2-searches.svg", figure_searches()),
        ("fig3-order.svg", figure_order()),
        ("fig4-rule.svg", figure_rule()),
        ("fig5-trace.svg", figure_trace(args.explore)),
        ("fig6-models.svg", figure_models(args.explore)),
    )
    for name, figure in figures:
        path = args.out / name
        path.write_text(figure.render(), encoding="utf-8", newline="\n")
        state = "PENDING BOX" if figure.label.startswith("Figure pending") else "drawn"
        print(f"{name}: {state}, {W} x {figure.height:g} units, {path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
