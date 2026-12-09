# Impeccable audit: B. Bench instrument (`b-instrument`)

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
- Scripted state shots: armed, and broken (gain mismatch ×1.90).
- Source reading.

## Audit health score

| # | Dimension | Score | Key finding |
|---|---|---|---|
| 1 | Accessibility | 4 | All contrast, target, focus and keyboard checks pass. Vertical faders are native range inputs with `aria-valuetext`; runs are announced. |
| 2 | Performance | 4 | 202 KB single file. The acquisition sweep animates one clip rectangle for 560 ms; ghost traces sit outside the swept clip. |
| 3 | Theming | 4 | Token blocks per theme. The dark bezel is now a visible grey; the light bench is darker than the body. |
| 4 | Responsive design | 3 | Fits 1366×768 without scrolling. At 390 the faders sit about 500 px below the screen. |
| 5 | Implementation integrity | 3 | Honest staged instrument: faders arm and only a run acquires. "Your gains" has nothing to set. |
| **Total** | | **18/20** | **Excellent** |

## Implementation integrity verdict

B behaves like the instrument it draws:
- The faders and pickers only arm the next run, and the run key says "armed".
- A run acquires over a dim ghost of the last traces, so the screen never shows a state the readouts do not describe.
- Every number is MOCK-tagged:
  - the screen;
  - the stress bank;
  - the readouts header.
- The curves come from the in-page plant.

Shared with all four:
- **"Your gains"** has no inputs.
- **The nameplate's D-017 status line** contradicts the Grid search and CEM picks (GAP-7, question for Elzhan and Sanzhar).

## Executive summary

Findings: 0 P0, 0 P1, 3 P2, 3 P3.

Top issues:
1. At 390, cause (the faders) and effect (the screen) are far apart.
2. IAE is never explained on screen.
3. "Your gains" implies a feature the mock does not have.

## Detailed findings

**P2**
- **[P2] Faders far below the screen at 390**
  - Location: Simulation, phone.
  - Category: responsive.
  - Impact: the visitor moves a fader and cannot see the trace.
  - Recommendation: a sticky mini-screen, or the bank in a bottom sheet.
  - Suggested command: /impeccable adapt
- **[P2] IAE not explained**
  - Location: readouts.
  - Category: integrity (help).
  - Impact: a first-time visitor reads three numbers without knowing what the first one measures.
  - Recommendation: a one-line legend from the copy deck (shared decision).
  - Suggested command: /impeccable clarify
- **[P2] "Your gains" has nothing to set**
  - Shared; see REVIEW.
  - Suggested command: /impeccable clarify

**P3**
- **[P3] Curve data has no text alternative beyond the announced summary.**
  - Suggested command: /impeccable harden
- **[P3] Forced-colours mode not tested.**
  - The LCD colours and channel colours are tokens; Windows High Contrast was not checked.
  - Suggested command: /impeccable harden
- **[P3] The episode tag wraps under the legend at 1366.**
  - The legend now carries setpoint and previous episode, so the screen loses about 24 px.
  - Suggested command: /impeccable polish

## Patterns and systemic issues

- **Shared:** "Your gains", the D-017 status line, no tabular curve data.
- **Specific to B:** the instrument metaphor makes phones the hardest width. A fader bank wants to sit beside the screen.

## Positive findings

- **Staged runs give the run key a real job.**
  - The armed state is visible on the key.
  - Reset sits in the bank header.
  - The off-screen state names the channel and step, with an exit triangle in the channel colour.
- **The lower readout is marked three ways:**
  - channel colour;
  - weight 600;
  - a hidden "(lower)".
- **Reduced motion:** no sweep, and Run is a plain click (checked).
- **Detector clean, zero requests, zero console errors**, in both themes.

## Recommended actions

1. /impeccable adapt: keep the screen in view while faders move on phones.
2. /impeccable clarify: one-line IAE legend; settle "Your gains" (shared).
3. /impeccable harden: data-table alternative and a forced-colours check.
4. /impeccable polish

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable audit-storage` was not run.
