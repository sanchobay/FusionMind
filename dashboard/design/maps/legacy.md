# Map: Legacy (`mockup/legacy.html`)
Page (A2): `dashboard/pages/11_legacy.py`. Source: `fusionmind.model.simulate(target, disturbance)` unchanged (T-MOD-01).

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Title + LEGACY badge, toy-demo callout | `page_title`, `callout(warn)` | — | native + CSS |
| Scenario controls: target slider, disturbance toggle | `card`, `slider`, `toggle` | same ranges as V0.1 (0–100, step 5, default 70) | native |
| System response chart | `card` + `line_xy_chart` | y "Normalized signal (0–100)", x "Simulation step" | native (Altair) |
| Control signal and disturbance chart | `card` + `line_xy_chart` | — | native (Altair) |
| Download CSV button | `button` | `st.download_button` same file name as V0.1 | native |
| (removed) final-step KPI tiles, 🛰️ icon | — | D-022, open C-10 | — |
