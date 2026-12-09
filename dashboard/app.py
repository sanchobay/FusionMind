"""FusionMind M6 dashboard entry point (direction B, "Bench instrument").

Run from the repository root (offline, telemetry off):
    python dashboard/run.py            (or dashboard/run_dashboard.ps1 / .sh)

One script. The screen and the theme are in the address:
``?screen=overview|break|tamper&theme=light|dark``; ``results`` in the developer
view only (in the jury view that address, like any unknown one, opens the Overview).

The results loader runs once per page run, here. What it finds decides the last
row of "Where the study stands" and, in the developer view only, the wording of
the status line. The jury view shows no result and always says "experiments
pending".
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # "streamlit run dashboard/app.py" puts dashboard/ first
    sys.path.insert(0, str(ROOT))

import streamlit as st

from dashboard.backend import results
from dashboard.ui import page
from dashboard.views import registry

view = results.load_results()
allowed = page.available()
active, theme_name = page.init_state(allowed)
st.set_page_config(
    page_title=f"{page.LABELS[active]} · FusionMind",
    page_icon=str(Path(__file__).with_name("static") / "favicon.svg"),
    layout="wide",
    initial_sidebar_state="collapsed",
)
page.css(theme_name)
page.top_bar(active, theme_name, allowed)
with st.container(key="fm-main"), st.container(key=f"fm-scr-{active}"):
    registry.RENDER[active](view)
page.nameplate(page.evaluated(view))
