---
name: fm-debug
description: Use when a FusionMind test, CI job, CLI command or app run fails or behaves unexpectedly. Reproduce, isolate, find the root cause, add a regression test, then fix. Dev split and fixture repositories only. Forbids fixes that weaken tests, tolerances, guards or the environment pin.
---

# fm-debug: systematic debugging and error recovery

Governing sources: AGENTS.md hard rules 1–5 and 12; TRD §7.3 and §7.6 (guards and environment pin); TEST_PLAN §1.

## Procedure
1. **Capture the failure exactly**: command, full error output, branch and commit (`git rev-parse HEAD`), platform. Do not paraphrase errors.
2. **Reproduce** with the smallest command, using only:
   - `.venv/bin/python -m pytest -q <test> -k <name>`,
   - the dev split (`evaluate --split dev` needs human approval because it writes `results/tier1-v1/dev/`),
   - the disposable fixture repositories used by the tests.
3. **Isolate**: bisect inputs, configs or commits until one cause remains. Read the relevant code; state the hypothesis before changing anything.
4. **Confirm the root cause** with evidence (a failing assertion, a printed value, a diff). If you cannot confirm it, report "root cause not confirmed" with what you tried.
5. **Write a regression test first** (`fm-tdd`), watch it fail, then fix.
6. **Re-run** the full suite and ruff; report the actual results.

## Forbidden "fixes"
- Loosening a tolerance, changing an expected value, skipping or `xfail`-ing a test.
- Adding `continue-on-error`, retries that hide failures, or removing a CI step.
- Weakening or bypassing a CLI guard: clean-tree check, branch check, prereg or gains lock checks, attempt journal, capability scoping, ancestry or replay checks.
- Editing the canonical environment pin or fingerprint policy to make a mismatch pass.
- Running a protected split to "see if it works".
Each of these needs an explicit human decision, and most are scientific (class S).

## CI-only failures
- Hosted CI (macOS and Windows) checks portability; the canonical scientific environment is the pinned local machine (TRD §7.3).
- If a failure appears only in CI and you cannot see the logs, report it as unverified. Do not guess a fix and present it as confirmed.

## Report
- Symptom, reproduction command, root cause (or "not confirmed"), fix, regression test ID, verification output.
- Human decisions: unchanged unless a human recorded otherwise.
