# Map: Optimization (`mockup/optimization.html`)
Page (A3): `dashboard/pages/04_optimization.py`. Source: `backend/tuning_demo.py` (port of `stand/tuning_demo.py`): `GridSearch` vs `CEM` on dev, equal budget, cached, deterministic. Behind a flag until Sanzhar answers Q2 (GAP-2).

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Title + DEV + "What-if on dev data · not evidence" badges | `page_title` | — | native + CSS |
| In-sample warning | `callout(warn, "In-sample")` | — | native + CSS |
| "Tuning settings" card (kv list, [S] note, primary button) | `card`, `kv_list`, `button(primary)` | budget, grid shape, CEM P/E, seed | native + kit HTML |
| Leaderboard KPI row (you / grid / CEM, "lowest" flag) | `kpi_row` + `kpi(lowest=)` | lowest finite score flagged by text | native + CSS |
| Selected gains table | `card` + `data_table` | Kp, Ki, Kd, mean dev IAE, budget used | native + CSS |
| Convergence chart (best J so far) | `card` + `line_xy_chart` | x "Candidate evaluations", y "Best mean dev IAE (dimensionless)" | native (Altair) |
| Gains scatter (grid squares, CEM dots) | `card` + `scatter_gains` | Kp–Ki projection | native (Altair) |
