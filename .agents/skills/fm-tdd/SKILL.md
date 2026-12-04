---
name: fm-tdd
description: Use when adding or changing FusionMind behaviour in code. Write a failing pytest test first, named after its TEST_PLAN ID, then the minimal implementation. Deterministic tests with stated tolerances, using fixtures or the dev split only. Existing tests are never edited without explicit approval.
---

# fm-tdd: test-first development for FusionMind

Governing sources: TEST_PLAN §1 (principles) and its traceability tables; TRD §3 (conventions under test); AGENTS.md hard rules 1, 5 and 12.

## Cycle
1. **Pick the test ID.** Find the TEST_PLAN ID the behaviour belongs to (T-MOD, T-CTL, T-TUN, T-MET, T-STA, T-INT, T-PRV, T-REP, T-UI, ...). If none fits, say so and ask; do not invent a requirement.
2. **Write the test first**, in `tests/`, with the ID in the test name or docstring (e.g. `test_t_met_03_...`).
3. **Run it and watch it fail** for the expected reason:
   `.venv/bin/python -m pytest -q tests/<file>.py -k <id>`
4. **Implement the minimum** to make it pass.
5. **Run the full suite:** `.venv/bin/python -m pytest -q`, then
   `.venv/bin/python -m ruff check .` and `.venv/bin/python -m ruff format --check .`.
6. Report the exact commands and their actual output (pass and fail counts).

## Test rules (TEST_PLAN §1)
- Deterministic: fixed seeds; no wall-clock or network dependence.
- Closed-form expectations wherever possible.
- State tolerances explicitly; `rtol` means `|a − b| ≤ rtol·|b|`.
- Follow the TRD §3 conventions (t_k = k·dt; trace row k holds pre-update values; zero-order hold; update order per TRD §3.5).
- A test only uses controllers that exist at its milestone.

## Data rules
- Use synthetic signals, the dev split, or the disposable fixture repositories in `tests/` (as the existing T-INT and T-TUN tests do).
- Never run or sample the real tune or test split, and never derive held-out keys from seeds.
- Never write into the real `results/` or `protocol/` from a test.

## Never, without explicit human approval naming the test
- Edit, delete, skip or `xfail` an existing test.
- Loosen a tolerance or change an expected value.
- Change `tests/data` fixtures or golden files.
New tests are always allowed.

## Class notes
- Class S (evaluated code): the test documents the requirement; cite the ADR/TRD section in the docstring.
- Class V (UI): T-UI tests where they apply; no scientific approval needed.
