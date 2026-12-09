"""Break the controller: the bench (scope, output gauge, faders, run key).

The bench is one self-contained document in Streamlit's built-in ``st.iframe``.
It runs a browser port of the simulator and shows numbers only after the port
has repeated the Python backend's reference runs exactly (ui/assets/sim.js).

A visitor gets one controller at a time and one sentence about that run; the
bench compares nothing and shows no picture but the scope and the gauge
(backend/mode.py, backend/bench.py). The Mars example is in the developer view only.
"""

from __future__ import annotations

import streamlit as st

from dashboard.backend import bench
from dashboard.backend import results as R
from dashboard.ui import page, theme


def render(view: R.ResultsView) -> None:
    st.iframe(
        theme.bench_document(
            page.current_theme(), bench.payload(pending=not page.evaluated(view))
        ),
        height="stretch",
        alt="Break the controller: test bench",
    )
