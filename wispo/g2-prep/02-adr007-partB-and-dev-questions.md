# Closing ADR-007 Part B and the open dev-analysis questions

Prepared 2026-12-10 by Claude Code as a draft. **Decisions P1–P9 recorded 2026-12-10** (each per its
recommendation) from the team consent in `01-decision-g4i-exit-and-run-consent.md`. Part B takes effect only
at formal G2 sign-off. Originally: Each item shows the options, a
recommendation with its reason, and an empty decision line for the teammates. Dev numbers below come from
`docs/dev-analysis/` and are "dev split · preliminary · not evidence" (ADR-007 Part A item 10). They are
used only as design rationale, as ADR-007 itself asks ("The team still needs a dev-based rationale…").

Starting point: the Part B table in `docs/ADR-007.md`, "Proposal recorded on December 7–8, 2026"
(Proposed; agreement on U-07, U-08, U-19 recorded 2026-12-07/08 in RESEARCH_LOG). Part B takes effect only
at formal G2 sign-off.

## P1. Freeze the Part B table as written?

The table fixes: primary metric (full-horizon IAE, E-P contrast C−B2, lower median of all paired
differences), data design (step primary, pulse supplementary, 400 test cases per family, suite seed 103,
test split ID 2), budgets (M = 1000; grid 10×10×10; CEM P = 50, E = 5, σ0 = 0.25, σmin = 0.02, seed
20261201), tuning batch (tune samples 0–31 of step), bounds, nominal plant, E-S variants, interval
(9,999 paired bootstrap replicates, seed 20261203, 95 % percentile), margin 0.5 IAE, 5 % failure cap, and
the 6-step outcome rule.

| Option | Effect |
|---|---|
| A. Freeze as written | The draft configs in `configs/` here carry exactly these values. |
| B. Freeze with listed changes | Any change has to be made before the G2 commit. The configs and this note are updated to match. |

**Recommendation: A.** Both teammates already agreed to this table on 7–8 December. Changing it now, after
the dev analysis, needs a fresh agreement and a reason that does not come from looking at results.
Decision: **A** (Part B table as recorded on 7–8 December, no changes) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P2 (dev-analysis Q1). Is the preview text the rule to implement?

The rule now sits in `docs/ADR-007.md` ("Exact outcome rule [S]", rules 1–6). `decide()` in
`src/fusionmind_devanalysis/decision.py` implements it, with 35 tests in `tests/test_dev_analysis.py`.

| Option | Effect |
|---|---|
| A. Yes: ADR-007 rules 1–6 as merged, applied by `decide()` | One text and one implementation. |
| B. Yes, but apply it by hand from `summary.json` | No code in the decision path. Risk of an arithmetic slip. |

**Recommendation: A, and pin `decide()` in the prereg lock.** `src/fusionmind_devanalysis/` is outside
`FROZEN_CODE` (`src/fusionmind/protocol.py:25`), so nothing stops it changing after G2. Adding
`src/fusionmind_devanalysis/decision.py` to the lock's `[files]` makes `verify --frozen` and every
protected run check its hash. This was checked in a disposable fixture repo: a one-line edit after the tag gives
"prereg hash mismatch". `tools/make_prereg_lock.py --also …` does this.
Decision: **A** (ADR-007 rules 1–6 applied by `decide()`; `decision.py` pinned in the prereg lock with `--also`) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P3 (Q2). Rule 5 (equivalence) ignores failure counts

Example: c = 20, b = 0, CI inside ±0.5 → "practical equivalence", although only C failed. Rule 1 still caps
each controller at 20 of 400.

| Option | Effect |
|---|---|
| A. Keep rule 5 as written; always report c, b, j beside the outcome | Matches the agreed text. The failure asymmetry is visible but does not change the verdict. |
| B. Add a safeguard to rule 5 (for example "and c = b", or "and \|c − b\| ≤ k") | Needs new text, a `decide()` change with tests, and a new agreement. k would be a new [S] choice. |
| C. Report equivalence "in tracking only" and state failure asymmetry as a separate finding | Wording change only. |

**Recommendation: A, with C's wording in the reporting template.** The cap already bounds the failures.
Rules 3–4 handle asymmetry for superiority claims. Changing the rule after the dev analysis invites the
question of why. ADR-007 already says "practical equivalence in tracking", so C costs nothing.
Decision: **A** (rule 5 as written; the report says "practical equivalence in tracking" and always gives c, b, j beside it) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P4 (Q3). Cap for n other than 400: floor(0.05·n)

Only the E-P contrast uses the rule, with n = 400 → cap 20 (ADR-007: "Exactly 20 passes").

| Option | Effect |
|---|---|
| A. State in the preregistration that the rule applies only to E-P with n = 400 (cap 20) | Removes the question. Other blocks stay descriptive (ADR-007 E-S/E-A/E-X row: "All descriptive"). |
| B. Also preregister floor(0.05·n) for other n | Only matters if the rule is used elsewhere, and it is not. |

**Recommendation: A.**
Decision: **A** (rule applies only to E-P with n = 400, cap 20) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P5 (Q4). The 5 % failure cap as a prior choice

Dev had 0 failures in 928,000 tuning and 11,600 evaluation episodes, so dev cannot calibrate the cap.

| Option | Effect |
|---|---|
| A. Record "5 % inclusive, 20 of 400" as an a priori project choice [S], set before any tune or test data | Honest about where it comes from. Consistent with RESEARCH_LOG 2026-12-07: "thresholds are project choices [S]". |
| B. Pick another cap | Needs a reason that does not come from data. Dev offers none. |

**Recommendation: A.**
Decision: **A** (5 % inclusive, 20 of 400, as an a priori project choice [S]) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P6 (Q5). One tuning batch is the main source of tuning variation

Dev: changing the 32 tuning cases moved the grid result by up to +0.58 IAE (batch 4 vs 0, `unclear`). The
CEM seed moved it by at most 0.012.

| Option | Effect |
|---|---|
| A. Keep one batch (tune samples 0–31) and preregister a limitation: "the result is conditional on one fixed tuning batch of 32 cases; dev showed batch-to-batch changes of about the size of the margin" | No code or design change. |
| B. Several tuning batches with aggregated gains | Design and code change in the frozen package and tuning workflow. Not feasible before G2 without a new task. |

**Recommendation: A.** The limitation sentence goes into the RESEARCH_LOG preregistration entry
(`04-research-log-prereg-entry.md`) and later onto the limitations slide.
Decision: **A** (one tuning batch, tune samples 0–31; limitation preregistered) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P7. Rationale still due (ADR-007 "Limits and rationale still due")

- **Margin 0.5 IAE.** Dev median IAE 5.021 (IQR 2.346), so 0.5 is about 10 % of a typical episode
  (`docs/dev-analysis/DEV-ANALYSIS.md` §5.1). Proposed rationale: "about one tenth of typical dev IAE; a
  practical, not statistical, threshold [S]".
- **Gain bounds** Kp [0.05, 2.5], Ki [0, 0.6], Kd [0, 2.0]. On dev, all 29 selected gain sets lie inside:
  Kp 1.411–1.683, Ki 0.200–0.267, Kd 0.889–1.179 (`docs/dev-analysis/runs.csv`). Proposed rationale: "dev
  optima are interior, so the bounds did not bind on dev [S]".
- **Nominal plant** α = 0.20, K = 1.0, d = 2. α and K are the midpoints of the sampled ranges
  ([0.15, 0.25], [0.8, 1.2], `configs/parameters/tier1.toml`). d ranges over the integers 0–3, which has no
  integer midpoint. 2 is one of the two central values. Proposed rationale: "centre of the sampled ranges; d = 2
  chosen of the two central integers [S]". Why 2 and not 1 is a team choice that is not recorded in the
  repository: ______.
- **Power and coverage** for one stratum remain undemonstrated (ADR-007). This stays a stated limitation.

Decision on the rationale text: **accept as drafted** — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`). The reason for d = 2 rather than 1 is still not recorded in the repository.

## P8. Repository adoption of the 7–8 December proposals

ADR-008 §5(d) (C-20 for C-09) and TRD §7.3 ("Proposed replacement for Runtime changes") both say that
adoption needs "a reviewed PR that explicitly adopts the change and cites the December 8 §1.2 record". In
`main` they are still marked proposed. `docs/citations.toml` already records C-20 as verified
(Sanzhar Kuralbay, 2026-12-07). Draft PR text: `03-adoption-pr-draft.md`.

| Option | Effect |
|---|---|
| A. One adoption PR before the G2 config commit | Clean order: adopted rules, then frozen configs, then lock. |
| B. Adopt inside the G2 PR | Fewer PRs, but the reviewer has to check rules and frozen values together. |

**Recommendation: A.**
Decision: **A** (separate adoption PR before the configs PR) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)

## P9. Final header text of the four frozen config files

The committed bytes of all four files are hashed at G2, comments included. Today's headers say
"illustrative", "draft", "pending G2" (`configs/parameters/tier1.toml:1-2`, `configs/controllers/tier1.toml:1`,
the suite and experiments headers). The drafts here mark every new value "draft".

**Recommendation:** in the G2 config commit, replace those comments with neutral final headers, for example
"# tier1-v1, frozen at G2 (see protocol/tier1-v1.prereg.toml)". Keep all values unchanged. Then run
`tools/check_drafts.py configs`.
Decision: **as recommended** (neutral final headers; values unchanged) — recorded 2026-12-10 from the team consent transmitted in Yelzhan's message of 2026-12-10 (see `01-…`)
