# TRD — Technical Requirements Document
**Version:** 0.1 | **Status:** Draft

## Architecture
Streamlit UI (`app.py`) → simulation API (`src/fusionmind/model.py`) → pandas DataFrame → charts / CSV.

## Stack
Python 3.10+, Streamlit, pandas; Python stdlib unittest for baseline tests. No remote services.

## Current model scope
First-order, dimensionless response model `x[t+1] = x[t] + alpha * (u[t] - x[t]) + d[t]`, bounded to [0, 100].  
Baseline control law `u[t] = clamp(target + Kp * (target - x[t]), 0, 100)`.

**Warning:** This is a pedagogical dynamic system, not physics equations of a fusion engine. `x`, `u`, and `target` are normalized signals, not physical thrust or energy units.

## Model interfaces
`simulate(target: float, disturbance: bool, steps: int = 80) -> pandas.DataFrame` returning columns `step, target, response, command, disturbance`.

## Quality and guardrails
- Deterministic runs; no hidden randomness.
- Numeric bounds and input validation.
- Keep modeling logic separate from presentation.
- Add regression tests for reproducibility and bounds.
- No performance claims until baseline and proposed method are independently evaluated.

## Future scientific expansion gates
1. Literature-backed concept selection and citation for each claim.
2. Explicit assumptions and physically interpretable variables with units.
3. Independent validation or sensitivity analysis.
4. Fair controller comparison using pre-registered metrics.
5. Uncertainty and limitations section.

## Folder ownership
`app.py`: interface; `src/fusionmind/`: model and algorithms; `tests/`: automated tests; `docs/`: decisions, methods, results.
