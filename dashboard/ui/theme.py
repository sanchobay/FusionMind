"""CSS and frame documents of the app: tokens + kit + one Streamlit layer.

All colours come from :mod:`dashboard.ui.tokens`. The Streamlit page takes the
theme as a ``:root`` block; the bench frame is a self-contained document built
from the same tokens, so both sides always agree.
"""

from __future__ import annotations

import json
from functools import cache, lru_cache
from pathlib import Path

from dashboard.ui import tokens

ASSETS = Path(__file__).with_name("assets")
THEMES = tuple(tokens.THEMES)
DEFAULT_THEME = "light"

# The kit is nested inside this selector on the Streamlit page (CSS nesting), so
# its short selectors outrank Streamlit's own text styles without !important.
SCOPE = ".stApp .stMainBlockContainer"
RESET = (
    ":is(p, ul, ol, li, dl, dt, dd, figure, figcaption, h1, h2, table, caption) "
    "{ margin: 0; padding: 0; font: inherit; color: inherit; letter-spacing: inherit; }"
)


@cache
def asset(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8")


@lru_cache(maxsize=4)
def page_css(theme: str) -> str:
    """One <style> element for the Streamlit page."""
    scoped = "\n".join((RESET, asset("kit.css"), asset("screens.css")))
    parts = (
        tokens.font_css(),
        tokens.root_css(theme),
        asset("motion.css"),
        f"{SCOPE} {{\n{scoped}\n}}",
        asset("streamlit.css"),
    )
    return "<style>\n" + "\n".join(parts) + "\n</style>"


def _json_script(data: object) -> str:
    """JSON for a <script> element ("</" cannot end the element early)."""
    return json.dumps(data, allow_nan=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )


def bench_document(theme: str, payload: dict) -> str:
    """The bench as one HTML document for ``st.iframe`` (no request but the fonts)."""
    css = "\n".join(
        (
            tokens.font_css(),
            tokens.root_css(theme),
            asset("motion.css"),
            asset("kit.css"),
            asset("bench.css"),
        )
    )
    return (
        f'<!doctype html><html lang="en" data-theme="{theme}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>FusionMind bench</title>"
        f"<style>{css}</style></head><body>"
        f"{asset('bench.html')}"
        f'<script type="application/json" id="fm-data">{_json_script(payload)}</script>'
        f"<script>{asset('sim.js')}</script><script>{asset('bench.js')}</script>"
        "</body></html>"
    )
