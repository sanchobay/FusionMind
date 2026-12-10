"""FusionMind lab: rig a comparison, watch the judge catch it, check a certificate,
check your own comparison.

Run from the repository root (offline, telemetry off):
    python dashboard/run_lab.py
or, as Streamlit Cloud does, ``streamlit run dashboard/lab_app.py``.

The step, the look of the first step and the theme are in the address:
``?step=rig|judge|cert|check&look=1|2|3&theme=light|dark``. Look 2 is the default
(chosen by Yelzhan on 2026-12-10); looks 1 and 3 stay available through ``?look=``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if (
    str(ROOT) not in sys.path
):  # "streamlit run dashboard/lab_app.py" puts dashboard/ first
    sys.path.insert(0, str(ROOT))

import streamlit as st

from dashboard.backend import lab
from dashboard.ui import page, theme
from dashboard.views import lab as view

DEFAULT_LOOK = "2"  # the design chosen for the jury: claim and judge side by side


def _param(name: str, allowed: tuple[str, ...], default: str) -> str:
    value = st.query_params.get(name, default)
    return value if value in allowed else default


def _state() -> tuple[str, str, str]:
    ss = st.session_state
    if ss.get("lab_step") not in lab.STEP_SLUGS:
        ss["lab_step"] = _param("step", lab.STEP_SLUGS, lab.STEP_SLUGS[0])
    if ss.get("lab_look") not in view.LOOKS:
        ss["lab_look"] = _param("look", view.LOOKS, DEFAULT_LOOK)
    if ss.get("fm_theme") not in theme.THEMES:
        ss["fm_theme"] = _param("theme", theme.THEMES, theme.DEFAULT_THEME)
    return ss["lab_step"], ss["lab_look"], ss["fm_theme"]


def _sync() -> None:
    st.query_params["step"] = st.session_state["lab_step"]
    st.query_params["look"] = st.session_state["lab_look"]
    st.query_params["theme"] = st.session_state["fm_theme"]


def _go(step: str) -> None:
    st.session_state["lab_step"] = step
    _sync()


def _theme(name: str) -> None:
    st.session_state["fm_theme"] = name
    _sync()


step, look, theme_name = _state()
st.set_page_config(
    page_title=f"{lab.STEP_LABELS[step]} · FusionMind lab",
    page_icon=str(Path(__file__).with_name("static") / "favicon.svg"),
    layout="wide",
    initial_sidebar_state="collapsed",
)
page.css(theme_name)
st.html(
    "<style>\n"
    + theme.asset("lab.css")
    + "\n"
    + theme.asset("lab-check.css")
    + "\n"
    + theme.asset("lab-sheet.css")
    + "\n</style>"
)
with st.container(key="fm-topbar", horizontal=True, vertical_alignment="center"):
    st.markdown(
        '<p class="brand" translate="no">FusionMind lab</p>'
        f'<p class="sr-only" role="status">Step: {lab.STEP_LABELS[step]}. Theme: {theme_name}.</p>',
        unsafe_allow_html=True,
        width="content",
    )
    with st.container(key="fm-modes", horizontal=True, width="content"):
        for number, (slug, label) in enumerate(lab.STEPS, start=1):
            st.button(
                f"{number} · {label}",
                key=f"nav-{slug}",
                type="primary" if slug == step else "secondary",
                on_click=_go,
                args=(slug,),
            )
    with st.container(key="fm-tools", horizontal=True, width="content"):
        for name in theme.THEMES:
            st.button(
                name.capitalize(),
                key=f"theme-{name}",
                type="primary" if name == theme_name else "secondary",
                on_click=_theme,
                args=(name,),
            )
with (
    st.container(key="fm-main"),
    st.container(
        key=f"lab-theme-{theme_name}"
    ),  # lab-sheet.css re-inks Streamlit's slider per theme
    st.container(key=f"lab-scr-{step}-{look}"),
):
    view.render(step, look)
page.nameplate(False)
