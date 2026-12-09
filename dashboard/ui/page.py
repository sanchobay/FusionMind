"""Page frame of direction B: the top bar with its keys, and the nameplate.

Everything that calls Python is a native Streamlit widget (screen keys, theme
keys). The screen and the theme live in the session and in the address
(``?screen=tamper&theme=dark``), so a link opens the same view.

The result screen is in the developer view only (:func:`available`). A visitor
(the jury view) never gets it, with or without a verified final result: it has
no key in the top bar and its address opens the Overview.
"""

from __future__ import annotations

import streamlit as st

from dashboard.backend import mode
from dashboard.backend import results as R
from dashboard.ui import kit, theme

SCREENS = (
    ("overview", "Overview"),
    ("break", "Break the controller"),
    ("results", "Results"),
    ("tamper", "Try to cheat"),
)
SLUGS = tuple(slug for slug, _ in SCREENS)
LABELS = dict(SCREENS)
RESULT = "results"


def available() -> tuple[str, ...]:
    """The screens on offer, in the order of the top bar.

    The jury view (backend/mode.py) shows no result, so it has no result screen.
    The developer view always has it, to show the loader's checks.
    """
    if mode.jury():
        return tuple(slug for slug in SLUGS if slug != RESULT)
    return SLUGS


def evaluated(view: R.ResultsView) -> bool:
    """The status line may say "evaluated": developer view, one verified final result.

    A visitor always reads "experiments pending" (form 03 of the delivery review).
    """
    return view.state is R.ResultsState.EVIDENCE and not mode.jury()


def _param(name: str, allowed: tuple[str, ...], default: str) -> str:
    value = st.query_params.get(name, default)
    return value if value in allowed else default


def init_state(allowed: tuple[str, ...] = SLUGS) -> tuple[str, str]:
    """Return (screen, theme); on a fresh session they come from the address.

    A screen that is not on offer (``allowed``) opens the first one, the Overview.
    """
    ss = st.session_state
    if ss.get("fm_screen") not in allowed:
        ss["fm_screen"] = _param("screen", allowed, allowed[0])
    if ss.get("fm_theme") not in theme.THEMES:
        ss["fm_theme"] = _param("theme", theme.THEMES, theme.DEFAULT_THEME)
    return ss["fm_screen"], ss["fm_theme"]


def current_theme() -> str:
    return st.session_state.get("fm_theme", theme.DEFAULT_THEME)


def _sync_address() -> None:
    st.query_params["screen"] = st.session_state["fm_screen"]
    st.query_params["theme"] = st.session_state["fm_theme"]


def go(slug: str) -> None:
    """Callback of a screen key."""
    st.session_state["fm_screen"] = slug
    _sync_address()


def set_theme(name: str) -> None:
    """Callback of a theme key."""
    st.session_state["fm_theme"] = name
    _sync_address()


def html(fragment: str) -> None:
    """Kit HTML with inline SVG (st.html would strip the SVG)."""
    st.markdown(fragment, unsafe_allow_html=True, anchors=False)


def head(slug: str, looking: str) -> None:
    """The head row of a screen (the bench frame draws its own, with the same words)."""
    html(kit.head(LABELS[slug], looking))


def css(theme_name: str) -> None:
    st.html(theme.page_css(theme_name))


def top_bar(active: str, theme_name: str, allowed: tuple[str, ...] = SLUGS) -> None:
    with st.container(key="fm-topbar", horizontal=True, vertical_alignment="center"):
        st.markdown(
            '<p class="brand" translate="no">FusionMind</p>'
            f'<p class="sr-only" role="status">Screen: {LABELS[active]}. Theme: {theme_name}.</p>',
            unsafe_allow_html=True,
            width="content",
        )
        with st.container(key="fm-modes", horizontal=True, width="content"):
            for slug, label in SCREENS:
                if slug not in allowed:
                    continue
                st.button(
                    label,
                    key=f"nav-{slug}",
                    type="primary" if slug == active else "secondary",
                    on_click=go,
                    args=(slug,),
                )
        with st.container(key="fm-tools", horizontal=True, width="content"):
            for name in theme.THEMES:
                st.button(
                    name.capitalize(),
                    key=f"theme-{name}",
                    type="primary" if name == theme_name else "secondary",
                    on_click=set_theme,
                    args=(name,),
                )


def nameplate(evaluated: bool = False) -> None:
    html(kit.nameplate(evaluated))
