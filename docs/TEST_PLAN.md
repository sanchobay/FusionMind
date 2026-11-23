# Test Plan
1. Unit test: repeat identical inputs and compare outputs.
2. Boundary test: all normalized response values remain in [0, 100].
3. Disturbance test: toggling disturbance produces a different response in the affected interval.
4. UI smoke test: app opens, sliders work, CSV downloads.
5. Research verification: all chart labels match actual modeled variables and units.
6. Scientific integrity: any empirical statement links to evidence and limitations.
7. Demo rehearsal: run offline with local dependencies installed.

## Proposed evaluation metrics for later comparative study
- Mean absolute tracking error over the full time horizon.
- Maximum overshoot and response stabilization time, where applicable.
- Input variation / control effort (normalized proxy; **not** real energy use).
- Repeatability, stress-case behavior and reported failure cases.
