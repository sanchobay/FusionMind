# Impeccable audit: D. Ticket (`d-explainer`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

Audited build: after the fix round (2026-12-06, about 17:10).

**Evidence:**
- `_tools/check.py` (Playwright):
  - 5 widths × 2 themes × 2 screens;
  - a keyboard flow;
  - a reduced-motion run;
  - the two hold tests (a short press does nothing; a long press runs);
  - a network log.
- The detector:
  - CLI on `index.html`;
  - rendered scans of Simulation (1440 dark, 390 light) and Overview (1440 light, 390 dark).
- Scripted state shots: armed, and broken.
- Source reading.

## Audit health score

| # | Dimension | Score | Key finding |
|---|---|---|---|
| 1 | Accessibility | 3 | All checks pass. Hold-to-run fires on release (WCAG 2.5.2), and Enter or Space run at once. Pointer users still need a 600 ms press: a motor-access cost. |
| 2 | Performance | 4 | 181 KB single file. The print animation (300 ms) and rolling digits (420 ms) run only on a run, never on input. |
| 3 | Theming | 4 | Token blocks per theme; the ticket stays paper in both. Dark secondary ink retuned (#D0D5E6) so the detector's gray-on-colour warnings are gone. |
| 4 | Responsive design | 3 | No horizontal scroll. At 1366×768 the Overview loop starts below the fold and the fold cuts the Simulation slider row; below 600 px the chart drops its end labels. |
| 5 | Implementation integrity | 3 | A run is the only thing that redraws, rewrites the finding and prints a ticket. "Your gains" has nothing to set. |
| **Total** | | **17/20** | **Good** |

## Implementation integrity verdict

D states a finding, so the finding must be honest:
- It is built from all three scores.
- It says "the scores disagree" when they do.
- It says which controller lost control, and at which step, when a line leaves the chart.
- It always starts "In this mock episode".

The episode ticket is printed only by a run, so a ticket never changes under the visitor's hand. Every number on it is MOCK-stamped.

Shared with all four:
- **"Your gains"** has no inputs.
- **The colophon's D-017 status line** contradicts the pickers (GAP-7).

## Executive summary

Findings: 0 P0, 0 P1, 3 P2, 3 P3.

Top issues:
1. Hold-to-run is D's signature, and it needs a custom Streamlit component (D-027).
2. Each run overwrites the one episode ticket, so there is no history to compare.
3. "Your gains" implies a feature the mock does not have.

## Detailed findings

**P2**
- **[P2] Hold-to-run in Streamlit**
  - Location: run row.
  - Category: implementation.
  - Impact: a real hold gate needs JavaScript that sends the run back to Python, which D-027 forbids without approval.
  - Recommendation: ship the click version (the reduced-motion behaviour) unless Elzhan or Sanzhar approve a component.
  - Suggested command: /impeccable harden
- **[P2] Sustained press for pointer users**
  - Location: run row.
  - Category: accessibility (motor).
  - Impact: a 600 ms press is hard with tremor. The keyboard and reduced-motion paths avoid it, but a mouse user has no single-click path.
  - Recommendation: keep the click version as default in the real app.
  - Suggested command: /impeccable harden
- **[P2] "Your gains" has nothing to set**
  - Shared.
  - Suggested command: /impeccable clarify

**P3**
- **[P3] One ticket, overwritten each run.**
  - A short stub history would let visitors compare episodes.
  - Suggested command: /impeccable delight
- **[P3] Curve data has no text alternative beyond the finding.**
  - Suggested command: /impeccable harden
- **[P3] Forced-colours mode not tested.**
  - Suggested command: /impeccable harden

## Patterns and systemic issues

- **Shared:** "Your gains", the D-017 status line, no tabular curve data.
- **Specific to D:** its most memorable interaction (hold, roll, print, stamp) is also its most expensive one to port.

## Positive findings

- **The run row says what state the bench is in:**
  - "Settings changed. Run to see them.";
  - "Episode N printed.";
  - "Hold until the bar fills, then let go."
- **Hold progress** is a bar at least 3:1 against the pill in both themes. Sliding off aborts it, and the run fires on release.
- **The lower score on the ticket** gets a highlighter and a hidden "(lower)". The ticket key colour is paper-safe in dark.
- **Reduced motion:** a click runs and nothing animates (checked).
- **Detector clean, zero requests, zero console errors.**

## Recommended actions

1. /impeccable harden: decide the Streamlit run control (click version unless D-027 approval).
2. /impeccable clarify: settle "Your gains" (shared).
3. /impeccable delight: a ticket stub history.
4. /impeccable polish

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable audit-storage` was not run.
