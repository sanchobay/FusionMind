"""Build the one-page A4 handout of kit v3 (English) as an HTML page with the fonts inside.

Usage: python make_handout_v3.py --fonts <font folder> --state <state> --html <out.html> --text <Handout-text.md>
    <state>: pending | preview:<outcome> | the path of result-slots/RESULT.toml
Print the HTML with print_handout.py (PDF and PNG).

Every line of text is in the constants below. Facts come from SOURCES.md (F numbers),
SOURCES-v2.md (N numbers) and SOURCES-v3.md (V numbers): see the table in Handout-text.md.
The page has two states: no result yet ("planned"), or the result of the final test.
"""
from __future__ import annotations

import argparse
import base64
import html
import re
import sys
from pathlib import Path

import kit

EVENT = "WISPO 2026 · team KAZ-WISPO-2026-0001"
PLACE = "Kazakhstan · [school, city]"
TITLE = (
    "FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
    "Propulsion Systems for Deep Space Exploration"
)
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
# (text, lamp): the pending lamp is the one orange mark on the page
STATUS = (
    ("Research prototype", "on"),
    ("No fusion or plasma simulation", "on"),
    ("Controller tuners implemented", "on"),
    ("Experiments pending", "pending"),
)

WHAT = (
    "The title names a long-term direction. This study is one early step: a test bench "
    "where two searches tune the same controller under the same rules. "
    "No plasma, reactor or engine is simulated."
)
UNFAIR = "Four unfair ways to win: more tries · a test seen before · the best of many runs · an edited result file."
CONTRIBUTION = (
    "A fair, checkable comparison of two ways",
    "to tune a controller, built to catch",
    "cherry-picked results and edited files.",
)

# (heading, text)
STEPS = (
    ("One small model", "One value is held at a target. One equation, no units."),
    (
        "Two searches, the same budget",
        "Grid search makes evenly spaced tries. Cross-entropy search keeps the best tries and looks "
        "around them. Both tune the same three settings: same tries, inputs and score.",
    ),
    ("Rules before results", "Fix the rules. Tune both searches. Fix the settings. Test once, on cases neither search has seen."),
    ("A file check", "Every result file has a fingerprint. Change one saved number, and the check rejects the file."),
)
FORMULA = "x[k+1] = x[k] + α·(K·u_eff[k] − x[k]) + w[k]"
# (symbol, meaning), shown as two short rows under the formula
LEGEND = (("x", "value"), ("w", "disturbance"), ("u_eff", "limited, delayed command"), ("α, K", "constants"))
DIAGRAM = ("target", "controller", "limit + delay", "model", "output", "disturbance", "noise", "measurement")

# (lead, rest)
DONE = (
    ("Test bench", "built"),
    ("331", "automated tests pass"),
    ("File check:", "one added blank line is caught"),
    ("Repeat check:", "exact repeats, on one computer"),
)
NOT_YET = ("Rules written, not signed.", "Final comparison not run.")
STARTED = "Outside the comparison: a plug-in for your own search, a third search method, a harder model."
STARTED_LABEL = "exploratory · dev split · not evidence"
PLAN = (
    "Sign the rules",
    "Tune both searches, once",
    "Run the final test, once",
    "Report the outcome, whatever it is",
)
DATE_SLOT = "[date from Sanzhar]"
LIMITS = (
    "One equation, no units",
    "No plasma, nozzle, heat",
    "Unseen cases: procedure, not a lock",
)
TEAM = (
    ("Sanzhar Kuralbay", "model, searches, test rules"),
    ("Yelzhan Turatbek", "dashboard, visual design"),
    ("[name]", "[role]"),
    ("[name]", "[role]"),
)
QR = ("QR:", "[link]")
FOOTER = "FusionMind · research prototype · experiments pending"
FOOTER_RESULT = "FusionMind · research prototype · no fusion or plasma simulation"
STATE = kit.State()


def status_rows() -> tuple:
    if STATE.has_result:
        return (STATUS[0], STATUS[1], ("Controller tuners implemented and evaluated on unseen cases", "on"))
    return STATUS


def done_rows() -> tuple:
    """With a result the page needs the room: the first row says nothing new then."""
    return DONE[1:] if STATE.has_result else DONE


def result_lines() -> tuple:
    """The result block of the page (only with a result)."""
    g = STATE.get
    lines = [
        f"Median difference in tracking error (cross-entropy minus grid): {g('[IAE diff]')}. "
        f"95% interval: {g('[CI low]')} to {g('[CI high]')}. Margin: ±{g('[margin]')}.",
        f"{g('[n cases]')} unseen cases. Failed runs: cross-entropy {g('[failures C]')}, grid {g('[failures B]')}.",
    ]
    if STATE.outcome == "unclear":
        lines.insert(0, g("[unclear reason]"))
    return tuple(lines)


# where each block comes from: F = SOURCES.md of version 1, N = SOURCES-v2.md
SOURCES = (
    ("Title, subtitle, status", "F01, F02, F04, N06"),
    ("Team code, country", "F31"),
    ("What it is", "F03, F05, F10, F22"),
    ("Our contribution", "V01, V02"),
    ("Step 1 and the drawing", "F07, F12, F13, N08"),
    ("Step 2", "F07, F08, F09, F10, F11"),
    ("Step 3", "F14"),
    ("Step 4", "F17, V04"),
    ("Done", "F22, F21, F17, F20"),
    ("Planned (no result yet)", "F24, F26, F27, N04"),
    ("Result (after the final test)", "V05, V06"),
    ("Started, outside the comparison", "V07"),
    ("Limits", "F12, F41, F15"),
    ("Team", "F30"),
)

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’/-]*")
SLOT = re.compile(r"\[[^\]]*\]")


def all_text() -> list[tuple[str, str]]:
    """(block, text) for every piece of text on the page, in reading order."""
    return [
        ("top line", f"{EVENT} · {PLACE}"),
        ("title", TITLE),
        ("subtitle", SUBTITLE),
        ("status", "status · " + " · ".join(t for t, _ in status_rows())),
        ("what it is", WHAT),
        ("our contribution", " ".join(CONTRIBUTION) + " " + UNFAIR),
        ("how it works", " ".join(f"{i}. {h}. {t}" for i, (h, t) in enumerate(STEPS, 1))),
        ("formula", FORMULA + " (" + " · ".join(f"{a} {b}" for a, b in LEGEND) + ")"),
        ("drawing", " · ".join(DIAGRAM) + " · one equation"),
        ("done", " · ".join(f"{a} {b}" for a, b in done_rows())),
        (
            ("result", STATE.sentence + " " + " ".join(result_lines()) + " " + kit.RESULT_LINE)
            if STATE.has_result
            else ("planned", " ".join(NOT_YET) + " " + " ".join(f"{i}. {p}." for i, p in enumerate(PLAN, 1)) + f" {DATE_SLOT}")
        ),
        ("limits", " · ".join(LIMITS)),
        ("started", STARTED + " " + STARTED_LABEL),
        ("team", " · ".join(f"{n}: {r}" for n, r in TEAM)),
        ("QR slot", " ".join(QR)),
        ("footer", FOOTER_RESULT if STATE.has_result else FOOTER),
    ]


def count(text: str) -> int:
    return len(WORD.findall(SLOT.sub(" ", text)))


def build_md() -> str:
    rows = all_text()
    skip = {"formula", "drawing"}
    total = sum(count(t) for b, t in rows if b not in skip)
    slots = [s for b, t in rows if b not in skip for s in SLOT.findall(t)]
    out = [
        "# Handout: the text on the page",
        "",
        "One A4 page, English. Files: `Handout-A4.pdf`, `Handout-A4.png`. Built by `_tools/make_handout_v3.py`.",
        "",
        f"State of the page: {kit.STATE_TITLES[STATE.outcome]}.",
        "",
        f"Words on the page: {total} (labels and headings included; the formula, its legend and the words in the drawing are not counted).",
        "",
        "Slots to fill: " + ", ".join(f"`{s}`" for s in dict.fromkeys(slots)) + ".",
        "",
        "| Block | Text | Words |",
        "|---|---|---|",
    ]
    for block, text in rows:
        n = "" if block in skip else str(count(text))
        out.append(f"| {block} | {text.replace('|', '/')} | {n} |")
    out += [
        "", "## Sources", "",
        "F numbers: `SOURCES.md` in the folder above. N numbers: `SOURCES-v2.md`. V numbers: `SOURCES-v3.md`.",
        "", "| Block | Facts |", "|---|---|",
    ]
    out += [f"| {b} | {f} |" for b, f in SOURCES]
    out.append("")
    return "\n".join(out)


# -------------------------------------------------------------------- html

CSS = """
@page { size: A4; margin: 10mm 11mm 9mm 11mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #FFFFFF; }
body { width: 188mm; height: 277mm; display: flex; flex-direction: column;
       font-family: "Barlow", "Segoe UI", Arial, sans-serif; font-weight: 400; font-size: 9.7pt;
       line-height: 1.32; color: #1C1D20; }
html.preview body { margin: 10mm 11mm 9mm 11mm; }
.mono { font-family: "Martian Mono SemiCond", Consolas, monospace; word-spacing: -0.28em; }
.slot { font-family: "Martian Mono SemiCond", Consolas, monospace; font-size: 0.82em; word-spacing: -0.28em; }

.plate { background: #D9D9D5; border: 0.75pt solid #A3A4A0; border-radius: 2.4mm; padding: 3.6mm 5mm 4.6mm 5mm; }
.plate-top { display: flex; justify-content: space-between; font-size: 7.2pt; color: #4A4C52; margin-bottom: 3mm; }
.plate-main { display: grid; grid-template-columns: 1fr 57mm; column-gap: 8mm; align-items: stretch; }
h1 { font-weight: 600; font-size: 15.4pt; line-height: 1.14; margin: 0 0 2.4mm 0; letter-spacing: -0.005em; }
.sub { font-size: 10.4pt; line-height: 1.28; margin: 0; text-wrap: balance; }
.nb { white-space: nowrap; }
.lcd { background: #C3CAB5; border: 1.4pt solid #55575C; border-radius: 1.6mm; color: #15180F; padding: 2.2mm 3.2mm 1.6mm 3.2mm; }
.lcd .lbl { font-size: 6.8pt; color: #4A5040; margin-bottom: 1.2mm; }
.lcd ul { list-style: none; margin: 0; padding: 0; }
.lcd li { display: flex; align-items: center; gap: 2.3mm; font-weight: 500; font-size: 9.4pt; line-height: 1.2; padding: 1.05mm 0; }
.lamp { width: 2.5mm; height: 2.5mm; border-radius: 50%; flex: none; }
.lamp.on { background: #15180F; }
.lamp.pending { border: 0.62mm solid #F05A0A; }

h2 { font-family: "Martian Mono SemiCond Medium", "Martian Mono SemiCond", Consolas, monospace; font-weight: normal;
     font-size: 7.2pt; color: #4A4C52; margin: 0 0 2mm 0; padding-bottom: 1mm; border-bottom: 0.5pt solid #A3A4A0;
     word-spacing: -0.28em; }
.what { margin-top: 3.8mm; }
.what p { font-size: 10.6pt; line-height: 1.34; margin: 0; max-width: 176mm; }
.hero { margin-top: 3.8mm; }
.unfair { margin: 1.8mm 0 0 0; color: #4A4C52; max-width: 176mm; }
.claim { font-weight: 500; font-size: 18.5pt; line-height: 1.13; letter-spacing: -0.012em; margin: 0.6mm 0 0 0; }

.cols { display: grid; grid-template-columns: 102mm 1fr; column-gap: 8mm; margin-top: 4mm; }
.step { display: grid; grid-template-columns: 7.6mm 1fr; column-gap: 3.2mm; margin-bottom: 2.6mm; }
.step:last-child { margin-bottom: 0; }
.key { width: 7.6mm; height: 7.6mm; background: #E6E6E2; border: 0.6pt solid #A3A4A0; border-bottom: 1.5pt solid #A3A4A0;
       border-radius: 1.1mm; display: flex; align-items: center; justify-content: center;
       font-family: "Martian Mono SemiCond Medium", Consolas, monospace; font-size: 8.8pt; }
h3 { font-weight: 600; font-size: 11.2pt; line-height: 1.2; margin: 1.2mm 0 0.7mm 0; }
.step p { margin: 0; }
.loop { display: block; width: 100%; height: auto; margin: 2.6mm 0 1.8mm 0; }
.formula { display: inline-block; background: #C3CAB5; border: 1pt solid #55575C; border-radius: 1.2mm;
           color: #15180F; padding: 1.5mm 2.8mm; font-size: 8.7pt; word-spacing: -0.12em; white-space: nowrap; }
.formula .gr { font-family: Consolas, "Cascadia Mono", monospace; font-size: 1.12em; line-height: 0; }
.legend { display: grid; grid-template-columns: auto auto; justify-content: start; column-gap: 7mm; row-gap: 0.2mm;
          font-size: 8.4pt; line-height: 1.3; color: #4A4C52; margin: 1.5mm 0 0 0; }
.legend b { font-family: "Martian Mono SemiCond", Consolas, monospace; font-weight: normal; font-size: 0.86em;
            color: #1C1D20; word-spacing: -0.28em; margin-right: 1.2mm; }
.legend .gr { font-family: Consolas, "Cascadia Mono", monospace; font-size: 1.12em; line-height: 0; }

.right section { margin-bottom: 3.6mm; }
.right section:last-child { margin-bottom: 0; }
ul.rows, ol.rows { list-style: none; margin: 0; padding: 0; }
.rows li { display: grid; grid-template-columns: 5.4mm 1fr; padding: 0.95mm 0; border-top: 0.4pt solid #C9C9C4; line-height: 1.26; }
.rows li:first-child { border-top: none; padding-top: 0; }
.rows .dot { width: 2.3mm; height: 2.3mm; border-radius: 50%; background: #1C1D20; margin-top: 1.15mm; }
.rows .num { font-family: "Martian Mono SemiCond Medium", Consolas, monospace; font-size: 7.8pt; color: #4A4C52; padding-top: 0.5mm; }
.rows b { font-weight: 600; }
.notyet { margin: 0 0 1.6mm 0; font-weight: 500; line-height: 1.26; }
.rows li.dated { grid-template-columns: 5.4mm 1fr auto; align-items: baseline; }
.date { border: 0.8pt dashed #4A4C52; border-radius: 0.8mm; padding: 0.1mm 1.4mm 0.2mm 1.4mm;
        font-family: "Martian Mono SemiCond", Consolas, monospace; font-size: 6.6pt; color: #4A4C52;
        word-spacing: -0.28em; white-space: nowrap; }
.plain li { display: block; }
.outcome { margin: 0 0 1.4mm 0; font-weight: 600; font-size: 10.8pt; line-height: 1.24; }
.once { margin: 1.4mm 0 0 0; font-weight: 500; line-height: 1.26; }
.started { margin: 0; line-height: 1.26; }
.tag { margin: 1mm 0 0 0; font-size: 6.6pt; color: #4A4C52; }

.grow { flex: 1 1 auto; min-height: 3mm; }
.bottom { display: grid; grid-template-columns: 1fr 24mm; column-gap: 9mm; align-items: end; }
.team { display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; row-gap: 2.8mm; }
.member .name { font-weight: 600; font-size: 10.4pt; line-height: 1.22; }
.member .role { color: #4A4C52; font-size: 9.2pt; line-height: 1.26; margin-top: 0.5mm; }
.qr { width: 24mm; height: 24mm; border: 0.9pt dashed #4A4C52; border-radius: 1.2mm; display: flex; flex-direction: column;
      align-items: center; justify-content: center; gap: 0.6mm; color: #4A4C52;
      font-family: "Martian Mono SemiCond Medium", Consolas, monospace; font-size: 7.6pt; word-spacing: -0.28em; }
footer { margin-top: 4mm; padding-top: 1.7mm; border-top: 0.5pt solid #A3A4A0; font-size: 6.9pt; color: #4A4C52; }
"""


def font_face(family: str, weight: int, path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return (
        f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: normal; '
        f'src: url("data:font/ttf;base64,{data}") format("truetype"); }}'
    )


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def slots(text: str) -> str:
    """Escape, and mark every [slot] so it reads as a blank to fill."""
    return SLOT.sub(lambda m: f'<span class="slot">{m.group(0)}</span>', esc(text))


def keep_hyphens(text: str) -> str:
    """Escape, and keep each hyphenated word on one line."""
    return re.sub(r"[A-Za-z]+(?:-[A-Za-z]+)+", lambda m: f'<span class="nb">{m.group(0)}</span>', esc(text))


def greek(text: str) -> str:
    """The two families have no alpha: take it from a system font."""
    return esc(text).replace("α", '<span class="gr">α</span>')


def loop_svg() -> str:
    """The feedback loop of slide 4, redrawn small. Units: 1 = about 0.25 mm."""
    ink, ink2, key = "#1C1D20", "#4A4C52", "#E6E6E2"
    y, fy = 46, 94
    blocks = ((70, 92, "controller"), (184, 104, "limit + delay"), (310, 78, "model"))
    p: list[str] = [
        '<svg class="loop" viewBox="0 0 440 117" xmlns="http://www.w3.org/2000/svg" role="img" '
        'aria-label="Feedback loop: target, controller, limit and delay, model, output; the measurement returns to the controller">',
        f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto">'
        f'<path d="M0 0 L10 5 L0 10 z" fill="{ink}"/></marker></defs>',
        f'<g fill="none" stroke="{ink}" stroke-width="1.1">',
        # target to the summing point, and on through the three blocks
        f'<circle cx="12" cy="{y}" r="2.6" fill="#FFFFFF"/>',
        f'<path d="M14.6 {y} H39" marker-end="url(#a)"/>',
        f'<circle cx="47" cy="{y}" r="8" fill="#FFFFFF"/>',
        f'<path d="M41.3 {y - 5.7} L52.7 {y + 5.7} M52.7 {y - 5.7} L41.3 {y + 5.7}"/>',
        f'<path d="M55 {y} H69" marker-end="url(#a)"/>',
        f'<path d="M162 {y} H183" marker-end="url(#a)"/>',
        f'<path d="M288 {y} H309" marker-end="url(#a)"/>',
        f'<path d="M388 {y} H436" marker-end="url(#a)"/>',
        # disturbance into the model
        f'<path d="M349 6 V29" marker-end="url(#a)"/>',
        # feedback with measurement noise
        f'<path d="M406 {y} V{fy} H263" marker-end="url(#a)"/>',
        f'<circle cx="254" cy="{fy}" r="8" fill="#FFFFFF"/>',
        f'<path d="M248.3 {fy - 5.7} L259.7 {fy + 5.7} M259.7 {fy - 5.7} L248.3 {fy + 5.7}"/>',
        f'<path d="M246 {fy} H47 V{y + 9}" marker-end="url(#a)"/>',
        f'<path d="M254 {fy + 22} V{fy + 9}" marker-end="url(#a)"/>',
        "</g>",
        f'<circle cx="406" cy="{y}" r="2.2" fill="{ink}"/>',
    ]
    for x, w, label in blocks:
        p.append(f'<rect x="{x}" y="{y - 16}" width="{w}" height="32" fill="{key}" stroke="{ink}" stroke-width="1.1"/>')
        p.append(
            f'<text x="{x + w / 2}" y="{y + 4.8}" text-anchor="middle" font-family="Barlow" font-weight="600" '
            f'font-size="14.5" fill="{ink}">{esc(label)}</text>'
        )
    labels = (
        (4, 30, "start", ink, "target"),
        (438, 30, "end", ink, "output"),
        (342, 15, "end", ink, "disturbance"),
        (262, fy + 21, "start", ink, "noise"),
        (70, fy - 7, "start", ink2, "measurement"),
        (349, 76, "middle", ink2, "one equation"),
    )
    for x, ty, anchor, color, label in labels:
        p.append(
            f'<text x="{x}" y="{ty}" text-anchor="{anchor}" font-family="Barlow" font-weight="500" '
            f'font-size="13" fill="{color}">{esc(label)}</text>'
        )
    p.append(f'<text x="33" y="62" text-anchor="middle" font-family="Barlow" font-weight="500" font-size="12" fill="{ink}">−</text>')
    p.append("</svg>")
    return "".join(p)


def build_html(font_dir: Path) -> str:
    faces = "\n".join(
        (
            font_face("Barlow", 400, font_dir / "Barlow-Regular.ttf"),
            font_face("Barlow", 500, font_dir / "Barlow-Medium.ttf"),
            font_face("Barlow", 600, font_dir / "Barlow-SemiBold.ttf"),
            font_face("Martian Mono SemiCond", 400, font_dir / "MartianMonoSemiCond-Regular.ttf"),
            font_face("Martian Mono SemiCond Medium", 400, font_dir / "MartianMonoSemiCond-Medium.ttf"),
        )
    )
    status = "".join(f'<li><i class="lamp {lamp}"></i>{esc(text)}</li>' for text, lamp in status_rows())
    plate = (
        '<header class="plate">'
        f'<div class="plate-top mono"><span>{esc(EVENT)}</span><span>{esc(PLACE)}</span></div>'
        '<div class="plate-main">'
        f'<div><h1>{esc(TITLE)}</h1><p class="sub">{keep_hyphens(SUBTITLE)}</p></div>'
        f'<div class="lcd"><div class="lbl mono">status</div><ul>{status}</ul></div>'
        "</div></header>"
    )
    what = f'<section class="what"><h2>what it is</h2><p>{esc(WHAT)}</p></section>'
    hero = (
        '<section class="hero"><h2>our contribution</h2>'
        f'<p class="claim">{"<br>".join(esc(line) for line in CONTRIBUTION)}</p>'
        f'<p class="unfair">{esc(UNFAIR)}</p></section>'
    )

    legend = "".join(f"<span><b>{greek(a)}</b>{esc(b)}</span>" for a, b in LEGEND)
    step_html = []
    for i, (head, text) in enumerate(STEPS, 1):
        extra = ""
        if i == 1:
            extra = (
                loop_svg()
                + f'<div class="formula mono">{greek(FORMULA)}</div>'
                + f'<div class="legend">{legend}</div>'
            )
        step_html.append(
            f'<div class="step"><div class="key">{i}</div><div><h3>{esc(head)}</h3><p>{esc(text)}</p>{extra}</div></div>'
        )
    left = f'<div class="left"><h2>how it works</h2>{"".join(step_html)}</div>'

    done = "".join(f'<li><i class="dot"></i><span><b>{esc(a)}</b> {esc(b)}</span></li>' for a, b in done_rows())
    plan = []
    for i, text in enumerate(PLAN, 1):
        if i == 3:
            plan.append(
                f'<li class="dated"><span class="num">{i}</span><span>{esc(text)}</span>'
                f'<span class="date">{esc(DATE_SLOT)}</span></li>'
            )
        else:
            plan.append(f'<li><span class="num">{i}</span><span>{esc(text)}</span></li>')
    if STATE.has_result:
        facts = "".join(f"<li>{slots(x)}</li>" for x in result_lines())
        middle = (
            f'<section><h2>result · final test {slots(STATE.get("[date of test]"))}</h2>'
            f'<p class="outcome">{esc(STATE.sentence)}</p><ul class="rows plain">{facts}</ul>'
            f'<p class="once">{esc(kit.RESULT_LINE)}</p></section>'
        )
    else:
        middle = (
            f'<section><h2>planned</h2><p class="notyet">{"<br>".join(esc(x) for x in NOT_YET)}</p>'
            f'<ol class="rows">{"".join(plan)}</ol></section>'
        )
    right = (
        '<div class="right">'
        f'<section><h2>done</h2><ul class="rows">{done}</ul></section>'
        f"{middle}"
        f'<section><h2>limits</h2><p class="started">{esc(" · ".join(LIMITS))}</p></section>'
        f'<section><h2>started</h2><p class="started">{esc(STARTED)}</p><p class="tag mono">{esc(STARTED_LABEL)}</p></section>'
        "</div>"
    )

    team = "".join(
        f'<div class="member"><div class="name">{slots(n)}</div><div class="role">{slots(r)}</div></div>' for n, r in TEAM
    )
    bottom = (
        '<div class="bottom">'
        f'<section><h2>team</h2><div class="team">{team}</div></section>'
        f'<div class="qr"><span>{esc(QR[0])}</span><span>{esc(QR[1])}</span></div>'
        "</div>"
    )
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>FusionMind · WISPO 2026 · handout</title><style>{faces}\n{CSS}</style></head><body>"
        f'{plate}{what}{hero}<div class="cols">{left}{right}</div><div class="grow"></div>{bottom}'
        f'<footer class="mono">{esc(FOOTER_RESULT if STATE.has_result else FOOTER)}</footer></body></html>'
    )


def main(argv: list[str]) -> int:
    global STATE
    parser = argparse.ArgumentParser()
    parser.add_argument("--fonts", required=True)
    parser.add_argument("--state", required=True)
    parser.add_argument("--html", required=True)
    parser.add_argument("--text", required=True)
    parser.add_argument("--accept-stated-outcome", action="store_true")
    args = parser.parse_args(argv)
    try:
        STATE = kit.state_from_arg(args.state, args.accept_stated_outcome)
    except kit.ResultError as error:
        print("RESULT FILE PROBLEM:", error)
        return 2
    page = Path(args.html)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(build_html(Path(args.fonts)), encoding="utf-8", newline="\n")
    text = Path(args.text)
    text.parent.mkdir(parents=True, exist_ok=True)
    text.write_text(build_md(), encoding="utf-8", newline="\n")
    total = sum(count(t) for b, t in all_text() if b not in {"formula", "drawing"})
    print(f"written: {page.name}, {text.name} · state: {STATE.outcome} · words on the page: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
