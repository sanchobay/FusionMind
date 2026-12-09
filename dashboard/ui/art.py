"""Instrument drawings: hand-authored SVG in the manner of an instrument manual.

Thin precise lines, dimension ticks, callout labels and one accent (the run
key's orange). Every stroke is ``currentColor`` or a token, so each drawing
takes the ink of the surface it sits on, in the light and the dark theme.
No photo, no gradient, no glow, and no vehicle: round 4 removed the drawn test
vehicle (UI_RULES R-09 as amended in round 4). The output gauge and the Mars
example are drawn in the bench frame (assets/bench.js), not here.

The functions return inline ``<svg>``; classes are in ``assets/kit.css``.
"""

from __future__ import annotations


def _svg(width: int, height: int, body: str, label: str, cls: str = "") -> str:
    return (
        f'<svg class="art {cls}" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-label="{label}">{body}</svg>'
    )


def _head(x: float, y: float, direction: str, size: float = 5) -> str:
    """A small filled arrow head whose tip is at (x, y)."""
    s = size
    pts = {
        "right": f"{x},{y} {x - 2 * s},{y - s} {x - 2 * s},{y + s}",
        "left": f"{x},{y} {x + 2 * s},{y - s} {x + 2 * s},{y + s}",
        "down": f"{x},{y} {x - s},{y - 2 * s} {x + s},{y - 2 * s}",
        "up": f"{x},{y} {x - s},{y + 2 * s} {x + s},{y + 2 * s}",
    }[direction]
    return f'<polygon class="solid" points="{pts}"/>'


def _text(x: float, y: float, text: str, cls: str = "", anchor: str = "start") -> str:
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{text}</text>'


# ---- small pictorial glyphs for the loop blocks (origin = glyph centre) ----
def _glyph_controller(x: float, y: float) -> str:
    """The controller as a physical box: three trim knobs on a front panel."""
    knobs = "".join(
        f'<circle class="ln" cx="{x - 16 + i * 16}" cy="{y - 4}" r="5"/>'
        f'<line class="ln" x1="{x - 16 + i * 16}" y1="{y - 4}" x2="{x - 16 + i * 16 + dx}" y2="{y - 4 + dy}"/>'
        for i, (dx, dy) in enumerate(((-3, -4), (0, -5), (4, -3)))
    )
    return (
        f'<rect class="ln" x="{x - 28}" y="{y - 20}" width="56" height="40" rx="3"/>{knobs}'
        f'<line class="thin" x1="{x - 22}" x2="{x + 22}" y1="{y + 10}" y2="{y + 10}"/>'
        f'<line class="thin" x1="{x - 28}" x2="{x - 34}" y1="{y}" y2="{y}"/>'
        f'<line class="thin" x1="{x + 28}" x2="{x + 34}" y1="{y}" y2="{y}"/>'
    )


def _glyph_actuator(x: float, y: float) -> str:
    """Limit and delay: a limiter characteristic (flat, slope, flat) and delay marks."""
    return (
        f'<rect class="ln" x="{x - 28}" y="{y - 20}" width="56" height="40" rx="3"/>'
        f'<polyline class="ln" points="{x - 22},{y + 10} {x - 10},{y + 10} {x + 4},{y - 10} {x + 22},{y - 10}"/>'
        f'<line class="dash" x1="{x - 22}" x2="{x + 22}" y1="{y - 10}" y2="{y - 10}"/>'
        f'<line class="thin" x1="{x + 10}" x2="{x + 10}" y1="{y + 4}" y2="{y + 14}"/>'
        f'<line class="thin" x1="{x + 15}" x2="{x + 15}" y1="{y + 4}" y2="{y + 14}"/>'
        f'<line class="thin" x1="{x + 20}" x2="{x + 20}" y1="{y + 4}" y2="{y + 14}"/>'
    )


def _glyph_plant(x: float, y: float) -> str:
    """The engine model as what it does: after a change, its output rises slowly to a level."""
    curve = " ".join(
        f"{x - 22 + i * 4:.1f},{y + 12 - 22 * (1 - 2.718281828 ** (-i / 3.2)):.1f}"
        for i in range(12)
    )
    return (
        f'<rect class="ln" x="{x - 28}" y="{y - 20}" width="56" height="40" rx="3"/>'
        f'<line class="dash" x1="{x - 22}" x2="{x + 22}" y1="{y - 10}" y2="{y - 10}"/>'
        f'<polyline class="ln" points="{curve}"/>'
        f'<line class="thin" x1="{x - 22}" x2="{x + 22}" y1="{y + 12}" y2="{y + 12}"/>'
    )


_BLOCKS = (
    ("controller", "sets the power", _glyph_controller),
    ("limit and delay", "caps and delays it", _glyph_actuator),
    # "simplified model", as in the caption on the same screen: no engine is simulated
    ("simplified model", "responds slowly", _glyph_plant),
)
_LOOP_LABEL = (
    "The control loop: the target is compared with the measured output. The difference, the error, "
    "goes to the controller, which sets the power. The power is capped and delayed, then drives "
    "the simplified model, which a disturbance also pushes. The output is measured, with sensor noise, and fed back."
)


def _block(
    x: float, y: float, w: float, h: float, index: int, big: bool = False
) -> str:
    """One block of the loop. ``big``: the wide drawing, whose labels are set larger (kit.css)."""
    title, sub, glyph = _BLOCKS[index]
    tx = x + 84 + (w - 84) / 2
    up, down = (4, 19) if big else (3, 17)
    return (
        f'<rect class="paper" x="{x}" y="{y}" width="{w}" height="{h}"/>'
        + glyph(x + 46, y + h / 2)
        + _text(tx, y + h / 2 - up, title, "t-strong", "middle")
        + _text(tx, y + h / 2 + down, sub, "t-dim", "middle")
    )


def _sum(x: float, y: float, r: float = 13) -> str:
    d = r * 0.7071
    return (
        f'<circle class="paper" cx="{x}" cy="{y}" r="{r}"/>'
        f'<line class="thin" x1="{x - d}" y1="{y - d}" x2="{x + d}" y2="{y + d}"/>'
        f'<line class="thin" x1="{x - d}" y1="{y + d}" x2="{x + d}" y2="{y - d}"/>'
    )


def loop_wide() -> str:
    """The loop, printed on the panel as a signal-flow graphic (desktop).

    Proportions: 1244 x 246 units with labels of 18 and 20 units (kit.css). The
    strip left for it at 1366x768 is 184 px high, so the drawing is shown at
    about 0.75 and its smallest label is 13.5 px; in a 900 px window it is
    about 0.69 wide and the smallest label is 12.3 px.
    """
    y, h, w = 96, 84, 270
    xs = (196, 528, 860)  # block left edges
    fb = 200  # feedback wire
    dot = xs[2] + w + 34  # where the output is tapped for the feedback
    out = dot + 60
    push = xs[2] + w / 2 + 40  # the disturbance enters the model from above
    noise = xs[1] + w / 2  # the sensor noise enters the feedback under the middle block
    body = (
        # forward path
        f'<circle class="paper" cx="34" cy="{y}" r="5"/>'
        + _text(22, y - 16, "target", "t-strong")
        + f'<line class="ln" x1="39" x2="101" y1="{y}" y2="{y}"/>'
        + _head(107, y, "right")
        + _sum(120, y)
        + _text(101, y - 20, "+", "t-strong", "middle")
        + _text(98, y + 32, "−", "t-strong", "middle")
        + f'<line class="ln" x1="133" x2="{xs[0] - 6}" y1="{y}" y2="{y}"/>'
        + _head(xs[0], y, "right")
        + _text((133 + xs[0]) / 2, y - 12, "error", "t-dim", "middle")
        + _block(xs[0], y - h / 2, w, h, 0, big=True)
        + f'<line class="ln" x1="{xs[0] + w}" x2="{xs[1] - 6}" y1="{y}" y2="{y}"/>'
        + _head(xs[1], y, "right")
        + _text((xs[0] + w + xs[1]) / 2, y - h / 2 - 10, "power", "t-strong", "middle")
        + _block(xs[1], y - h / 2, w, h, 1, big=True)
        + f'<line class="ln" x1="{xs[1] + w}" x2="{xs[2] - 6}" y1="{y}" y2="{y}"/>'
        + _head(xs[2], y, "right")
        + _block(xs[2], y - h / 2, w, h, 2, big=True)
        # disturbance into the model
        + f'<line class="ln" x1="{push}" x2="{push}" y1="8" y2="{y - h / 2 - 8}"/>'
        + _head(push, y - h / 2, "down")
        + _text(push + 10, 24, "disturbance", "t-strong")
        # output
        + f'<line class="ln" x1="{xs[2] + w}" x2="{out - 5}" y1="{y}" y2="{y}"/>'
        + f'<circle class="solid" cx="{dot}" cy="{y}" r="3.5"/>'
        + f'<circle class="paper" cx="{out}" cy="{y}" r="5"/>'
        + _text(out + 6, y - 16, "output", "t-strong", "end")
        # feedback with sensor noise
        + f'<polyline class="ln" points="{dot},{y} {dot},{fb} {noise + 19},{fb}"/>'
        + _head(noise + 13, fb, "left")
        + _sum(noise, fb)
        + f'<line class="ln" x1="{noise}" x2="{noise}" y1="{fb + 40}" y2="{fb + 19}"/>'
        + _head(noise, fb + 13, "up")
        + _text(noise + 12, fb + 38, "sensor noise", "t-strong")
        + f'<polyline class="ln" points="{noise - 13},{fb} 120,{fb} 120,{y + 19}"/>'
        + _head(120, y + 13, "up")
        + _text((120 + noise - 13) / 2, fb - 10, "measured output", "t-dim", "middle")
    )
    return _svg(out + 20, fb + 46, body, _LOOP_LABEL, "loop-wide")


def loop_compact() -> str:
    """The same loop, top to bottom, for a narrow window."""
    bx, bw, bh = 44, 232, 64
    cx = bx + bw / 2
    ys = (84, 186, 288)
    ret = 316  # return wire
    body = (
        _text(8, 22, "target", "t-strong")
        + f'<polyline class="ln" points="8,34 8,50 {cx - 19},50"/>'
        + _head(cx - 13, 50, "right")
        + _sum(cx, 50)
        + _text(cx - 24, 40, "+", "t-strong", "middle")
        + _text(cx + 24, 68, "−", "t-strong", "middle")
    )
    for i, y in enumerate(ys):
        top = 63 if i == 0 else ys[i - 1] + bh
        body += (
            f'<line class="ln" x1="{cx}" x2="{cx}" y1="{top}" y2="{y - 6}"/>'
            + _head(cx, y, "down")
            + _block(bx, y, bw, bh, i)
        )
    out_y = ys[2] + bh
    body += (
        _text(8, ys[2] - 22, "disturbance", "t-strong")
        + f'<polyline class="ln" points="8,{ys[2] - 12} {bx + 22},{ys[2] - 12} {bx + 22},{ys[2] - 6}"/>'
        + _head(bx + 22, ys[2], "down", 4)
        + f'<line class="ln" x1="{cx}" x2="{cx}" y1="{out_y}" y2="{out_y + 40}"/>'
        + _head(cx, out_y + 46, "down")
        + f'<circle class="solid" cx="{cx}" cy="{out_y + 18}" r="3.5"/>'
        + _text(cx + 12, out_y + 44, "output", "t-strong")
        + f'<polyline class="ln" points="{cx},{out_y + 18} {ret},{out_y + 18} {ret},50 {cx + 19},50"/>'
        + _head(cx + 13, 50, "left")
        + _text(8, out_y + 76, "fed back: measured output, with sensor noise", "t-dim")
    )
    return _svg(324, out_y + 86, body, _LOOP_LABEL, "loop-compact")


# The files of a practice run in plain words: (title on the sheet, file name under it).
SHEETS = {
    "episodes.csv": ("episode file", "episodes.csv"),
    "summary.json": ("summary", "summary.json"),
}
# What the file check found for a file, as the drawing says it under the sheet.
FOUND = {
    "match": "matches",
    "mismatch": "mismatch",
    "unreadable": "cannot be read",
    "missing": "missing",
}


def _sheet(x: float, y: float, name: str, found: str | None, edited: bool) -> str:
    """One file as a sheet of paper, with what the check found under it."""
    w, h = 120, 112
    title, under = SHEETS.get(name, (name.partition(".")[0], name))
    outline = "dash" if found == "missing" else "paper"
    body = (
        f'<path class="{outline}" d="M{x} {y} L{x + w - 16} {y} L{x + w} {y + 16} L{x + w} {y + h} L{x} {y + h} Z"/>'
        f'<path class="{"dash" if found == "missing" else "ln"}" d="M{x + w - 16} {y} L{x + w - 16} {y + 16} L{x + w} {y + 16}"/>'
        + _text(x + 10, y + 24, title, "t-dim" if found == "missing" else "t-strong")
        + _text(x + 10, y + h - 10, under, "t-dim")
    )
    mid = x + w / 2
    if found == "unreadable":  # a padlock where the lines of text were
        body += (
            f'<rect class="ln" x="{mid - 10}" y="{y + 54}" width="20" height="16" rx="2"/>'
            f'<path class="ln" d="M{mid - 6} {y + 54} v-6 a6 6 0 0 1 12 0 v6"/>'
        )
    elif found != "missing":
        body += "".join(
            f'<line class="thin" x1="{x + 10}" x2="{x + w - (30 if r == 2 else 12)}" y1="{y + 40 + r * 12}" y2="{y + 40 + r * 12}"/>'
            for r in range(4)
        )
        if edited:  # the newline added at the end of the file
            body += f'<line class="accent" x1="{x + 10}" x2="{x + 34}" y1="{y + 88}" y2="{y + 88}"/>'
    if found:
        body += _text(
            mid,
            y + h + 26,
            FOUND[found],
            "t-strong" if found == "match" else "t-bad",
            "middle",
        )
    return body


def file_check(
    label: str,
    found: dict[str, str],
    reference: str,
    edited: bool = False,
    stacked: bool = False,
) -> str:
    """The two files of a practice copy and, set apart, the reference they are checked against.

    ``label`` names what the dashed frame holds ("saved practice run", "practice
    copy 2"). ``found`` maps a file name to what the check found ("match",
    "mismatch", "unreadable", "missing"); a file left out was not checked.
    ``reference`` is the line under the reference (its short fingerprint).
    ``edited``: one newline has been added to the episode file. ``stacked``: the
    reference under the files, not beside them (a phone: 278 units wide instead
    of 420, so the labels stay 12 px or more).
    """
    top = 38
    body = '<rect class="dash" x="4" y="4" width="270" height="206" rx="6"/>' + _text(
        16, 26, label, "t-dim"
    )
    for x, name in ((16, "episodes.csv"), (148, "summary.json")):
        body += _sheet(x, top, name, found.get(name), edited and name == "episodes.csv")
    # the reference: a sheet of its own, outside the frame of the files it is compared with
    if stacked:
        rx, ry, width, height = 79, 252, 278, 402
        body += (
            f'<line class="dash" x1="139" x2="139" y1="214" y2="{ry - 12}"/>'
            + _head(139, ry - 2, "down")
            + _text(147, ry - 12, "kept apart", "t-dim")
        )
    else:
        rx, ry, width, height = 294, top, 420, 214
        body += (
            f'<line class="dash" x1="278" x2="{rx - 8}" y1="{ry + 56}" y2="{ry + 56}"/>'
            + _head(rx - 2, ry + 56, "right")
            + _text(rx, ry - 12, "kept apart", "t-dim")
        )
    body += (
        f'<path class="paper" d="M{rx} {ry} L{rx + 104} {ry} L{rx + 120} {ry + 16} L{rx + 120} {ry + 112} L{rx} {ry + 112} Z"/>'
        + f'<path class="ln" d="M{rx + 104} {ry} L{rx + 104} {ry + 16} L{rx + 120} {ry + 16}"/>'
        + "".join(
            f'<line class="thin" x1="{rx + 10}" x2="{rx + 108}" y1="{ry + 40 + r * 12}" y2="{ry + 40 + r * 12}"/>'
            for r in range(4)
        )
        + _text(rx + 10, ry + 24, "reference", "t-strong")
        + _text(rx + 10, ry + 102, "manifest.json", "t-dim")
        + _text(rx + 60, ry + 138, reference, "t-mono", "middle")
    )
    said = "; ".join(
        f"{SHEETS[name][0]} {FOUND[state]}"
        for name, state in found.items()
        if name in SHEETS
    )
    aria = (
        f"{label}: the episode file and the summary"
        + (f" ({said})" if said else "")
        + f". Set apart: the reference manifest, fingerprint {reference}."
    )
    return _svg(
        width, height, body, aria, "file-check stacked" if stacked else "file-check"
    )


def splits() -> str:
    """The data as three drawers: practice is open, tuning and final test stay shut."""
    # Kept narrow (390 units wide) so the notes stay readable on a phone.
    w, h, x0, top = 132, 34, 18, 16
    rows = (
        ("practice", "open: the bench uses it", True),
        ("tuning", "locked: for the real tuning", False),
        ("final test", "locked: one recorded attempt", False),
    )
    tx = x0 + w + 56
    body = f'<rect class="ln" x="{x0 - 8}" y="{top - 8}" width="{w + 16}" height="{3 * (h + 8) + 8}" rx="3"/>'
    for i, (name, note, is_open) in enumerate(rows):
        y = top + i * (h + 8)
        x = x0 + (30 if is_open else 0)
        mid = y + h / 2
        body += (
            f'<rect class="paper" x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>'
            f'<line class="ln" x1="{x + w / 2 - 14}" x2="{x + w / 2 + 14}" y1="{y + h - 8}" y2="{y + h - 8}"/>'
            + _text(x + 10, y + 17, name, "t-strong")
        )
        if is_open:
            body += "".join(
                f'<line class="thin" x1="{x0 + 6 + k * 7}" x2="{x0 + 6 + k * 7}" y1="{y + 5}" y2="{y + h - 5}"/>'
                for k in range(3)
            )
        else:
            lx, cls = x + w - 24, "accent" if name == "final test" else "ln"
            body += (
                f'<rect class="{cls}" x="{lx}" y="{mid - 2}" width="12" height="10" rx="1.5"/>'
                f'<path class="{cls}" d="M{lx + 2.5} {mid - 2} v-3 a3.5 3.5 0 0 1 7 0 v3"/>'
            )
        body += (
            f'<line class="thin" x1="{x + w + 4}" x2="{tx - 6}" y1="{mid}" y2="{mid}"/>'
            + _text(tx, mid + 5, note)
        )
    label = (
        "The data is kept in three drawers. The practice drawer is open and the bench uses it. "
        "The tuning drawer is locked: the real tuning will use it. "
        "The final-test drawer is locked: it is opened for one recorded attempt."
    )
    return _svg(tx + 190, top + 3 * (h + 8) + 10, body, label, "splits")
