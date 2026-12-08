"""Build the one-page A4 handout of kit v4 (English) as an HTML page with the fonts inside.

Usage: python make_handout_v4.py --fonts <font folder> --html <out.html> --text <Handout-text.md>
Print the HTML with print_handout.py (PDF, PNG, the smallest text size).

No result: the comparison is not run before WISPO, so the page shows the method, the engineering checks
and the status. The team (names, schools, roles), the QR link and the AI-tools sentence come from TEAM.toml
(team.py). Every fact comes from the science owner's package b of 8 December (sanzhar-2026-12-08b; the old
package only where b is silent): SOURCES gives the file and line,
and Handout-text.md repeats them. No text on the page is smaller than 9 pt.
"""

from __future__ import annotations

import argparse
import base64
import html
import re
import sys
from pathlib import Path

import team as tm

TEAM = tm.load()
EVENT = f"WISPO 2026 · team {TEAM.name} · {TEAM.team_id}"
# (text, lamp): the official status line of the package
STATUS = (
    ("Research prototype", "on"),
    ("No fusion or plasma simulation", "on"),
    ("Controller tuners implemented", "on"),
    ("Experiments pending", "pending"),
)
CONTEXT = (
    "The title names the long-term direction. This study is one dimensionless feedback equation; "
    "it simulates no plasma, reactor or engine. Possible use, still to be evaluated: teaching fair "
    "comparisons of tuning methods."
)
# canon b: the prediction is a test question (Proposed-offline-wording.md line 19, word for word)
TEST = (
    "The planned comparison asks whether cross-entropy search reduces tracking error enough to meet the "
    "preregistered decision rule, which also accounts for failures."
)
PENDING = "The comparison is pending."

# (heading, text); step 1 is told by the drawing, the equation and its legend
STEPS = (
    ("One model, one loop", ""),
    (
        "Two searches, the same budget",
        "Grid search tries settings on a fixed grid. Cross-entropy search samples settings and refits around "
        "the best ones. Both tune the same three PID settings with the same simulator-call budget, bounds, "
        "cases and score.",
    ),
    (
        "Rules before results",
        "Freeze the rules, tune both searches, freeze the settings, then test once on unseen cases. "
        "Every attempt is recorded.",
    ),
    (
        "Paired cases, one score",
        "Both tuned controllers run the same unseen cases. The score is the total gap between target and true "
        "state; lower means less tracking error. The report gives the median difference, its interval and "
        "every failure, whatever the outcome.",
    ),
)
FORMULA = "x[k+1] = x[k] + α(K · u_eff[k] − x[k]) + w[k]"
LEGEND = (("x", "state, no units"), ("u_eff", "limited, delayed command"), ("w", "disturbance"), ("α, K", "constants"))
SCORE = "score: IAE = dt × sum of |r[k] − y[k]|"
DIAGRAM = ("target", "controller", "limit + delay", "model", "output", "disturbance", "noise", "measurement")

# (number, rest of the sentence)
CHECKS = (
    ("39", "local packages rebuilt the Python environment offline. Its record matched byte for byte."),
    ("3", "synthetic run pairs matched exactly: the same inputs, candidate files and summaries."),
    ("1", "added newline in a copy of a saved run: rejected. The unchanged copy: accepted."),
)
CHECKS_NOTE = "Shown on one Mac and one macOS build only."
# (lamp, lead, rest)
STANDS = (
    ("on", "Built:", "simulator, PID controller, both searches, paired test harness."),
    ("off", "Not yet:", "the rules are drafted, not frozen; the final comparison has not been run."),
)
LIMITS = (
    "One state, no units",
    "No plasma, reactor or engine",
    "No hardware data",
    "Exact repeats shown on one computer",
    "Unseen cases kept apart by a procedure, not a lock",
)
FOOTER = "FusionMind · research prototype · experiments pending"

MH = "Manuscript.html"  # package b: big/FusionMind-Final-Team-Review/03-Manuscript/source
PW = "Proposed-offline-wording.md"  # package b: big/FusionMind-Final-Team-Review
TR = "TEAM-ROSTER.md"  # package b: small/Publication-v3
VR = "Verification-report.md"  # package b: big/FusionMind-Final-Team-Review
EV = "old package, Engineering-evidence.md"  # sanzhar-2026-12-08: 04-Team-only/December-07-Team-review
# where each block comes from (package b of 8 December; file:line)
SOURCES = (
    ("Title, subtitle, status", f"{MH}:91, {MH}:92, {MH}:93"),
    ("Team, affiliations, roles, code, country", f"{TR}:7, {TR}:8, {TR}:13-15, {TR}:17; TEAM.toml"),
    ("What we built: main line and context", f"{MH}:108"),
    ("Possible use", f"{MH}:109"),
    ("Question, the planned test, pending", f"{MH}:119, {PW}:19"),
    ("Step 1, drawing, equation, legend", f"{MH}:124, {MH}:125, {MH}:157"),
    ("Step 2", f"{MH}:103, {MH}:161"),
    ("Step 3", f"{MH}:171, {MH}:200, {MH}:253"),
    ("Step 4 and the score", f"{MH}:171, {MH}:203, {MH}:204"),
    ("Checks: 39 packages, byte-identical record", f"{EV}:5 (named as the record in {VR}:22); {MH}:104, {MH}:234"),
    ("Checks: 3 synthetic run pairs", f"{MH}:104, {MH}:235"),
    ("Checks: 1 added newline, unchanged copy", f"{MH}:104, {MH}:236"),
    ("Checks: one Mac, one macOS build", f"{MH}:104, {MH}:241"),
    ("Where it stands", f"{MH}:93, {MH}:211, {MH}:214, {MH}:263"),
    ("Limits", f"{MH}:108, {MH}:252, {MH}:253"),
)

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’/-]*")


def all_text() -> list[tuple[str, str]]:
    """(block, text) for every piece of text on the page, in reading order."""
    members = " · ".join(f"{m.name}, {m.place}, {m.role}" for m in TEAM.members)
    rows = [
        ("top line", f"{EVENT} · {TEAM.country}"),
        ("title", tm.TITLE),
        ("subtitle", tm.SUBTITLE),
        ("status", "status · " + " · ".join(t for t, _ in STATUS)),
        ("what we built", f"{tm.MAIN_LINE} {CONTEXT}"),
        ("the question", f"{tm.QUESTION} The planned test. {TEST} {PENDING}"),
        ("how it works", " ".join(f"{i}. {h}. {t}".rstrip() for i, (h, t) in enumerate(STEPS, 1))),
        ("equation", FORMULA + " (" + " · ".join(f"{a} {b}" for a, b in LEGEND) + ")"),
        ("score", SCORE),
        ("drawing", " · ".join(DIAGRAM) + " · one equation"),
        ("what the checks show", " ".join(f"{n} {t}" for n, t in CHECKS) + " " + CHECKS_NOTE),
        ("where it stands", " ".join(f"{a} {b}" for _, a, b in STANDS)),
        ("limits", " · ".join(LIMITS)),
        ("team", members),
        ("QR", TEAM.qr),
        ("footer", FOOTER + (f" · {link_text()}" if TEAM.qr_ready else "")),
    ]
    if TEAM.ai_tools:
        rows.insert(-2, ("AI tools", TEAM.ai_tools))
    return rows


def count(text: str) -> int:
    return len(WORD.findall(text))


def link_text() -> str:
    return TEAM.qr.removeprefix("https://").rstrip("/")


def build_md() -> str:
    rows = all_text()
    skip = {"equation", "score", "drawing"}
    total = sum(count(t) for b, t in rows if b not in skip)
    left = [p for p in ("[role]", "[QR link]") if any(p in t for _, t in rows)]
    out = [
        "# Handout: the text on the page",
        "",
        "One A4 page, English. Files: `Handout-A4.pdf`, `Handout-A4.png`. Built by `_tools/make_handout_v4.py`.",
        "",
        "No result on the page: the comparison is not run before WISPO.",
        "",
        f"Words on the page: {total} (labels and headings included; the equation, the score line and the words in the drawing are not counted).",
        "",
        ("Placeholders for the team (filled in `_tools/TEAM.toml`): " + ", ".join(f"`{p}`" for p in left) + ".")
        if left else "No placeholders left.",
        "",
        "| Block | Text | Words |",
        "|---|---|---|",
    ]
    for block, text in rows:
        n = "" if block in skip else str(count(text))
        out.append(f"| {block} | {text.replace('|', '/')} | {n} |")
    out += [
        "", "## Sources", "",
        "Files of the package `sanzhar-2026-12-08b` (the canon since 8 December, 23:45): `Manuscript.html` in "
        "`big/FusionMind-Final-Team-Review/03-Manuscript/source`, `Proposed-offline-wording.md` and "
        "`Verification-report.md` in `big/FusionMind-Final-Team-Review`, `TEAM-ROSTER.md` in `small/Publication-v3`. "
        "Where package b is silent, the old package `sanzhar-2026-12-08`: `Engineering-evidence.md` in "
        "`04-Team-only/December-07-Team-review`.",
        "", "| Block | File and line |", "|---|---|",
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
       font-family: "Barlow", "Segoe UI", Arial, sans-serif; font-weight: 400; font-size: 9.3pt;
       line-height: 1.26; color: #1C1D20; }
html.preview body { margin: 10mm 11mm 9mm 11mm; }
.mono { font-family: "Martian Mono SemiCond", Consolas, monospace; word-spacing: -0.28em; }

.plate { background: #D9D9D5; border: 0.75pt solid #A3A4A0; border-radius: 2.4mm; padding: 3mm 5mm 3.6mm 5mm; }
.plate-top { display: flex; justify-content: space-between; font-size: 9pt; color: #4A4C52; margin-bottom: 2.6mm; }
.plate-main { display: grid; grid-template-columns: 1fr 60mm; column-gap: 8mm; align-items: stretch; }
h1 { font-weight: 600; font-size: 15pt; line-height: 1.14; margin: 0 0 2mm 0; letter-spacing: -0.005em; }
.sub { font-size: 10.4pt; line-height: 1.28; margin: 0; text-wrap: balance; }
.nb { white-space: nowrap; }
.lcd { background: #C3CAB5; border: 1.4pt solid #55575C; border-radius: 1.6mm; color: #15180F; padding: 2mm 3.2mm 1.4mm 3.2mm; }
.lcd .lbl { font-size: 9pt; color: #4A5040; margin-bottom: 0.6mm; }
.lcd ul { list-style: none; margin: 0; padding: 0; }
.lcd li { display: flex; align-items: center; gap: 2.3mm; font-weight: 500; font-size: 9.6pt; line-height: 1.2; padding: 0.9mm 0; }
.lamp { width: 2.5mm; height: 2.5mm; border-radius: 50%; flex: none; }
.lamp.on { background: #15180F; }
.lamp.pending { border: 0.62mm solid #F05A0A; }

h2 { font-family: "Martian Mono SemiCond Medium", "Martian Mono SemiCond", Consolas, monospace; font-weight: normal;
     font-size: 9pt; color: #4A4C52; margin: 0 0 1.4mm 0; padding-bottom: 0.7mm; border-bottom: 0.5pt solid #A3A4A0;
     word-spacing: -0.28em; }
.built { margin-top: 3mm; }
.claim { font-weight: 600; font-size: 15.8pt; line-height: 1.16; letter-spacing: -0.01em; margin: 0; text-wrap: balance; }
.context { font-size: 9.8pt; line-height: 1.3; margin: 1.2mm 0 0 0; max-width: 182mm; }
.question { margin-top: 3mm; }
.q { font-weight: 600; font-size: 11.4pt; line-height: 1.26; margin: 0; }
.hyp { margin-top: 1.6mm; }
.hyp p { margin: 0; line-height: 1.3; }
.hyp b { font-weight: 600; }
.sq { display: inline-block; width: 2.4mm; height: 2.4mm; background: #F05A0A; margin-right: 1.6mm; vertical-align: 0.05em; }

.cols { display: grid; grid-template-columns: 100mm 1fr; column-gap: 8mm; margin-top: 3mm; }
.step { display: grid; grid-template-columns: 7.2mm 1fr; column-gap: 3mm; margin-bottom: 1.8mm; }
.step:last-child { margin-bottom: 0; }
.key { width: 7.2mm; height: 7.2mm; background: #E6E6E2; border: 0.6pt solid #A3A4A0; border-bottom: 1.5pt solid #A3A4A0;
       border-radius: 1.1mm; display: flex; align-items: center; justify-content: center;
       font-family: "Martian Mono SemiCond Medium", Consolas, monospace; font-size: 9pt; }
h3 { font-weight: 600; font-size: 10.8pt; line-height: 1.2; margin: 0.8mm 0 0.4mm 0; }
.step p { margin: 0; }
.figure { margin: 0 0 2.2mm 0; }
.loop { display: block; width: 100%; height: auto; margin: 0 0 1.4mm 0; }
.formula { display: inline-block; background: #C3CAB5; border: 1pt solid #55575C; border-radius: 1.2mm;
           color: #15180F; padding: 1.3mm 2.6mm; font-size: 9.2pt; word-spacing: -0.12em; white-space: nowrap; }
.gr { font-family: Consolas, "Cascadia Mono", monospace; font-size: 1.1em; line-height: 0; }
.legend { display: flex; flex-wrap: wrap; column-gap: 4.6mm; row-gap: 0.2mm; font-size: 9pt; line-height: 1.3;
          color: #4A4C52; margin: 1.2mm 0 0 0; }
.legend b { font-family: "Martian Mono SemiCond", Consolas, monospace; font-weight: normal;
            color: #1C1D20; word-spacing: -0.28em; margin-right: 1.2mm; }
.score { font-size: 9.2pt; margin: 1.2mm 0 0 0; white-space: nowrap; }

.right section { margin-bottom: 3.4mm; }
.right section:last-child { margin-bottom: 0; }
ul.checks { list-style: none; margin: 0; padding: 0; }
.checks li { display: grid; grid-template-columns: 11mm 1fr; column-gap: 2mm; padding: 1.2mm 0; border-top: 0.4pt solid #C9C9C4;
             line-height: 1.26; align-items: start; }
.checks li:first-child { border-top: none; padding-top: 0; }
.big { font-family: "Martian Mono SemiCond Medium", Consolas, monospace; font-size: 17pt; line-height: 1; text-align: right;
       padding-top: 0.3mm; }
.note { margin: 1.2mm 0 0 0; color: #4A4C52; line-height: 1.26; }
ul.stands { list-style: none; margin: 0; padding: 0; }
.stands li { display: grid; grid-template-columns: 4.6mm 1fr; padding: 0.7mm 0; line-height: 1.26; }
.stands .lamp { margin-top: 1.05mm; }
.lamp.off { border: 0.45mm solid #1C1D20; }
.stands b { font-weight: 600; }
ul.limits { list-style: none; margin: 0; padding: 0; }
.limits li { padding: 0.55mm 0 0.55mm 4.6mm; position: relative; line-height: 1.26; }
.limits li::before { content: ""; position: absolute; left: 0.4mm; top: 2.2mm; width: 1.6mm; height: 0.5mm; background: #1C1D20; }

.grow { flex: 1 1 auto; min-height: 2mm; }
.bottom { display: grid; grid-template-columns: 1fr 26mm; column-gap: 8mm; align-items: end; }
.team { display: grid; column-gap: 6mm; }
.member .name { font-weight: 600; font-size: 10.4pt; line-height: 1.22; }
.member .place, .member .role { color: #4A4C52; font-size: 9.2pt; line-height: 1.28; }
.member .place { margin-top: 0.4mm; }
.ai { margin: 1.8mm 0 0 0; color: #4A4C52; font-size: 9pt; line-height: 1.26; }
.qr { width: 26mm; height: 26mm; border: 0.9pt dashed #4A4C52; border-radius: 1.2mm; display: flex;
      align-items: center; justify-content: center; color: #4A4C52;
      font-family: "Martian Mono SemiCond Medium", Consolas, monospace; font-size: 9pt; word-spacing: -0.28em; }
.qr-img { display: block; width: 26mm; height: 26mm; image-rendering: pixelated; }
footer { margin-top: 3mm; padding-top: 1.6mm; border-top: 0.5pt solid #A3A4A0; font-size: 9pt; color: #4A4C52;
         display: flex; justify-content: space-between; }
"""


def font_face(family: str, weight: int, path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return (
        f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: normal; '
        f'src: url("data:font/ttf;base64,{data}") format("truetype"); }}'
    )


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def keep_hyphens(text: str) -> str:
    """Escape, and keep each hyphenated word on one line."""
    return re.sub(r"[A-Za-z]+(?:-[A-Za-z]+)+", lambda m: f'<span class="nb">{m.group(0)}</span>', esc(text))


def greek(text: str) -> str:
    """The two families have no alpha: take it from a system font."""
    return esc(text).replace("α", '<span class="gr">α</span>')


def loop_svg() -> str:
    """The feedback loop of slide 4, redrawn small. At 100 mm wide one unit is 0.227 mm, so 14.5 units is 9.3 pt."""
    ink, ink2, key = "#1C1D20", "#4A4C52", "#E6E6E2"
    y, fy = 40, 86
    blocks = ((70, 92, "controller"), (184, 112, "limit + delay"), (318, 78, "model"))
    p: list[str] = [
        '<svg class="loop" viewBox="0 0 440 108" xmlns="http://www.w3.org/2000/svg" role="img" '
        'aria-label="Feedback loop: target, controller, limit and delay, model, output; the measurement returns to the controller">',
        f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto">'
        f'<path d="M0 0 L10 5 L0 10 z" fill="{ink}"/></marker></defs>',
        f'<g fill="none" stroke="{ink}" stroke-width="1.1">',
        f'<circle cx="12" cy="{y}" r="2.6" fill="#FFFFFF"/>',
        f'<path d="M14.6 {y} H39" marker-end="url(#a)"/>',
        f'<circle cx="47" cy="{y}" r="8" fill="#FFFFFF"/>',
        f'<path d="M41.3 {y - 5.7} L52.7 {y + 5.7} M52.7 {y - 5.7} L41.3 {y + 5.7}"/>',
        f'<path d="M55 {y} H69" marker-end="url(#a)"/>',
        f'<path d="M162 {y} H183" marker-end="url(#a)"/>',
        f'<path d="M296 {y} H317" marker-end="url(#a)"/>',
        f'<path d="M396 {y} H436" marker-end="url(#a)"/>',
        f'<path d="M357 3 V{y - 17}" marker-end="url(#a)"/>',
        f'<path d="M412 {y} V{fy} H263" marker-end="url(#a)"/>',
        f'<circle cx="254" cy="{fy}" r="8" fill="#FFFFFF"/>',
        f'<path d="M248.3 {fy - 5.7} L259.7 {fy + 5.7} M259.7 {fy - 5.7} L248.3 {fy + 5.7}"/>',
        f'<path d="M246 {fy} H47 V{y + 9}" marker-end="url(#a)"/>',
        f'<path d="M254 {fy + 20} V{fy + 9}" marker-end="url(#a)"/>',
        "</g>",
        f'<circle cx="412" cy="{y}" r="2.2" fill="{ink}"/>',
    ]
    for x, w, label in blocks:
        p.append(f'<rect x="{x}" y="{y - 16}" width="{w}" height="32" fill="{key}" stroke="{ink}" stroke-width="1.1"/>')
        p.append(
            f'<text x="{x + w / 2}" y="{y + 5}" text-anchor="middle" font-family="Barlow" font-weight="600" '
            f'font-size="15" fill="{ink}">{esc(label)}</text>'
        )
    labels = (
        (4, y - 17, "start", ink, "target"),
        (438, y - 17, "end", ink, "output"),
        (349, 13, "end", ink, "disturbance"),
        (264, fy + 19, "start", ink, "noise"),
        (70, fy - 6, "start", ink2, "measurement"),
        (357, y + 33, "middle", ink2, "one equation"),
        (33, y + 18, "middle", ink, "−"),
    )
    for x, ty, anchor, color, label in labels:
        p.append(
            f'<text x="{x}" y="{ty}" text-anchor="{anchor}" font-family="Barlow" font-weight="500" '
            f'font-size="14.5" fill="{color}">{esc(label)}</text>'
        )
    p.append("</svg>")
    return "".join(p)


def qr_block() -> str:
    if TEAM.qr_ready:
        data = base64.b64encode(tm.QR_PNG.read_bytes()).decode("ascii")
        return f'<img class="qr-img" alt="QR code: {esc(TEAM.qr)}" src="data:image/png;base64,{data}">'
    return f'<div class="qr">{esc(TEAM.qr)}</div>'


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
    status = "".join(f'<li><i class="lamp {lamp}"></i>{esc(text)}</li>' for text, lamp in STATUS)
    plate = (
        '<header class="plate">'
        f'<div class="plate-top mono"><span>{esc(EVENT)}</span><span>{esc(TEAM.country)}</span></div>'
        '<div class="plate-main">'
        f'<div><h1>{esc(tm.TITLE)}</h1><p class="sub">{keep_hyphens(tm.SUBTITLE)}</p></div>'
        f'<div class="lcd"><div class="lbl mono">status</div><ul>{status}</ul></div>'
        "</div></header>"
    )
    built = (
        '<section class="built"><h2>what we built</h2>'
        f'<p class="claim">{esc(tm.MAIN_LINE)}</p><p class="context">{esc(CONTEXT)}</p></section>'
    )
    question = (
        '<section class="question"><h2>the question</h2>'
        f'<p class="q">{keep_hyphens(tm.QUESTION)}</p>'
        f'<div class="hyp"><p><b>The planned test.</b> {keep_hyphens(TEST)} '
        f'<i class="sq"></i><b>{esc(PENDING)}</b></p></div></section>'
    )

    legend = "".join(f"<span><b>{greek(a)}</b>{esc(b)}</span>" for a, b in LEGEND)
    figure = (
        f'<div class="figure">{loop_svg()}'
        f'<div class="formula mono">{greek(FORMULA)}</div><div class="legend">{legend}</div></div>'
    )
    step_html = []
    for i, (head, text) in enumerate(STEPS, 1):
        extra = f'<p class="score mono">{esc(SCORE)}</p>' if i == 4 else ""
        body = f"<p>{keep_hyphens(text)}</p>" if text else ""
        step_html.append(
            f'<div class="step"><div class="key">{i}</div><div><h3>{esc(head)}</h3>{body}{extra}</div></div>'
        )
        if i == 1:
            step_html.append(figure)
    left = f'<div class="left"><h2>how it works</h2>{"".join(step_html)}</div>'

    checks = "".join(f'<li><span class="big">{esc(n)}</span><span>{esc(t)}</span></li>' for n, t in CHECKS)
    stands = "".join(
        f'<li><i class="lamp {lamp}"></i><span><b>{esc(a)}</b> {esc(b)}</span></li>' for lamp, a, b in STANDS
    )
    limits = "".join(f"<li>{esc(x)}</li>" for x in LIMITS)
    right = (
        '<div class="right">'
        f'<section><h2>what the checks show</h2><ul class="checks">{checks}</ul>'
        f'<p class="note">{esc(CHECKS_NOTE)}</p></section>'
        f'<section><h2>where it stands</h2><ul class="stands">{stands}</ul></section>'
        f'<section><h2>limits</h2><ul class="limits">{limits}</ul></section>'
        "</div>"
    )

    # members with the same affiliation and role share one column, as on slide 11 and in the manuscript byline
    groups: list[tuple[list[str], str, str]] = []
    for m in TEAM.members:
        if groups and groups[-1][1:] == (m.place, m.role):
            groups[-1][0].append(m.name)
        else:
            groups.append(([m.name], m.place, m.role))
    members = "".join(
        '<div class="member">' + "".join(f'<div class="name">{esc(n)}</div>' for n in names)
        + f'<div class="place">{esc(place)}</div><div class="role">{esc(role)}</div></div>'
        for names, place, role in groups
    )
    ai = f'<p class="ai">{esc(TEAM.ai_tools)}</p>' if TEAM.ai_tools else ""
    bottom = (
        '<div class="bottom">'
        f'<section><h2>team</h2><div class="team" style="grid-template-columns: repeat({len(groups)}, 1fr)">'
        f"{members}</div>{ai}</section>"
        f"{qr_block()}"
        "</div>"
    )
    link = f"<span>{esc(link_text())}</span>" if TEAM.qr_ready else ""
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>FusionMind · WISPO 2026 · handout</title><style>{faces}\n{CSS}</style></head><body>"
        f'{plate}{built}{question}<div class="cols">{left}{right}</div><div class="grow"></div>{bottom}'
        f'<footer class="mono"><span>{esc(FOOTER)}</span>{link}</footer></body></html>'
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fonts", required=True)
    parser.add_argument("--html", required=True)
    parser.add_argument("--text", required=True)
    args = parser.parse_args(argv)
    page = Path(args.html)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(build_html(Path(args.fonts)), encoding="utf-8", newline="\n")
    text = Path(args.text)
    text.parent.mkdir(parents=True, exist_ok=True)
    text.write_text(build_md(), encoding="utf-8", newline="\n")
    total = sum(count(t) for b, t in all_text() if b not in {"equation", "score", "drawing"})
    print(f"written: {page.name}, {text.name} · words on the page: {total} · QR: {'picture' if TEAM.qr_ready else TEAM.qr}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
