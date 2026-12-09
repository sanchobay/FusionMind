# Contradictions between the repo documents and the M6 spec

The numbering follows the A0 audit (`FusionMind-prompts/out/a0.md` §4). Each item has a status:
- **open — needs Sanzhar**: a science/core decision is required;
- **resolved in mockup by …**: the mockup takes the safe side, and the resolution can be revisited.

| # | Contradiction | Status |
|---|---|---|
| C-01 | The explainer pages (Mission to Mars, Engine control room) conflict with ADR-003 §3, TRD §9.2 (no propulsion performance numbers), BRD §8 (no mission-duration predictions) and PRD Tier 2 (default: not built). | **Open — needs Sanzhar** (ADR-014 draft, spec Appendix C). Mockup: disabled sidebar items "Pending ADR-014" and placeholders with no numbers or imagery; the Thrust/Isp calculator is not in the core build (D-010, D-021). |
| C-02 | Scope: PRD §9 lists 6 tabs and IMPLEMENTATION_PLAN §7 asks for a "minimal dashboard" (2–2.5 wd). The spec has 11 pages, a design system and Playwright QA, with freeze on 12-06. | **Open — needs Sanzhar** (scope sign-off). Mockup: 9 core pages; explainers are pending; the PRD tabs map to pages (Run → Simulation, Results, Sensitivity, Assumptions and Claims → Methodology, Legacy). |
| C-03 | NFR-06 and PRD §1 ("the dashboard does not create new evidence") vs the live Optimization page and "Break it" (modified inputs, not suite episodes). | **Open — needs Sanzhar** (GAP-2, Q2). Mockup labels both "What-if on dev data · not evidence" and "in-sample" (D-009). |
| C-04 | IMPLEMENTATION_PLAN §7 M6-I says "no Results tab", while the spec ships a Results page in the NO_RESULTS state. | **Open — needs Sanzhar.** Mockup offers both: the INFRA_ONLY state shows no comparisons and no numbers; the Results nav item can be hidden for M6-I. |
| C-05 | Spec §8.4 lets the agent set `status=verified` on sources, while `docs/citations.toml` is the authority (U-09, T-PRV-05) and TEST_PLAN §8 requires "every citation shown Verified" by a teammate. | **Resolved in mockup by** showing no citations. `sources.py` will mirror the register and never verify on its own (GAP-6). |
| C-06 | Spec §7 "evidence_status not the real one" vs the evaluator writing the bare string `"test"`. | **Open — needs Sanzhar** (GAP-8). Mockup shows `evidence_status: test` in EVIDENCE provenance. |
| C-07 | Spec §7 "verification pass" cannot include `verify --ancestry` inside the UI (tune replay plus the macOS environment pin). | **Open — needs Sanzhar** (GAP-4). The INVALID mock lists only the loader checks the UI can run (schema, split, code_dirty, locks, attempt, payload hashes, summary recompute). |
| C-08 | Spec "compare with pid_fixed" and pid_fixed start values vs FR-T1-02 / TRD §7.2 ("never shown as a baseline", "never reported"). | **Resolved in mockup by** never showing pid_fixed; comparisons use Legacy FFP and Grid search (dev) (D-016, D-023). Sanzhar to confirm (GAP-3). |
| C-09 | The spec status line "optimization-based tuning: implemented on dev split" vs TRD §9.1 (two options only) and ADR-004 ("planned" until evaluated). | **Open — needs Sanzhar** (GAP-7). Mockup uses the safest README wording "not yet implemented" (D-017). |
| C-10 | Legacy page: FR-T1-13 (keep V0.1 behaviour) vs FR-T1-12 / T-UI-03 (final-step headline at `app.py:29`), plus the 🛰️ icon and the "AI" sentence (`app.py:8,13`). | **Resolved in mockup by** keeping controls, charts and CSV, and removing the final-step tiles, the icon and the word (D-022). Sanzhar to confirm that this still counts as "V0.1 behaviour". |
| C-11 | Spec A3 "sliders with the repository bounds": no such bounds exist (`configs/controllers/tier1.toml` has no `[tuning]` table before G2). | **Open — needs Sanzhar** (GAP-2). Mockup labels the ranges "[S] demo settings, not pre-registered". |
| C-12 | Spec §9.1 "CI pytest on macOS + Windows" vs `testpaths = ["tests"]`, so `dashboard/tests` would not run in CI. `pyproject.toml` is frozen code. | **Open — needs Sanzhar** (GAP-1). |
| C-13 | TRD §1 is stale (Python 3.9.6, `src.fusionmind` import). | **Open — needs Sanzhar** (docs only; no dashboard impact). |

Added in A1:

| # | Contradiction | Status |
|---|---|---|
| C-14 | PRD §9 tab 5 "What we do / do not claim — mirrors TRD §9" vs T-UI-04, which scans all app text for the forbidden terms. Quoting the forbidden list on screen would fail the scan. | **Resolved in mockup by** paraphrasing without the banned words and pointing to TRD §9.2 (D-029). |
| C-15 | Spec §3.2 says "five badge kinds", while spec §3.1 also names "LEGACY toy demo" and "VERIFIER on copy". | **Resolved in mockup by** seven data kinds plus one status kind (D-006); Gate A to confirm. |
| C-16 | Spec §4.1 token text-3 must pass AA on bg-1 (it does, 5.70:1), but the spec's single `border` colour is used for input outlines too (1.34:1, below WCAG 1.4.11's 3:1). | **Resolved in mockup by** the new `border-strong` token (D-015a). |
