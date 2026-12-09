# Impeccable audit: A. Figure 1 (`a-textbook`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

Audited build: after the fix round (2026-12-06, about 17:10).

**Evidence:**
- `_tools/check.py` (Playwright):
  - 5 widths × 2 themes × 2 screens;
  - a keyboard flow;
  - a reduced-motion run;
  - a network log.
- The detector:
  - CLI on `index.html`;
  - rendered scans of Simulation (1440 dark, 390 light) and Overview (1440 light, 390 dark).
- Source reading of `src/page.html` and `_shared/engine.js`.

## Audit health score

| # | Dimension | Score | Key finding |
|---|---|---|---|
| 1 | Accessibility | 4 | All contrast, target, focus and keyboard checks pass. Live summary after input, `aria-valuetext` on sliders, labelled sentence pickers. |
| 2 | Performance | 3 | One 491 KB file: two variable font families embedded as base64. No requests, trivial SVG redraws. |
| 3 | Theming | 4 | One token block per theme; no raw colour elsewhere (checked). The blackboard dark theme is designed, not inverted. |
| 4 | Responsive design | 3 | No horizontal scroll at any width. At 1366×768 the slider row starts about 70 px below the fold. |
| 5 | Implementation integrity | 3 | Honest mock: MOCK on every number; curves from the in-page plant. "Your gains" is offered with no gains to set. |
| **Total** | | **17/20** | **Good** |

## Implementation integrity verdict

The page does what it shows:
- Every curve comes from the in-browser mock plant (`_shared/engine.js`), and nothing reads `results/`.
- Every number sits in a `data-mock` region with a visible MOCK tag (checked).
- The fingerprint no longer claims to be SHA-256. It is labelled "Inputs" and changes with the inputs.

Two things promise more than the mock does:
- **"Your gains"** is a picker option with no gain inputs behind it. This is shared by all four directions and listed in REVIEW.
- **The colophon's status line** says "optimization-based tuning: not yet implemented" while Grid search and CEM are offered. This is a D-017 constant (GAP-7), not ours to change; it is a question for Elzhan.

## Executive summary

Findings: 0 P0, 0 P1, 3 P2, 4 P3.

Top issues:
1. At 1366×768, cause (the sliders) and effect (Table 2) are not on one screen.
2. A 491 KB first load, from two embedded variable font families.
3. "Your gains" implies a feature the mock does not have.

## Detailed findings

**P2**
- **[P2] Slider row below the fold at 1366×768**
  - Location: Simulation.
  - Category: responsive.
  - Impact: a laptop visitor must scroll between moving a slider and reading Table 2.
  - Standard: none (layout).
  - Recommendation: on short viewports, shrink the gap under the heading block and drop the chart to 200 px. Or put Table 2 beside Figure 2.
  - Suggested command: /impeccable layout
- **[P2] Font payload**
  - Location: `index.html`.
  - Category: performance.
  - Impact: 491 KB to parse before the first paint, versus 134 to 202 KB for the other directions.
  - Standard: none.
  - Recommendation: subset Source Serif 4 and Source Sans 3 to the glyphs used, or serve the `.woff2` files as Streamlit static files in the real app.
  - Suggested command: /impeccable optimize
- **[P2] "Your gains" has nothing to set**
  - Location: both pickers.
  - Category: integrity.
  - Impact: a visitor expects to enter gains.
  - Standard: none.
  - Recommendation: a decision for the main design (shared by all four).
  - Suggested command: /impeccable clarify

**P3**
- **[P3] Curve data has no text alternative beyond the summary.**
  - The chart's `aria-label` names the lines and says MOCK, and the polite summary gives IAE, but the curve values are not tabulated.
  - Recommendation: an optional "data table" toggle in the real app.
  - Suggested command: /impeccable harden
- **[P3] Forced-colours mode not tested.**
  - The SVG strokes use tokens. Windows High Contrast was not checked.
  - Suggested command: /impeccable harden
- **[P3] Selects inside the sentence wrap to 3 lines at 390.**
  - This comes from the longest name, "Grid search (dev, in-sample)".
  - Suggested command: /impeccable adapt
- **[P3] Exit triangle can sit on the "setpoint step" label.**
  - This happens when a line leaves the plot before step 15.
  - Suggested command: /impeccable polish

## Patterns and systemic issues

- **Shared by all four directions:**
  - the "Your gains" option;
  - the D-017 status line;
  - no tabular alternative for the curves.
- **Specific to A:** the type is A's personality, and it costs the most bytes.

## Positive findings

- **Accessibility measured, not assumed:**
  - every text pair is at least 4.5:1;
  - chart lines and diagram strokes are at least 3:1;
  - every target is at least 44 px;
  - a visible 2 px focus ring;
  - the skip link and the keyboard flow work in both themes.
- **Reduced motion:** nothing animates and Run is a plain click (checked).
- **Spacing and type stay on one scale:**
  - spacing: 4 8 12 16 24 32 48 64;
  - type: 12 to 56.
- **Zero network requests, zero console errors.**
- **Detector clean:** CLI and four rendered scans return `[]`.

## Recommended actions

1. /impeccable layout: bring the slider row above the fold at 1366×768.
2. /impeccable optimize: subset the two font families.
3. /impeccable clarify: settle "Your gains" (shared decision).
4. /impeccable harden: data-table alternative and a forced-colours check.
5. /impeccable polish

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable audit-storage` was not run.
