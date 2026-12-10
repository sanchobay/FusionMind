"""Design preview for the lab redesign, stage 1: three looks of step 4 "Check your own".

Not part of the lab. It draws one static screen per look from the made-up example files,
checked by the same judge the lab uses (dashboard/backend/lab_check.py). The lab itself is
untouched. Run from the repository root:

    streamlit run dashboard/design_preview.py

The address picks what is shown: ``?v=1|2|3&state=fair|caught&theme=light|dark``.
Add ``&still=1`` to skip the opening sequence (rules light up, then the stamp lands).
Styles and fonts (SIL OFL, local files) live in dashboard/design/lab-redesign/.
"""

from __future__ import annotations

import base64
import hashlib
import statistics
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from dashboard.backend import lab_check
from fusionmind_judge import check as judge

HERE = Path(__file__).resolve().parent / "design" / "lab-redesign"
VARIANTS = {"1": "Protocol", "2": "Console", "3": "Certificate"}
STATES = {"fair": "fair", "caught": "peek"}  # state -> example file key
STEPS = ("Rig it", "The judge", "Certificate", "Check your own")
FONTS = {  # family -> [(file, weight, style)]
    "Crimson Pro": [
        ("CrimsonPro-Regular", 400, "normal"),
        ("CrimsonPro-Italic", 400, "italic"),
    ],
    "Instrument Sans": [
        ("InstrumentSans-Regular", 400, "normal"),
        ("InstrumentSans-Bold", 700, "normal"),
    ],
    "Big Shoulders": [
        ("BigShoulders-Regular", 400, "normal"),
        ("BigShoulders-Bold", 700, "normal"),
    ],
    "Work Sans": [("WorkSans-Regular", 400, "normal")],
    "Gloock": [("Gloock-Regular", 400, "normal")],
    "JetBrains Mono": [("JetBrainsMono-Regular", 400, "normal")],
}
USES = {
    "1": ("Crimson Pro", "Instrument Sans", "JetBrains Mono"),
    "2": ("Big Shoulders", "Instrument Sans", "JetBrains Mono"),
    "3": ("Gloock", "Work Sans", "JetBrains Mono"),
}


# ---------------------------------------------------------------- data


@st.cache_data
def _data(key: str) -> dict:
    """Everything one screen shows, from one example file."""
    demo = lab_check.CheckDemo()
    try:
        c = demo.example(key)
    finally:
        demo.close()
    r = c.result
    rows = judge.read_rows(lab_check.example_path(key).read_text(encoding="utf-8"))
    a, b = r.methods
    caught_lines: set[int] = set()
    for rule in r.rules:
        for f in rule.findings:
            for part in f.lines.removeprefix("rows ").split(", "):
                lo, _, hi = part.replace("–", "-").partition("-")
                if lo.strip().isdigit():
                    caught_lines |= set(range(int(lo), int(hi or lo) + 1))
    strips = {}
    for m in (a, b):
        mine = [x for x in rows if x.method == m and x.error is not None]
        scored = [
            x for x in mine if x.split == judge.CHECK
        ] or mine  # what the file scores it on
        strips[m] = [(x.error, x.line in caught_lines) for x in scored]
    o = r.outcome
    return {
        "name": c.name,
        "label": c.label,
        "fair": r.fair,
        "methods": (a, b),
        "rules": [(x.name, x.status) for x in r.rules],
        "why": lab_check.where_lines(r),
        "words": o.words if o else "",
        "terms": lab_check.fair_terms(r),
        "outcome": (o.median, o.interval, o.margin) if o else None,
        "strips": strips,
        "seal": c.seal,
        "date": f"{date.today().day} {date.today():%B %Y}",
    }


# ---------------------------------------------------------------- shared pieces


def _font_css(families: tuple[str, ...]) -> str:
    out = []
    for fam in families:
        for file, weight, style in FONTS[fam]:
            data = base64.b64encode(
                (HERE / "fonts" / f"{file}.ttf").read_bytes()
            ).decode()
            out.append(
                f"@font-face{{font-family:'{fam}';font-weight:{weight};font-style:{style};"
                f"font-display:block;src:url(data:font/ttf;base64,{data}) format('truetype')}}"
            )
    return "\n".join(out)


def _rules(d: dict, cls: str) -> str:
    items = "".join(
        f'<li class="{cls}-rule is-{status}" style="--i:{i}">'
        f'<span class="{cls}-mark" aria-hidden="true"></span>'
        f'<span class="{cls}-rule-name">{escape(name)}</span>'
        f'<span class="{cls}-rule-st">{escape(status)}</span></li>'
        for i, (name, status) in enumerate(d["rules"])
    )
    return (
        f'<ol class="{cls}-rules" aria-label="The rules the judge checks">{items}</ol>'
    )


def _strip_svg(d: dict, cls: str, width: int = 640, row: int = 84) -> str:
    """Error per case: one row of dots per method, median tick, caught dots marked."""
    a, b = d["methods"]
    vals = [e for m in (a, b) for e, _ in d["strips"][m]]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.06
    lo, hi = lo - pad, hi + pad
    left, right = 92, 16
    plot = width - left - right
    x = lambda v: left + (v - lo) / (hi - lo) * plot
    parts = []
    for k, m in enumerate((a, b)):
        y0 = 18 + k * row
        parts.append(
            f'<text class="{cls}-ax-m" x="0" y="{y0 + row / 2 - 6:.0f}">{escape(m)}</text>'
            f'<line class="{cls}-ax-base" x1="{left}" x2="{width - right}" '
            f'y1="{y0 + row - 12}" y2="{y0 + row - 12}"/>'
        )
        pts = d["strips"][m]
        for j, (e, bad) in enumerate(pts):
            jit = int(hashlib.md5(f"{m}{j}".encode()).hexdigest()[:4], 16) / 65535
            cy = y0 + 6 + jit * (row - 24)
            parts.append(
                f'<circle class="{cls}-dot{" is-caught" if bad else ""}" '
                f'cx="{x(e):.1f}" cy="{cy:.1f}" r="{3.2 if bad else 2.6}"/>'
            )
        med = statistics.median(e for e, _ in pts)
        parts.append(
            f'<line class="{cls}-med" x1="{x(med):.1f}" x2="{x(med):.1f}" y1="{y0}" y2="{y0 + row - 12}"/>'
        )
        n_bad = sum(1 for _, bad in pts if bad)
        if n_bad:
            parts.append(
                f'<text class="{cls}-ax-note" x="0" y="{y0 + row / 2 + 12:.0f}">'
                f"{n_bad} tuning cases</text>"
            )
        else:
            parts.append(
                f'<text class="{cls}-ax-n" x="0" y="{y0 + row / 2 + 12:.0f}">{len(pts)} cases</text>'
            )
    ybot = 18 + 2 * row
    for t in _ticks(lo, hi):
        parts.append(
            f'<text class="{cls}-ax-t" x="{x(t):.1f}" y="{ybot + 6}" text-anchor="middle">{t:g}</text>'
        )
    h = ybot + 14
    return (
        f'<svg class="{cls}-chart" viewBox="0 0 {width} {h}" role="img" '
        f'aria-label="Error per case for {escape(a)} and {escape(b)}">{"".join(parts)}</svg>'
    )


def _ticks(lo: float, hi: float) -> list[float]:
    step = 0.5 if hi - lo < 4 else 1.0
    t = round(lo / step + 0.5) * step
    out = []
    while t <= hi:
        out.append(round(t, 2))
        t += step
    return out


def _diff_svg(d: dict, cls: str, width: int = 640) -> str:
    """The answer of a fair file: the likely range of the difference against the margin."""
    if not d["outcome"]:
        return ""
    med, (low, high), margin = d["outcome"]
    span = margin * 1.6
    left, right = 92, 16
    plot = width - left - right
    x = lambda v: left + (v + span) / (2 * span) * plot
    return (
        f'<svg class="{cls}-diff" viewBox="0 0 {width} 44" role="img" aria-label="Difference '
        f'{med:+.3f}, likely between {low:+.3f} and {high:+.3f}; within {margin:g} counts as none">'
        f'<text class="{cls}-ax-m" x="0" y="20">A minus B</text>'
        f'<rect class="{cls}-band" x="{x(-margin):.1f}" y="6" width="{x(margin) - x(-margin):.1f}" height="20"/>'
        f'<line class="{cls}-zero" x1="{x(0):.1f}" x2="{x(0):.1f}" y1="2" y2="30"/>'
        f'<rect class="{cls}-ci" x="{x(low):.1f}" y="12" width="{max(x(high) - x(low), 2):.1f}" height="8"/>'
        f'<circle class="{cls}-ci-mid" cx="{x(med):.1f}" cy="16" r="4"/>'
        f'<text class="{cls}-ax-t" x="{x(-margin):.1f}" y="42" text-anchor="middle">{-margin:g}</text>'
        f'<text class="{cls}-ax-t" x="{x(0):.1f}" y="42" text-anchor="middle">0</text>'
        f'<text class="{cls}-ax-t" x="{x(margin):.1f}" y="42" text-anchor="middle">+{margin:g}</text>'
        "</svg>"
    )


def _print(seal: str, cls: str, n: int = 11) -> str:
    """A symmetric pattern drawn from the hash: the same file always gives the same print.

    Not a QR code; a real one needs a QR library (not in requirements-lock.txt).
    """
    bits = bin(int(seal, 16))[2:].zfill(256)
    half = (n + 1) // 2
    cells = []
    for r in range(n):
        for c in range(half):
            if bits[(r * half + c) % 256] == "1":
                for cc in {c, n - 1 - c}:
                    cells.append(f'<rect x="{cc}" y="{r}" width="1" height="1"/>')
    return (
        f'<svg class="{cls}-print" viewBox="-1 -1 {n + 2} {n + 2}" role="img" '
        f'aria-label="Print of the certificate hash">{"".join(cells)}</svg>'
    )


def _seal(d: dict, cls: str) -> str:
    ring = f"FUSIONMIND JUDGE • {d['seal'][:24].upper()} • "
    pid = f"{cls}-ring-{d['seal'][:6]}"
    word = "Fair" if d["fair"] else "Caught"
    return (
        f'<svg class="{cls}-seal" viewBox="0 0 160 160" role="img" aria-label="Seal: {word}">'
        f'<defs><path id="{pid}" d="M80,80 m-62,0 a62,62 0 1,1 124,0 a62,62 0 1,1 -124,0"/></defs>'
        f'<circle class="{cls}-seal-o" cx="80" cy="80" r="76"/>'
        f'<circle class="{cls}-seal-i" cx="80" cy="80" r="50"/>'
        f'<text class="{cls}-seal-ring"><textPath href="#{pid}" textLength="388">{escape(ring)}</textPath></text>'
        f'<text class="{cls}-seal-word" x="80" y="88" text-anchor="middle">{word}</text>'
        "</svg>"
    )


def _nav(v: str, state: str, theme: str, cls: str) -> str:
    def href(**kw):
        q = {"v": v, "state": state, "theme": theme} | kw
        return "?" + "&".join(f"{k}={val}" for k, val in q.items())

    steps = "".join(
        f'<li class="{cls}-step{" is-now" if i == 3 else " is-done"}">'
        f'<span class="{cls}-node" aria-hidden="true"></span><span>{escape(s)}</span></li>'
        for i, s in enumerate(STEPS)
    )
    other = "dark" if theme == "light" else "light"
    return (
        f'<header class="{cls}-top"><p class="{cls}-brand">FusionMind lab</p>'
        f'<ol class="{cls}-steps" aria-label="Steps">{steps}</ol>'
        f'<a class="{cls}-theme" target="_self" href="{href(theme=other)}">'
        f"{other.capitalize()} theme</a></header>"
    )


def _files(d: dict, state: str, cls: str) -> str:
    now = STATES[state]
    tabs = "".join(
        f'<li class="{cls}-file{" is-now" if key == now else ""}">{escape(title)}</li>'
        for key, title, _ in lab_check.EXAMPLES
    )
    return (
        f'<ul class="{cls}-files" aria-label="Example files">{tabs}'
        f'<li class="{cls}-file is-upload">Upload a CSV</li></ul>'
    )


def _why(d: dict) -> str:
    if d["fair"]:
        return escape(d["words"])
    return escape(" ".join(d["why"]))


# ---------------------------------------------------------------- the three looks


def look_1(d, v, state, theme) -> str:
    """Protocol: a journal figure. The plot leads; the verdict sits beside it like a result line."""
    k = "p"
    word = "Fair" if d["fair"] else "Caught"
    return f"""
<div class="p-page">{_nav(v, state, theme, k)}
<main class="p-main">
  <section class="p-lede">
    <h1 class="p-h1">Is your comparison fair?</h1>
    {_files(d, state, k)}
  </section>
  <section class="p-grid">
    <figure class="p-fig">
      <div class="p-fig-body">{_strip_svg(d, k)}{_diff_svg(d, k)}</div>
      <figcaption><b>Figure 1.</b> Error per case in <span class="p-file">{
        escape(d["name"])
    }</span>,
      lower is better. A vertical tick marks the middle case.{
        " Red dots are cases the method was tuned on."
        if not d["fair"]
        else " The bar shows where the difference likely lies; the shaded band counts as no difference."
    }</figcaption>
      <div class="p-cert">
        {_print(d["seal"], k)}
        <div class="p-cert-txt"><p class="p-cert-h">Certificate</p>
        <p class="p-cert-meta">{escape(d["date"])} <span class="p-hash">{
        d["seal"][:16]
    }</span></p></div>
        <a class="p-dl" href="#" onclick="return false">Download certificate</a>
      </div>
    </figure>
    <aside class="p-side">
      {_rules(d, k)}
      <p class="p-verdict is-{word.lower()}" role="status">{word}</p>
      <p class="p-why">{_why(d)}</p>
    </aside>
  </section>
  <p class="p-demo">{escape(d["label"])}</p>
</main></div>"""


def look_2(d, v, state, theme) -> str:
    """Console: an annunciator panel. Three lamps light in turn, then the verdict tile."""
    k = "c"
    word = "Fair" if d["fair"] else "Caught"
    lamps = "".join(
        f'<li class="c-lamp is-{status}" style="--i:{i}"><span class="c-lamp-name">{escape(name)}</span>'
        f'<span class="c-lamp-st">{escape(status)}</span></li>'
        for i, (name, status) in enumerate(d["rules"])
    )
    return f"""
<div class="c-page">{_nav(v, state, theme, k)}
<main class="c-main">
  <section class="c-lede">
    <h1 class="c-h1">Is your comparison fair?</h1>
    {_files(d, state, k)}
  </section>
  <section class="c-panel" aria-label="The judge">
    <ol class="c-lamps" aria-label="The rules the judge checks">{lamps}</ol>
    <div class="c-tile is-{word.lower()}" role="status">
      <p class="c-word">{word}</p><p class="c-why">{_why(d)}</p>
    </div>
  </section>
  <section class="c-lower">
    <div class="c-scope">
      <p class="c-cap">Error per case, lower is better <span class="c-file">{escape(d["name"])}</span></p>
      {_strip_svg(d, k)}{_diff_svg(d, k)}
    </div>
    <div class="c-cert">
      {_print(d["seal"], k)}
      <dl class="c-facts">
        <div><dt>Certificate</dt><dd>{escape(d["date"])}</dd></div>
        <div><dt>Hash</dt><dd class="c-hash">{d["seal"][:32]}</dd></div>
      </dl>
      <a class="c-dl" href="#" onclick="return false">Download certificate</a>
    </div>
  </section>
  <p class="c-demo">{escape(d["label"])}</p>
</main></div>"""


def look_3(d, v, state, theme) -> str:
    """Certificate: the result is a document on the desk; the stamp lands on it."""
    k = "s"
    word = "Fair" if d["fair"] else "Caught"
    return f"""
<div class="s-page">{_nav(v, state, theme, k)}
<main class="s-main">
  <aside class="s-rail">
    <h1 class="s-h1">Is your comparison fair?</h1>
    {_files(d, state, k)}
    <a class="s-dl" href="#" onclick="return false">Download certificate</a>
    <p class="s-demo">{escape(d["label"])}</p>
  </aside>
  <article class="s-sheet">
    <div class="s-guilloche" aria-hidden="true"></div>
    <header class="s-head">
      <p class="s-kicker">FusionMind judge</p>
      <h2 class="s-title">Certificate of comparison</h2>
      <p class="s-src">{escape(d["name"])} <span>{escape(d["methods"][0])} against {escape(d["methods"][1])}</span></p>
    </header>
    {_rules(d, k)}
    <p class="s-why">{_why(d)}</p>
    <div class="s-exhibit">{_strip_svg(d, k, width=600)}{_diff_svg(d, k, width=600)}</div>
    <div class="s-foot">
      {_print(d["seal"], k)}
      <dl class="s-facts"><div><dt>Issued</dt><dd>{escape(d["date"])}</dd></div>
      <div><dt>Hash</dt><dd class="s-hash">{d["seal"][:32]}<br>{d["seal"][32:64]}</dd></div></dl>
      {_seal(d, k)}
    </div>
    <p class="s-stamp is-{word.lower()}" role="status" aria-label="Verdict: {word}">{word}</p>
  </article>
</main></div>"""


LOOKS = {"1": look_1, "2": look_2, "3": look_3}


# ---------------------------------------------------------------- page


def _param(name: str, allowed, default: str) -> str:
    value = st.query_params.get(name, default)
    return value if value in allowed else default


v = _param("v", VARIANTS, "1")
state = _param("state", STATES, "fair")
theme = _param("theme", ("light", "dark"), "dark" if v == "2" else "light")
still = st.query_params.get("still") == "1"
st.set_page_config(
    page_title=f"Look {v}: {VARIANTS[v]}",
    layout="wide",
    initial_sidebar_state="collapsed",
)
d = _data(STATES[state])
css = (HERE / "base.css").read_text(encoding="utf-8") + (
    HERE / f"look-{v}.css"
).read_text(encoding="utf-8")
st.html(f"<style>{_font_css(USES[v])}\n{css}</style>")
body = LOOKS[v](d, v, state, theme)
body = " ".join(
    line.strip() for line in body.splitlines()
)  # Markdown must not see indented code
# st.markdown, not st.html: st.html strips inline SVG
st.markdown(
    f'<div class="look look-{v} theme-{theme}{" is-still" if still else ""}">{body}</div>',
    unsafe_allow_html=True,
)
