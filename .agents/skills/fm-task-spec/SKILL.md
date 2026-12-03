---
name: fm-task-spec
description: Use at the start of any FusionMind task, before writing code or docs. Classifies the change (scientific S, engineering E, visual V), checks gate status and protected or immutable paths, and turns a human-approved task into a short spec with acceptance criteria. Covers spec-driven development, planning and task breakdown, and constraint checks.
---

# fm-task-spec: classify, constrain and specify a task

Governing sources: AGENTS.md; TRD §7.5 (mutability) and §7.6 (workflow); IMPLEMENTATION_PLAN §1.1, §1.2, §8, §12; CONTRIBUTING.

## 1. Confirm the task is approved
- A human must have approved this specific task (issue or message with acceptance criteria).
- Confirm your role for this session (implementer or reviewer). If none was stated, stay read-only and ask.

## 2. Read the current state
- Latest RESEARCH_LOG entry: gate status (G2, G2b, G4), open decisions, protected period.
- `git branch --show-current`: you must be on a task branch, never on `main`.

## 3. Classify the change (one class; the strictest one wins)
| Class | Covers | Needs |
|---|---|---|
| **S scientific** | evaluated code listed in TRD §7.5 (plant, runner, actuator, controllers, tuners, metrics, stats, evaluator); G2-immutable configs (`configs/suites`, `parameters`, `controllers`, `experiments`); `protocol/`; `results/`; result or AI claims; citations and sources | Follow the governing ADR or TRD section. Stop and ask for every decision those documents leave to humans. After G2, immutable items need a new protocol version and a deviation entry (a human decision) |
| **E engineering** | CI, tooling, governance files, refactors of code that is not evaluated, new tests of non-evaluated code | Normal PR review and green CI |
| **V visual** | `app.py` layout and styling, figure styling, `configs/ui/*`, the dashboard, README and slide wording without result claims | Normal PR review only. **No scientific approval.** Keep ADR-009 layering (no model equations in `app.py`; display committed results only), check ADR-003/004 wording for any displayed claim, label dev runs "dev split · illustrative · not evidence". In the protected period, follow IMPLEMENTATION_PLAN §8: `app.py` changes are limited to crash-only fixes with green CI that change no displayed result; slide and script text, poster review, rehearsals and offline runs of the legacy demo and dev-split illustrative episodes stay allowed |

## 4. Constraint check (stop and ask if any answer is "yes" and the task does not explicitly cover it)
- Does it touch a G2-immutable item (TRD §7.5)?
- Does it need a protected operation (`evaluate --split tune|test`, `--rerun`, `verify --replay-tuning|--gains-lock|--ancestry`, TRD §7.6 steps 1–5)? Agents never run these.
- Does it read tune or test results before the step that produced them was committed?
- Does it modify an existing test, tolerance or `tests/data` fixture?
- Does it add a dependency, or change `requirements-lock.txt` or `pyproject.toml` (ADR-010)?
- Does it require a scientific choice (a metric, threshold, sample size, source or claim)?
- Is today inside the protected period? Take its dates and its Allowed and Not allowed lists from IMPLEMENTATION_PLAN §8 itself, and do only what the Allowed list names.

## 5. Write the spec (in the PR description or the chat, never as a repo file unless asked)
- Goal (1–2 sentences) and change class.
- Acceptance criteria, each one checkable.
- TEST_PLAN IDs affected or added.
- Files expected to change; files that must not change.
- Governing sections cited.
- Open questions for the human.

## 6. Break it down
- Tasks of half a day or less; one task = one branch = one PR (IMPLEMENTATION_PLAN §12).
- Order: tests first (`fm-tdd`), implementation, `fm-evidence-check`, then hand-off for review.

This skill adds no gate condition and grants no approval.
