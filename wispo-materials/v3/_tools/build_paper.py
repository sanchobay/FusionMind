"""Build the paper: a Markdown template with result slots -> one self-contained HTML file.

Standard library only. The template language (result slots) is the kit's own: see kit.py.

Usage:
    python -B build_paper.py --template templates/Paper.md --state pending
        --out-dir <folder> --fonts <font folder> --figures <folder with the SVG figures>

--state is `pending`, `preview:<outcome>` (placeholders left in) or the path of a RESULT.toml.

It writes two files to the out folder:
    FusionMind-paper.md    the template rendered for the state (the readable source)
    FusionMind-paper.html  the same text as one HTML file for A4 print: fonts and figures
                           are inside the file, nothing is fetched

The Markdown that is understood (a small subset, enough for the paper):
    # title, ## section, ### subsection      paragraphs      - and 1. lists      > note
    | tables |                               ![caption](figures/name.svg)
    **bold**  *italic*  `code`               [3] or [3, 4]: reference numbers
    $x_k$ inline maths and  $$ ... $$ (1)    a numbered equation on its own line
    <!-- class: name -->   gives the next block a CSS class;  <!-- cols: 20 50 30 -->
    sets the column widths (percent) of the next table; other HTML comments are dropped.
Maths is a small LaTeX-like subset (Greek letters, sub- and superscripts, a few symbols).
"""

from __future__ import annotations

import argparse
import base64
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402

FONTS = (
    ("Barlow", 400, "Barlow-Regular.ttf"),
    ("Barlow", 500, "Barlow-Medium.ttf"),
    ("Barlow", 600, "Barlow-SemiBold.ttf"),
    ("Martian Mono SemiCond", 400, "MartianMonoSemiCond-Regular.ttf"),
    ("Martian Mono SemiCond", 500, "MartianMonoSemiCond-Medium.ttf"),
)
INK, INK2, EDGE, ACCENT = "#1C1D20", "#4A4C52", "#A3A4A0", "#F05A0A"
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")


# ---------------------------------------------------------------- maths
GREEK = {
    "alpha": "α", "beta": "β", "sigma": "σ", "mu": "μ", "tau": "τ", "theta": "θ",
    "epsilon": "ε", "varepsilon": "ε",
}
UPRIGHT = {"Delta": "Δ", "Sigma": "Σ", "infty": "∞", "ldots": "…"}
RELATION = {"le": "≤", "ge": "≥", "ne": "≠", "approx": "≈", "in": "∈", "to": "→", "leftarrow": "←"}
BINARY = {"cdot": "·", "times": "×", "pm": "±"}
BRACKET = {"lceil": ("open", "⌈"), "rceil": ("close", "⌉")}
SPACES = {",": "0.17em", ";": "0.28em", " ": "0.3em", "quad": "1em", "qquad": "2em"}
NAMES = ("min", "max")


class MathError(ValueError):
    pass


class _Math:
    """A very small LaTeX-like reader that writes HTML spans."""

    def __init__(self, source: str, display: bool):
        self.s, self.i, self.display = source, 0, display

    def run(self) -> str:
        return "".join(self.sequence(None))

    def sequence(self, closer: str | None) -> list[str]:
        out: list[str] = []
        prev = "start"
        while self.i < len(self.s):
            if closer and self.s[self.i] == closer:
                self.i += 1
                return out
            piece, kind = self.atom(prev)
            if kind == "skip":
                continue
            if kind == "space":
                out.append(piece)
                continue
            sub = sup = None
            while self.i < len(self.s) and self.s[self.i] in "_^":
                which = self.s[self.i]
                self.i += 1
                if which == "_":
                    sub = self.argument()
                else:
                    sup = self.argument()
            out.append(self.attach(piece, kind, sub, sup))
            prev = kind
        if closer:
            raise MathError(f"missing {closer!r} in: {self.s}")
        return out

    def argument(self) -> str:
        while self.i < len(self.s) and self.s[self.i] == " ":
            self.i += 1
        if self.i >= len(self.s):
            raise MathError(f"missing argument in: {self.s}")
        c = self.s[self.i]
        if c == "{":
            self.i += 1
            return "".join(self.sequence("}"))
        if c.isalpha():
            self.i += 1
            return f"<i>{c}</i>"
        if c.isdigit():
            self.i += 1
            return c
        piece, _ = self.atom("start")
        return piece

    def braces(self) -> str:
        """The raw text of a {group}."""
        if self.i >= len(self.s) or self.s[self.i] != "{":
            raise MathError(f"a {{group}} is expected in: {self.s}")
        end = self.s.find("}", self.i)
        if end < 0:
            raise MathError(f"missing '}}' in: {self.s}")
        text = self.s[self.i + 1 : end]
        self.i = end + 1
        return text

    def attach(self, piece: str, kind: str, sub: str | None, sup: str | None) -> str:
        if kind == "bigop":
            if self.display and (sub or sup):
                return (
                    '<span class="bigop"><span class="lim">' + (sup or "&nbsp;") + "</span>"
                    f'<span class="op">{piece}</span><span class="lim">' + (sub or "&nbsp;") + "</span></span>"
                )
            piece = f'<span class="op">{piece}</span>'
        if sub and sup:
            return f'{piece}<span class="ss"><sup>{sup}</sup><sub>{sub}</sub></span>'
        if sub:
            return f"{piece}<sub>{sub}</sub>"
        if sup:
            return f"{piece}<sup>{sup}</sup>"
        return piece

    def atom(self, prev: str) -> tuple[str, str]:
        s = self.s
        c = s[self.i]
        if c == " ":
            self.i += 1
            return "", "skip"
        if c == "\\":
            self.i += 1
            if self.i >= len(s):
                raise MathError(f"a lone backslash in: {s}")
            if s[self.i].isalpha():
                start = self.i
                while self.i < len(s) and s[self.i].isalpha():
                    self.i += 1
                name = s[start : self.i]
            else:
                name = s[self.i]
                self.i += 1
            if name in GREEK:
                return f"<i>{GREEK[name]}</i>", "ord"
            if name in UPRIGHT:
                return UPRIGHT[name], "ord"
            if name in RELATION:
                return f'<span class="rel">{RELATION[name]}</span>', "rel"
            if name in BINARY:
                return f'<span class="bin">{BINARY[name]}</span>', "bin"
            if name in BRACKET:
                kind, glyph = BRACKET[name]
                return glyph, kind
            if name in SPACES:
                return f'<span style="display:inline-block;width:{SPACES[name]}"></span>', "space"
            if name in NAMES:
                return f'<span class="rm">{name}</span>', "ord"
            if name == "sum":
                return "∑", "bigop"
            if name in ("mathrm", "text"):
                return f'<span class="rm">{html.escape(self.braces())}</span>', "ord"
            if name == "mathit":
                return f"<i>{html.escape(self.braces())}</i>", "ord"
            if name in ("left", "right"):
                return "", "skip"
            raise MathError(f"unknown command \\{name} in: {s}")
        if c == "{":
            self.i += 1
            return "".join(self.sequence("}")), "ord"
        if c.isalpha():
            start = self.i
            while self.i < len(s) and s[self.i].isalpha():
                self.i += 1
            return f"<i>{s[start:self.i]}</i>", "ord"
        if c.isdigit():
            start = self.i
            while self.i < len(s) and (s[self.i].isdigit() or (s[self.i] in ".," and s[self.i + 1 : self.i + 2].isdigit())):
                self.i += 1
            return s[start : self.i], "ord"
        self.i += 1
        if c in "+-":
            glyph = "−" if c == "-" else "+"
            if prev in ("start", "rel", "bin", "open", "punct"):
                return glyph, "unary"
            return f'<span class="bin">{glyph}</span>', "bin"
        if c in "=<>":
            return f'<span class="rel">{html.escape(c)}</span>', "rel"
        if c in "([":
            return c, "open"
        if c in ")]":
            return c, "close"
        if c == ",":
            return ',<span style="display:inline-block;width:0.22em"></span>', "punct"
        if c == "'":
            return "′", "ord"
        return html.escape(c), "ord"


def math_html(source: str, display: bool = False) -> str:
    return f'<span class="math">{_Math(source.strip(), display).run()}</span>'


# ---------------------------------------------------------------- inline text
_CODE = re.compile(r"`([^`]+)`")
_MATH = re.compile(r"\$([^$\n]+)\$")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<![*\w])\*([^*\n]+?)\*(?![*\w])")
_CITE = re.compile(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]")
_SLOT = re.compile(r"\[[^\[\]\n]{1,90}\]")
_NBSP = re.compile(r"\b(Figures?|Tables?|Sections?|step|steps) (\d)")
_HOLD = "\ue000{}\ue001"
_HELD = re.compile("\ue000(\\d+)\ue001")


def inline(text: str) -> str:
    """Inline Markdown to HTML. Code and maths are set aside first, then put back."""
    held: list[str] = []

    def hold(piece: str) -> str:
        held.append(piece)
        return _HOLD.format(len(held) - 1)

    text = _CODE.sub(lambda m: hold(f"<code>{html.escape(m.group(1))}</code>"), text)
    text = _MATH.sub(lambda m: hold(math_html(m.group(1))), text)
    text = html.escape(text, quote=False)
    text = _BOLD.sub(r"<strong>\1</strong>", text)
    text = _ITALIC.sub(r"<em>\1</em>", text)

    def cite(m: re.Match) -> str:
        parts = re.split(r"(\s*[,–-]\s*)", m.group(1))
        linked = "".join(
            f'<a href="#ref-{p}">{p}</a>' if p.isdigit() else p.replace("-", "–") for p in parts
        )
        return hold(f'<span class="cite">[{linked}]</span>')

    text = _CITE.sub(cite, text)
    text = _SLOT.sub(lambda m: hold(f'<span class="slot">{m.group(0)}</span>'), text)
    text = _NBSP.sub("\\1\u00a0\\2", text)
    while _HELD.search(text):
        text = _HELD.sub(lambda m: held[int(m.group(1))], text)
    return text


# ---------------------------------------------------------------- blocks
_CLASS = re.compile(r"^\s*<!--\s*class:\s*([a-z0-9\- ]+?)\s*-->\s*$")
_COLS = re.compile(r"^\s*<!--\s*cols:\s*([0-9. ]+?)\s*-->\s*$")
_COMMENT = re.compile(r"^\s*<!--.*-->\s*$")
_HEADING = re.compile(r"^(#{1,3})\s+(.*)$")
_IMAGE = re.compile(r"^!\[(.*)\]\(([^)\s]+)\)\s*$")
_EQUATION = re.compile(r"^\$\$(.+?)\$\$\s*(?:\((\d+)\))?\s*$")
_UL = re.compile(r"^[-*]\s+(.*)$")
_OL = re.compile(r"^(\d+)\.\s+(.*)$")
_TABLE_RULE = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
_NUMBERED = re.compile(r"^(\d+(?:\.\d+)*)\s+(.*)$")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"


def cells(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [c.strip() for c in row.split("|")]


class Converter:
    def __init__(self, figures: Path):
        self.figures = figures
        self.missing: list[str] = []
        self.used: list[str] = []

    def starts_block(self, line: str) -> bool:
        return bool(
            not line.strip()
            or _COMMENT.match(line)
            or _HEADING.match(line)
            or _IMAGE.match(line)
            or line.startswith(("$$", ">", "|"))
            or _UL.match(line)
            or _OL.match(line)
        )

    def figure(self, caption: str, target: str) -> str:
        name = Path(target).name
        path = self.figures / name
        if path.is_file():
            svg = path.read_text(encoding="utf-8")
            svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
            svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S).strip()
            self.used.append(name)
        else:
            self.missing.append(name)
            svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 628 90" width="166mm" height="23.8mm">'
                f'<rect x="1" y="1" width="626" height="88" fill="none" stroke="{INK}" stroke-dasharray="5 4"/>'
                f'<text x="314" y="50" text-anchor="middle" font-family="Barlow, sans-serif" font-size="13" fill="{INK}">'
                f"figure file not found: {html.escape(name)}</text></svg>"
            )
        return f'<figure class="fig">{svg}<figcaption>{inline(caption)}</figcaption></figure>'

    def table(self, rows: list[str], widths: list[str] | None) -> str:
        head = cells(rows[0])
        rule = cells(rows[1])
        align = []
        for cell in rule:
            if cell.startswith(":") and cell.endswith(":"):
                align.append("center")
            elif cell.endswith(":"):
                align.append("right")
            else:
                align.append("")
        out = ["<table>"]
        if widths:
            out.append("<colgroup>" + "".join(f'<col style="width:{w}%">' for w in widths) + "</colgroup>")

        def row(tag: str, values: list[str]) -> str:
            tds = []
            for n, value in enumerate(values):
                style = f' style="text-align:{align[n]}"' if n < len(align) and align[n] else ""
                tds.append(f"<{tag}{style}>{inline(value)}</{tag}>")
            return "<tr>" + "".join(tds) + "</tr>"

        out.append("<thead>" + row("th", head) + "</thead><tbody>")
        out.extend(row("td", cells(r)) for r in rows[2:])
        out.append("</tbody></table>")
        return "".join(out)

    def convert(self, text: str) -> str:
        lines = text.split("\n")
        out: list[str] = []
        css = ""
        widths: list[str] | None = None
        caption = ""  # a "**Table n.**" paragraph waiting for its table
        i = 0

        def take_class() -> str:
            nonlocal css
            value, css = css, ""
            return f' class="{value}"' if value else ""

        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            m = _CLASS.match(line)
            if m:
                css = m.group(1)
                i += 1
                continue
            m = _COLS.match(line)
            if m:
                widths = m.group(1).split()
                i += 1
                continue
            if _COMMENT.match(line):
                i += 1
                continue
            if caption and not line.startswith("|"):
                out.append(f'<p class="tablecaption">{inline(caption)}</p>')
                caption = ""
            m = _HEADING.match(line)
            if m:
                level, title = len(m.group(1)), m.group(2).strip()
                numbered = _NUMBERED.match(title) if level > 1 else None
                if numbered:
                    body = f'<span class="num">{numbered.group(1)}</span>{inline(numbered.group(2))}'
                else:
                    body = inline(title)
                out.append(f'<h{level} id="{slug(title)}"{take_class()}>{body}</h{level}>')
                i += 1
                continue
            m = _EQUATION.match(line)
            if m:
                rows = "<br>".join(math_html(part, display=True) for part in m.group(1).split("\\\\"))
                number = f"({m.group(2)})" if m.group(2) else ""
                out.append(f'<div class="eq"><div class="eqbody">{rows}</div><div class="eqno">{number}</div></div>')
                i += 1
                continue
            m = _IMAGE.match(line)
            if m:
                out.append(self.figure(m.group(1), m.group(2)))
                i += 1
                continue
            if line.startswith(">"):
                quote = []
                while i < len(lines) and lines[i].startswith(">"):
                    quote.append(lines[i][1:].strip())
                    i += 1
                out.append(f"<blockquote{take_class()}><p>{inline(' '.join(quote))}</p></blockquote>")
                continue
            if line.startswith("|") and i + 1 < len(lines) and _TABLE_RULE.match(lines[i + 1]):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append(lines[i])
                    i += 1
                table = self.table(rows, widths)
                widths = None
                head = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
                caption = ""
                out.append(f'<figure class="tbl{" " + css if css else ""}">{head}{table}</figure>')
                css = ""
                continue
            ordered = _OL.match(line)
            if ordered or _UL.match(line):
                pattern = _OL if ordered else _UL
                items: list[tuple[str, str]] = []
                while i < len(lines) and lines[i].strip():
                    m = pattern.match(lines[i])
                    if m:
                        number = m.group(1) if ordered else ""
                        items.append((number, m.group(2) if ordered else m.group(1)))
                    elif lines[i].startswith((" ", "\t")) and items:
                        items[-1] = (items[-1][0], items[-1][1] + " " + lines[i].strip())
                    else:
                        break
                    i += 1
                tag = "ol" if ordered else "ul"
                references = css == "refs"
                start = f' start="{items[0][0]}"' if ordered and items[0][0] != "1" else ""
                out.append(f"<{tag}{take_class()}{start}>")
                for number, item in items:
                    anchor = f' id="ref-{number}"' if references else ""
                    out.append(f"<li{anchor}>{inline(item)}</li>")
                out.append(f"</{tag}>")
                continue
            paragraph = [line]
            i += 1
            while i < len(lines) and not self.starts_block(lines[i]):
                paragraph.append(lines[i])
                i += 1
            if not css and paragraph[0].startswith("**Table "):
                caption = " ".join(paragraph)
                continue
            joiner = "<br>" if css in ("affiliation", "authors") else " "
            out.append(f"<p{take_class()}>{joiner.join(inline(p) for p in paragraph)}</p>")
        if caption:
            out.append(f'<p class="tablecaption">{inline(caption)}</p>')
        return "\n".join(out)


# ---------------------------------------------------------------- page
def font_faces(folder: Path) -> str:
    faces = []
    for family, weight, name in FONTS:
        data = base64.b64encode((folder / name).read_bytes()).decode("ascii")
        faces.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
            f"src:url(data:font/ttf;base64,{data}) format('truetype');}}"
        )
    return "\n".join(faces)


def css_string(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


CSS = """
@page {
  size: A4;
  margin: 13mm 16mm 15mm 16mm;
  @bottom-left { content: __FOOTER__; font: 400 6.4pt/1.2 'Martian Mono SemiCond', Consolas, monospace;
                 color: __INK2__; vertical-align: top; padding-top: 3.8mm; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 500 8pt/1.2 Barlow, 'Segoe UI', sans-serif;
                  color: __INK__; vertical-align: top; padding-top: 3.4mm; }
}
* { box-sizing: border-box; }
html { font-size: 10.5pt; }
body { margin: 0; font: 400 10.5pt/1.3 Barlow, 'Segoe UI', Arial, sans-serif; color: __INK__;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; font-kerning: normal; }
p { margin: 0 0 4pt 0; orphans: 2; widows: 2; text-align: justify; }
strong { font-weight: 600; }
a { color: inherit; text-decoration: none; }
code { font: 400 8pt/1 'Martian Mono SemiCond', Consolas, monospace; letter-spacing: -0.01em; }

h1 { font: 600 16.5pt/1.18 Barlow, sans-serif; margin: 0 0 3pt 0; letter-spacing: -0.005em; text-align: left; }
p.subtitle { font-size: 11pt; margin: 0 0 5pt 0; color: __INK2__; text-align: left; }
p.contribution { font: 500 11.8pt/1.28 Barlow, sans-serif; margin: 0 0 6pt 0; padding-left: 7pt;
                 border-left: 2.2pt solid __ACCENT__; text-align: left; }
p.status { font: 400 6.6pt/1.3 'Martian Mono SemiCond', Consolas, monospace; display: inline-block;
           border: 0.6pt solid __INK__; padding: 2.4pt 5pt 2pt 5pt; margin: 0 0 6pt 0; text-align: left; }
p.authors { font: 500 10.5pt/1.3 Barlow, sans-serif; margin: 0 0 1pt 0; text-align: left; }
p.affiliation { font-size: 9pt; line-height: 1.3; color: __INK2__; margin: 0 0 6pt 0; text-align: left; }

h2 { font: 600 12pt/1.2 Barlow, sans-serif; margin: 9pt 0 3pt 0; break-after: avoid; }
h3 { font: 600 10.5pt/1.25 Barlow, sans-serif; margin: 6pt 0 2pt 0; break-after: avoid; }
h2 .num, h3 .num { display: inline-block; min-width: 1.35em; margin-right: 0.35em; }
h3 .num { min-width: 1.9em; }
h2#abstract { font-size: 10.5pt; margin: 0 0 2pt 0; border-top: 0.6pt solid __INK__; padding-top: 4.5pt; }
p.abstract { font-size: 9.8pt; line-height: 1.36; margin-bottom: 0; padding-bottom: 5.5pt;
             border-bottom: 0.6pt solid __INK__; }

ul, ol { margin: 0 0 4pt 0; padding-left: 14pt; }
li { margin: 0 0 1.5pt 0; text-align: justify; }
ol.refs { font-size: 8pt; line-height: 1.28; padding-left: 0; columns: 2; column-gap: 6mm; }
ol.refs li { margin: 0 0 1.8pt 1.9em; text-align: left; break-inside: avoid; }
p.refnote { font-size: 8pt; color: __INK2__; margin-top: 3pt; text-align: left; }
.cite a { font-feature-settings: 'tnum'; }
.slot { border-bottom: 0.7pt dotted __INK2__; }

figure { margin: 5pt 0 6pt 0; break-inside: avoid; }
figure.fig svg { display: block; max-width: 100%; height: auto; margin: 0 auto; }
figcaption { font-size: 8.5pt; line-height: 1.3; color: __INK__; margin-top: 3pt; text-align: left; }
figure.tbl figcaption { margin: 0 0 2.5pt 0; }
p.tablecaption { font-size: 8.5pt; text-align: left; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; line-height: 1.28;
        border-top: 0.9pt solid __INK__; border-bottom: 0.9pt solid __INK__; }
th { font-weight: 600; text-align: left; vertical-align: bottom; border-bottom: 0.5pt solid __INK__;
     padding: 2.2pt 6pt 2pt 0; }
td { vertical-align: top; padding: 2pt 6pt 2pt 0; border-bottom: 0.3pt solid __EDGE__; }
tr:last-child td { border-bottom: 0; }
th:last-child, td:last-child { padding-right: 0; }
table code { font-size: 7pt; }

blockquote { margin: 2pt 0 5pt 0; border: 0.8pt solid __INK__; padding: 4pt 7pt 4pt 7pt; break-inside: avoid; }
blockquote p { margin: 0; font-size: 9.6pt; text-align: left; }

.math { font-family: 'Cambria Math', Cambria, 'Times New Roman', serif; font-size: 1.06em; white-space: nowrap;
        line-height: 1; }
.math i { font-family: Cambria, 'Times New Roman', serif; font-style: italic; }
.math .rm { font-family: Cambria, 'Times New Roman', serif; font-style: normal; }
.math .rel { margin: 0 0.27em; }
.math .bin { margin: 0 0.2em; }
.math sub, .math sup { font-size: 0.72em; line-height: 0; }
.math sub .rel, .math sup .rel, .math sub .bin, .math sup .bin, .math .lim .rel, .math .lim .bin { margin: 0 0.06em; }
.math .ss { display: inline-flex; flex-direction: column; vertical-align: -0.42em; font-size: 0.72em; line-height: 1.05; }
.math .ss sup, .math .ss sub { font-size: 1em; line-height: 1.05; vertical-align: baseline; position: static; }
.math .bigop { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle;
               margin: 0 0.18em; line-height: 1; }
.math .bigop .op { font-size: 1.55em; line-height: 1.05; }
.math .bigop .lim { font-size: 0.7em; line-height: 1.1; }
.eq { display: flex; align-items: center; margin: 3pt 0 4pt 0; break-inside: avoid; }
.eq::before { content: ""; width: 2.6em; }
.eqbody { flex: 1; text-align: center; line-height: 1.6; }
.eqbody .math { font-size: 1.1em; }
.eqno { width: 2.6em; text-align: right; }
@media screen { body { max-width: 178mm; margin: 14mm auto; } }
"""


def page(title: str, body: str, footer: str, fonts: Path) -> str:
    css = (
        CSS.replace("__FOOTER__", css_string(footer))
        .replace("__INK2__", INK2)
        .replace("__INK__", INK)
        .replace("__EDGE__", EDGE)
        .replace("__ACCENT__", ACCENT)
    )
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{html.escape(title)}</title>\n"
        f'<meta name="paper-status" content="{html.escape(footer)}">\n'
        f"<style>\n{font_faces(fonts)}\n{css}</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n"
    )


# ---------------------------------------------------------------- counts
def plain(markdown: str) -> str:
    """The words a reader sees: no comments, no equations, no table rules, no file names."""
    kept = []
    for line in markdown.split("\n"):
        if _COMMENT.match(line) or line.startswith("$$") or _TABLE_RULE.match(line):
            continue
        image = _IMAGE.match(line)
        kept.append(image.group(1) if image else line)
    text = "\n".join(kept)
    text = re.sub(r"\$[^$\n]+\$", " x ", text)
    return re.sub(r"[`*|>#]", " ", text)


def section(markdown: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", markdown, flags=re.M | re.S)
    return m.group(1) if m else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--state", required=True, help="pending | preview:<outcome> | path to RESULT.toml")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--fonts", required=True, type=Path)
    parser.add_argument("--figures", required=True, type=Path)
    parser.add_argument("--accept-stated-outcome", action="store_true")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    try:
        state = kit.state_from_arg(args.state, args.accept_stated_outcome)
        markdown = kit.render(args.template.read_text(encoding="utf-8"), state)
    except kit.ResultError as error:
        print(f"STOP: {error}")
        return 2
    if not state.has_result:
        left = [p for p in kit.PLACEHOLDERS if p in markdown]
        if left:
            print("STOP: the pending text contains result placeholders:", ", ".join(left))
            return 2

    converter = Converter(args.figures)
    try:
        body = converter.convert(markdown)
    except MathError as error:
        print(f"STOP: {error}")
        return 2
    title = "FusionMind paper"
    document = page(title, body, state.status_line, args.fonts)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    md_path = args.out_dir / "FusionMind-paper.md"
    html_path = args.out_dir / "FusionMind-paper.html"
    md_path.write_text(markdown, encoding="utf-8", newline="\n")
    html_path.write_text(document, encoding="utf-8", newline="\n")

    references = section(markdown, "References")
    words = len(WORD.findall(plain(markdown)))
    reference_words = len(WORD.findall(plain(references)))
    abstract = len(WORD.findall(plain(section(markdown, "Abstract"))))
    slots = sorted({p for p in kit.PLACEHOLDERS if p in markdown})
    print(f"state: {state.outcome}" + (f" ({state.note})" if state.note else ""))
    print(f"status line: {state.status_line}")
    print(f"words: {words} in all, {words - reference_words} without the reference list; abstract: {abstract}")
    print(f"figures placed: {len(converter.used)}" + (f"; NOT FOUND: {', '.join(converter.missing)}" if converter.missing else ""))
    if slots:
        print("placeholders shown as themselves:", " ".join(slots))
    print(f"wrote {md_path} ({md_path.stat().st_size} bytes)")
    print(f"wrote {html_path} ({html_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
