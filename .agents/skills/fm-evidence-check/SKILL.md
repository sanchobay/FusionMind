---
name: fm-evidence-check
description: Use before reporting work as done, before writing any scientific or result statement, and during any statistical analysis in FusionMind. A doubt-driven pass that links every claim to evidence, checks claims wording against ADR-003/004, and enforces the pre-registered statistics rules of ADR-008.
---

# fm-evidence-check: doubt pass and statistical discipline

Governing sources: ADR-003, ADR-004, TRD §9 (claims); ADR-008 §4–5 and TRD §7.4 (statistics); ADR-007 and TRD §7.6 (workflow); IMPLEMENTATION_PLAN §11 (never present dev, tune or unrun numbers as evidence).

## 1. Claim ledger (do this for every statement you are about to report)
For each claim, write one line:
`claim → evidence (command + actual output | file:line | test ID | run_id) → what would show it wrong → status`
- Status is **verified** only if you ran or read the evidence in this session.
- Otherwise write **not verified** or **assumed**, and say why.
- Never round "probably passes" up to "passes".

## 2. Report format (two separate parts, always)
- **Engineering verification:** each command and its actual result (e.g. "pytest: N passed, 0 failed").
- **Human decisions:** "unchanged — pending human sign-off", unless a human recorded otherwise. Passing tests are never a gate approval, a scientific approval or a sign-off.

## 3. Claims wording (ADR-003, ADR-004, TRD §9)
- Forbidden: "AI-powered", "AI controller", "machine learning", "neural network", "learns", "validated", "realistic", "flight-ready", "breakthrough", "first", any fusion-engine or propulsion performance number.
- Every "AI", "intelligent" or "optimization" word points to a module, a test ID and a `run_id`, or is marked "planned".
- The registered title always appears with the subtitle and the status line (TRD §9.1).

## 4. Statistics (ADR-008 §4–5; TRD §7.4)
- Use only the defined metrics, failure policy and paired comparison. Every metric is minimized; Δ = m(C) − m(B2).
- Do not add contrasts, metrics, subsets, thresholds, exclusions or re-runs beyond the pre-registration. New ideas are labelled exploratory and kept out of the primary result.
- Primary contrast (C − B2 on E-P) is reported separately from descriptive blocks (E-S, E-A, E-X, per-family values).
- A ±∞ interval endpoint is reported as "unbounded" (ADR-008 §5); never narrow, truncate or replace it by choice. What it means for the conclusion follows only from the human-approved, preregistered decision rule (ADR-007 Part B, fixed at G2; stated in terms of the all-keys statistic and the failure counts, ADR-008 §5), applied exactly as registered. This skill sets no decision rule. If no approved rule exists yet, report the interval and write "decision rule pending (G2)", with no outcome word.
- Before G2: synthetic signals and the dev split only. Before the step-5 results commit: no test numbers anywhere. Dev numbers are labelled "dev split · illustrative · not evidence".
- Sample sizes, resample counts, ε, thresholds and the decision rule are G2 values set by humans (U-08). Do not present them as decided.

## 5. Sources
- Cite only IDs in `docs/citations.toml`, with their recorded status. AI-proposed sources and locators stay "unverified" until a human checks them.

## 6. Final doubt questions
- What did I not run? What did I assume about the environment, the branch or the data?
- Could a reader mistake any sentence for an approval or a result?
- Did anything I touched fall into class S without the task covering it?
