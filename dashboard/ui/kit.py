"""Kit HTML of direction B: lamps, screens, the seal stamp, the nameplate.

Pure functions that return HTML strings (no Streamlit here). Classes are in
``assets/kit.css``. Text passed in must already be safe: it comes from the
app's own constants and from the repository's files, never from a visitor.
"""

from __future__ import annotations

from html import escape

from dashboard.backend import claims

_LAMP = {
    "on": '<circle class="ring" cx="8" cy="8" r="6.5"/><circle class="fill" cx="8" cy="8" r="6.5"/>',
    "half": '<circle class="ring" cx="8" cy="8" r="6.5"/><path class="fill" d="M8 1.5a6.5 6.5 0 0 0 0 13z"/>',
    "off": '<circle class="ring" cx="8" cy="8" r="6.5"/>',
    "bad": '<circle class="ring" cx="8" cy="8" r="6.5"/><path class="cross" d="M5 5l6 6M11 5l-6 6"/>',
}
# What a lamp says to a screen reader (the words next to it say the rest).
LAMP_WORD = {"on": "", "half": "", "off": "", "bad": ""}


def head(title: str, looking: str) -> str:
    """The first row of a screen: its name, then one sentence on what it shows."""
    return (
        # a div, not <header>: the page hides every <header> to remove Streamlit's own
        f'<div class="head"><h1>{escape(title)}</h1>'
        f'<p class="looking"><b>{escape(claims.LOOKING)}</b> {escape(looking)}</p></div>'
    )


def lamp(kind: str) -> str:
    return (
        f'<svg class="lamp" viewBox="0 0 16 16" aria-hidden="true">{_LAMP[kind]}</svg>'
    )


def lamps(rows: list[tuple[str, str, str]], label: str) -> str:
    """Rows of (lamp kind, name, status words). Status words carry the meaning."""
    items = "".join(
        f'<li class="{"is-bad" if kind == "bad" else ""}">{lamp(kind)}'
        f'<span>{name}</span><span class="st">{status}</span></li>'
        for kind, name, status in rows
    )
    return f'<ul class="lamps" aria-label="{escape(label)}">{items}</ul>'


def tag(text: str) -> str:
    """The small framed label, e.g. ``claims.PRACTICE_TAG`` next to practice data."""
    return f'<span class="tag">{escape(text)}</span>'


def stamp(kind: str, top: str, line: str) -> str:
    """The seal. kind: "sealed", "open" (not sealed yet) or "bad" (broken)."""
    cls = {"sealed": "stamp", "open": "stamp is-open", "bad": "stamp is-bad"}[kind]
    return (
        f'<p class="{cls}"><span>{escape(top)}</span>'
        f'<span class="stamp-hash">{escape(line)}</span></p>'
    )


def short_hash(digest: str) -> str:
    return f"{digest[:4]}\u2026{digest[-4:]}"


def nameplate(evaluated: bool = False) -> str:
    """Registered title, subtitle and status line, together (UI_RULES R-07).

    ``evaluated``: a verified final result is loaded (the results loader decides).
    """
    items = claims.status(evaluated)
    # one line of text, word for word ``claims.status_line``; each item keeps its
    # dot, so a narrow window breaks the line between items and after a dot
    line = " ".join(
        f"<span>{escape(text)}{'' if text is items[-1] else ' ·'}</span>"
        for text in items
    )
    return (
        '<footer class="nameplate">'
        f'<p class="np-title">{escape(claims.TITLE)}</p>'
        f"<p>{escape(claims.SUBTITLE)}</p>"
        f'<p class="status">{line}</p>'
        "</footer>"
    )
