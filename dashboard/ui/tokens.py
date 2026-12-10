"""Design tokens of direction B "Bench instrument" (the only place with colours).

Values are B's tokens block (``design/variants/b-instrument/src/page.html``)
plus one new role, ``bad``, for a broken seal. Everything else in the app
refers to ``var(--name)``; a test fails if a colour value appears elsewhere.
"""

from __future__ import annotations

FONT_ROUTE = "/app/static/fonts/"  # dashboard/static/fonts, served by Streamlit

LIGHT = {
    "bench": "#ABABA5",
    "body": "#D9D9D5",
    "edge": "#A3A4A0",
    "key": "#E6E6E2",
    "key-down": "#C9C9C4",
    "bezel": "#55575C",
    "ink": "#1C1D20",
    "ink-2": "#4A4C52",
    "lcd": "#C3CAB5",
    "lcd-ink": "#15180F",
    "lcd-dim": "#4A5040",
    "lcd-grat": "#A3AC95",
    "ch-a": "#15180F",
    "ch-b": "#1E3F9A",
    "panel-a": "#1C1D20",
    "panel-b": "#1E3F9A",
    "run": "#F05A0A",
    "run-edge": "#B54000",
    "on-run": "#1C1D20",
    "focus": "#1E3F9A",
    "bad": "#9E1B1B",
    # the lab's "certificate" look (lab-sheet.css maps the roles above onto these)
    "desk": "#CDD5CF",
    "paper": "#FAFBF6",
    "paper-2": "#EDF0E8",
    "guilloche": "#D3DFD6",
    "paper-ink": "#1F2A52",
    "paper-ink-2": "#5C6683",
    "paper-rule": "#C5CCD6",
    "fair": "#1E7B4F",
    "caught": "#B42318",
    "shade": "#1F2A522E",
}

DARK = {
    "bench": "#1C1D20",
    "body": "#2B2C30",
    "edge": "#4A4C52",
    "key": "#36373C",
    "key-down": "#232428",
    "bezel": "#404247",
    "ink": "#E8E6E1",
    "ink-2": "#A7A9AE",
    "lcd": "#0F1110",
    "lcd-ink": "#E8E6E1",
    "lcd-dim": "#8E958F",
    "lcd-grat": "#2A302C",
    "ch-a": "#F2C744",
    "ch-b": "#56C2E6",
    "panel-a": "#F2C744",
    "panel-b": "#56C2E6",
    "run": "#FF6B1F",
    "run-edge": "#FF6B1F",
    "on-run": "#1C1D20",
    "focus": "#56C2E6",
    "bad": "#FF5C7A",
    "desk": "#121826",
    "paper": "#1B2335",
    "paper-2": "#252F47",
    "guilloche": "#243048",
    "paper-ink": "#ECE8DC",
    "paper-ink-2": "#A3A9BB",
    "paper-rule": "#34405A",
    "fair": "#5BD69B",
    "caught": "#FF7466",
    "shade": "#00000073",
}

THEMES = {"light": LIGHT, "dark": DARK}

# One spacing scale and one type scale (UI_RULES R-03, R-04).
SPACE = (4, 8, 12, 16, 24, 32, 48, 64)
TYPE = (12, 14, 16, 18, 20, 24, 28, 40, 56)

# family, file, weight, stretch. Files under lab/ are the lab's own (SIL OFL, licence beside them).
FONTS = (
    ("Barlow", "barlow-latin-400-normal.woff2", "400", None),
    ("Barlow", "barlow-latin-500-normal.woff2", "500", None),
    ("Barlow", "barlow-latin-600-normal.woff2", "600", None),
    (
        "Martian Mono",
        "martian-mono-latin-standard-normal.woff2",
        "100 800",
        "75% 112.5%",
    ),
    ("Gloock", "lab/Gloock-Regular.ttf", "400", None),
    ("Work Sans", "lab/WorkSans-Regular.ttf", "400", None),
    ("Work Sans", "lab/WorkSans-Bold.ttf", "700", None),
)
FORMATS = {"woff2": "woff2", "ttf": "truetype"}


def font_css() -> str:
    rules = []
    for family, file, weight, stretch in FONTS:
        parts = [
            f"font-family:'{family}'",
            "font-style:normal",
            f"font-weight:{weight}",
            "font-display:block",
            f"src:url({FONT_ROUTE}{file}) format('{FORMATS[file.rsplit('.', 1)[1]]}')",
        ]
        if stretch:
            parts.insert(3, f"font-stretch:{stretch}")
        rules.append("@font-face{" + ";".join(parts) + "}")
    return "\n".join(rules)


def root_css(theme: str) -> str:
    """``:root`` block with the colours of one theme and the two scales."""
    colours = THEMES[theme]
    lines = [f"--{name}:{value};" for name, value in colours.items()]
    lines += [f"--s{i}:{px}px;" for i, px in enumerate(SPACE, start=1)]
    lines += [f"--f{px}:{px}px;" for px in TYPE]
    lines += [
        '--sans:"Barlow","Segoe UI",system-ui,sans-serif;',
        '--mono:"Martian Mono",Consolas,monospace;',
        "--target:44px;",
        "--ctl:384px;",
        f"color-scheme:{theme};",
    ]
    return ":root{" + "".join(lines) + "}"


def favicon_svg() -> str:
    """The tab icon: a screen with one step response and the run key's dot.

    ``static/favicon.svg`` is this string; a test keeps the file in step.
    """
    c = LIGHT
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<rect width="32" height="32" rx="7" fill="{c["bezel"]}"/>'
        f'<rect x="3" y="3" width="26" height="26" rx="4" fill="{c["lcd"]}"/>'
        f'<polyline points="6,23 11,23 14,10 18,17 22,15 26,15" fill="none" stroke="{c["lcd-ink"]}" '
        'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="24" cy="8.5" r="2.75" fill="{c["run"]}"/></svg>'
    )
