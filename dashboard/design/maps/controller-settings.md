# Map: Controller Settings (`mockup/controller-settings.html`)
Page (A3): `dashboard/pages/03_controller_settings.py`. Source: user gains → `PID(PIDConfig)` per run (never cached, A0), dev episodes, `metrics.measure`.

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Title + DEV + WHAT-IF badges | `page_title` | badges=[dev, whatif] | native + CSS |
| "Your gains" card: Kp/Ki/Kd sliders, [S] note, reset button, "Compare with" select | `card`, `slider`×3, `button`, `select` | bounds/start = [S] demo settings (GAP-2); compare options = Grid search (dev), Legacy FFP — never pid_fixed | native + CSS |
| Layout left 1/3, right 2/3 | `st.columns([1, 2])` | — | native |
| KPI row "Your gains on dev sample A" (IAE, overshoot, settling) with deltas | `kpi_row` + `kpi` | delta vs chosen comparator in foot | native + CSS (`st.metric` delta restyled) |
| Response chart (setpoint, you, grid, legacy) | `card` + `legend` + `response_chart` | — | native (Altair) |
| Metrics table on dev episodes | `card` + `data_table` | columns ADR-008 metrics; no final-step error (FR-T1-12) | native + CSS (`st.table`) |
| Error state (failed run counted) | `callout(bad)` | see states.html | native + CSS |
