"""Break the controller: the bench (scope, thrust gauge, Mars example, faders, run key).

The bench is one self-contained document in Streamlit's built-in ``st.iframe``.
It runs a browser port of the simulator and shows numbers only after the port
has repeated the Python backend's reference runs exactly (ui/assets/sim.js).
"""

from __future__ import annotations

import streamlit as st

from dashboard.backend import bench
from dashboard.ui import page, theme


def render() -> None:
    st.iframe(
        theme.bench_document(page.current_theme(), bench.payload()),
        height="stretch",
        alt="Break the controller: test bench",
    )
