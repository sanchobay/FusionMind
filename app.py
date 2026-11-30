"""FusionMind V0.1 — educational control prototype."""

import streamlit as st

from fusionmind.model import simulate

st.set_page_config(
    page_title="FusionMind · Research Control Lab", page_icon="🛰️", layout="wide"
)
st.title("FusionMind · Research Control Lab")
st.caption("V0.1 — Abstract feedback-control demonstration | WISPO research prototype")
st.warning(
    "ILLUSTRATIVE MODEL ONLY: normalized signals, not a fusion reactor or actual spacecraft thrust. AI has not been implemented; these are not experimental fusion-propulsion results."
)

with st.sidebar:
    st.header("Scenario controls")
    target = st.slider("Target signal (normalized %)", 0, 100, 70, 5)
    disturbance = st.toggle("Apply temporary disturbance", value=False)
    st.info(
        "A simple proportional feedback baseline drives a dimensionless toy system."
    )

data = simulate(target=target, disturbance=disturbance)
last = data.iloc[-1]
col1, col2, col3 = st.columns(3)
col1.metric("Final response (normalized)", f"{last['response']:.1f}")
col2.metric("Final target (normalized)", f"{last['target']:.1f}")
col3.metric("Absolute tracking error", f"{abs(last['target'] - last['response']):.2f}")

st.subheader("System response")
st.line_chart(
    data.set_index("step")[["response", "target"]],
    y_label="Normalized signal (0–100)",
    x_label="Simulation step",
)
st.subheader("Control signal and disturbance")
st.line_chart(
    data.set_index("step")[["command", "disturbance"]],
    x_label="Simulation step",
    y_label="Normalized signals",
)
st.download_button(
    "Download scenario data (CSV)",
    data.to_csv(index=False).encode("utf-8"),
    "fusionmind_toy_scenario.csv",
    "text/csv",
)

with st.expander("How it works & what we do not claim"):
    st.markdown(
        """This prototype uses a first-order, dimensionless response model and a proportional feedback rule. It does **not** model nuclear fusion, plasma dynamics, spacecraft forces, true thrust, power consumption, or physical energy efficiency. The future research program is to identify a defensible model, develop and test any proposed intelligent controller, and document uncertainty."""
    )
