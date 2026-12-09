# Map: Simulation (`mockup/simulation.html`)
Page (A3): `dashboard/pages/02_simulation.py`. Source: `backend/episodes.py` → `sample_episode(dev)` + `run_episode`, metrics via `metrics.measure` (step window recomputed, A0).

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Banner, sidebar | `page_header`, `sidebar_nav` | — | as Overview |
| Title + DEV badge | `page_title` | badges=[dev] | native + CSS |
| "Episode and controllers" card: 3 selects + toggle | `card`, `select`×3, `toggle` in `st.columns(4)` | controllers limited to D-016 names | native + CSS |
| Hash strip (A/B sha, "identical inputs") + caption about cross-platform | `kv_list` | live hashes only; never compared with committed (D-020) | kit HTML |
| KPI row "Scores on this episode" (IAE A, IAE B, overshoot, saturated steps) | `kpi_row` + `kpi`×4 | badges=[dev]; series swatches | native + CSS |
| Response chart (setpoint, true A/B, measured B) + legend | `card` + `legend` + `response_chart` | y "Normalized output (dimensionless)", x "Time (step)" | native (Altair) + kit HTML legend |
| Command chart (commanded, applied, saturated bands, limit) | `card` + `legend` + `command_chart` | u_max from plant params | native (Altair) |
| Loading state (not drawn here; see states.html) | `loading` | "Running the dev episode…" | native (`st.spinner`) |
