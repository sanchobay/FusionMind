# Map: Sensitivity (`mockup/sensitivity.html`)
Page (A4): `dashboard/pages/06_sensitivity.py`. Source: committed E-S sweep (when it exists) else single dev runs with one parameter replaced (`dataclasses.replace` on `EpisodeInputs`, A0 Q1).

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Committed sweep card with empty state | `card` + `empty_state` | shows heatmap/lines only from verified run | kit HTML |
| "One dev episode, one parameter" card: 3 selects | `card`, `select`×3 | parameter, episode, controllers | native + CSS |
| IAE vs parameter chart with "episode value" rule | `line_xy_chart` + `legend` | badges=[dev, whatif] | native (Altair) |
