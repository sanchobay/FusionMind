# Impeccable audit: C. Workbench (`c-product`)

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
- Scripted state shots: after a run, and broken.
- Source reading.

## Audit health score

| # | Dimension | Score | Key finding |
|---|---|---|---|
| 1 | Accessibility | 4 | All checks pass. ARIA tabs with a roving tabindex; live summary. The fixed phone nav now reserves scroll padding so it cannot cover a focused control (WCAG 2.4.11). |
| 2 | Performance | 4 | 135 KB single file. Live redraws of five short SVG paths per input. |
| 3 | Theming | 4 | Token blocks per theme. Teal is kept for series A and the primary button; selection and slider thumbs are ink. |
| 4 | Responsive design | 3 | No horizontal scroll. Below 900 px the settings sit under the chart; at 1366 the sidebar and inspector take about 42 % of the width. |
| 5 | Implementation integrity | 3 | Honest mock with MOCK in the strip caption, chart and settings. "Your gains" has nothing to set. |
| **Total** | | **18/20** | **Excellent** |

## Implementation integrity verdict

C shows exactly what its scores measure:
- **IAE** shades the area it sums.
- **Overshoot** marks the peak, and only when a line actually overshoots.
- **Saturated steps** ticks every saturated step. The dashed controller's ticks are hollow.

The curves come from the in-page plant, and every number region is MOCK-tagged.

Shared with all four:
- **"Your gains"** has no inputs.
- **The footer's D-017 status line** contradicts the pickers (GAP-7).

## Executive summary

Findings: 0 P0, 0 P1, 3 P2, 3 P3.

Top issues:
1. On phones and small tablets, cause (settings) and effect (chart) are never on one screen.
2. Saturation evidence is drawn under the output y, not the command u that saturates.
3. "Your gains" implies a feature the mock does not have.

## Detailed findings

**P2**
- **[P2] Settings under the chart below 900 px**
  - Location: Simulation.
  - Category: responsive.
  - Impact: every change needs a scroll to see its effect.
  - Recommendation: a compact sticky score strip, or settings in a bottom sheet.
  - Suggested command: /impeccable adapt
- **[P2] Saturation drawn under y**
  - Location: Saturated steps tab.
  - Category: integrity.
  - Impact: the ticks are correct in time but sit on the wrong signal.
  - Recommendation: a thin u(t) strip under the chart when this tab is selected.
  - Suggested command: /impeccable clarify
- **[P2] "Your gains" has nothing to set**
  - Shared.
  - Suggested command: /impeccable clarify

**P3**
- **[P3] Curve data has no text alternative beyond the summary.**
  - Suggested command: /impeccable harden
- **[P3] Forced-colours mode not tested.**
  - Suggested command: /impeccable harden
- **[P3] IAE areas of the two lines overlap.**
  - The fill and hatch stay readable, but overlap hides which area is larger.
  - Suggested command: /impeccable polish

## Patterns and systemic issues

- **Shared:** "Your gains", the D-017 status line, no tabular curve data.
- **Specific to C:** the app-shell chrome (sidebar plus inspector) is C's silhouette, and it is also its main cost on laptops.

## Positive findings

- **The score tabs teach the metrics on the chart.**
  - The strip caption invites a pick and carries MOCK.
  - The lower value is bold with a hidden "(lower)".
- **Ghost of the previous episode** after a run.
- **Recovery:** a named off-chart note and an exit marker, plus Reset in the Stress group.
- **Accessible controls throughout:**
  - labelled selects;
  - 44 px targets;
  - a two-option theme switch with `aria-pressed`;
  - a skip link.
- **Detector clean, zero requests, zero console errors.**

## Recommended actions

1. /impeccable adapt: keep effect and cause together below 900 px.
2. /impeccable clarify: a u(t) strip for Saturated steps; settle "Your gains" (shared).
3. /impeccable harden: data-table alternative and a forced-colours check.
4. /impeccable polish

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable audit-storage` was not run.
