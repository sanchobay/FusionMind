Method: dual-agent (A: a7882b01f2f23a6b8 · B: a14968c312b0477f7)

# Impeccable critique: C. Workbench (`c-product`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

Reviewed state: the build before the fix round (2026-12-06, about 16:15).
- **Assessment A** read the source and 10 screenshots, with no browser and no detector.
- **Assessment B** ran the detector: the CLI, plus rendered scans at 1440 and 390.

The **Fix round** column says what the one fix round changed.

## Design health score

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | Visibility of system status | 2 | "Run new episode" gives almost no visible result. The broken state is not designed. MOCK sits away from the scores. |
| 2 | Match system / real world | 3 | The footer status contradicts the Grid search/CEM picks. "Your gains" has nothing to set. |
| 3 | User control and freedom | 2 | No reset; the next visitor inherits the state. |
| 4 | Consistency and standards | 3 | Teal means series A and also selected, control and action. |
| 5 | Error prevention | 3 | Actuator limit is the only slider that gets easier to the right. |
| 6 | Recognition rather than recall | 2 | Tabs don't look clickable. The strip has no names. "Lower is better" sits in the panel foot. |
| 7 | Flexibility and efficiency | 2 | Arrow-key tabs exist; no presets, reset or run shortcut. |
| 8 | Aesthetic and minimalist design | 3 | Clean, but the honest answer is the quietest text, and chrome takes 42% of the width at 1366. |
| 9 | Error recovery | 2 | The off-scale notice names no controller, no step and no way back. |
| 10 | Help and documentation | 2 | Metric captions are excellent; the sliders and the hash have no help. |
| **Total** | | **24/40** | **Acceptable** |

## Design specificity verdict

**LLM assessment.** The content is written for FusionMind, but the frame is borrowed.
- The frame:
  - left nav;
  - a stats strip glued to a line chart;
  - a right inspector with a full-width teal button;
  - cool-grey canvas, 1 px borders, 12/8 radii.
- A web-analytics or CI product could use it unchanged, and at thumbnail size C reads as "a SaaS dashboard". It does avoid the AI-dashboard tells.
- The parts that belong to FusionMind sit inside the frame:
  - score tabs that draw their own evidence: the IAE area with a one-sentence definition, the overshoot peak guide, saturation ticks;
  - the gate pipeline;
  - the shared inputs fingerprint;
  - event marks on the chart.
- The signature is under-signalled: the tabs look like a static KPI row, so most visitors meet only the generic frame.

**Deterministic scan.**
- CLI: 0 findings.
- Rendered scans:
  - `unbalanced-heading` on the Overview h1 at 1440, where "trusted?" sits alone;
  - stragglers at 390 on "…verification." and on the footer title "…Exploration" (3 lines).
- All real and cosmetic. The LLM review also caught the heading (F26).
- The fix round added `text-wrap: balance` and `pretty`. Rescans of the 1440 and 390 Overview then returned `[]`.

**Visual overlays.** Not run: no live server or overlay injection is allowed in this run.

## Overall impression

Tidy, credible and accessible, but forgettable. Its one memorable idea, score tabs that explain themselves, is the least clickable-looking thing on the screen. Its biggest button changed nothing visible.

## What's working

1. **The signature works where you can see it.**
   - IAE shades exactly the area the metric adds up, and the caption defines it in one sentence.
   - The two areas differ by texture.
   - Overshoot draws a guide from the setpoint to the peak.
2. **Honesty is built into the structure.**
   - The gate pipeline reads by shape and word.
   - "Identical inputs for both" sits under the title.
   - MOCK appears on every surface with numbers.
   - The CTA is the only teal-filled element on the Overview.
3. **A disciplined, accessible system in both themes.**
   - One token block per theme.
   - Slate text is at least 5.5:1, targets are 44 px, and the ARIA tabs use a roving tabindex.
   - Focus moves to the h1 and there is a skip link.
   - The dark theme is designed, not inverted.

## Priority issues

- **[F1 · P1] "Run new episode" looks broken.**
  - It only re-seeds the noise. There is no episode number and no before/after.
  - *Fix:* show the episode, make each episode a visibly different draw, and keep a ghost of the previous run.
  - *Suggested command:* /impeccable clarify
- **[F2 · P1] The score tabs don't look clickable.**
  - Visitors read a static KPI row and never see the evidence.
  - *Fix:* add a strip caption inviting a pick, and stronger resting and selected states.
  - *Suggested command:* /impeccable clarify
- **[F3 · P1] The broken state is not designed.**
  - *Fix:* name the line that left and the step, and mark the exit.
  - *Suggested command:* /impeccable harden
- **[F4 · P1] MOCK is far from the most result-looking numbers.**
  - *Fix:* put MOCK in the strip.
  - *Suggested command:* /impeccable clarify
- **[F5 · P1] No way back to the defaults.**
  - *Fix:* a Reset button in the settings.
  - *Suggested command:* /impeccable harden

## Persona red flags

- **Jordan (first-time visitor):**
  - Reads the strip as static.
  - Has to trace glyphs to names.
  - Sees "Solid line" but never the word "controller".
  - Pushes Actuator limit right and makes it easier.
  - Presses Run and sees no change.
- **Riley (stress tester):**
  - Maxes the sliders: lines clip and one generic sentence appears.
  - The picker swaps silently.
  - No reset.
  - "Your gains" has nothing to set.
- **Sam (screen reader, keyboard, low vision):**
  - The tabs, skip link and labelled sliders work.
  - New scores are not announced.
  - The saturation rows rely on colour plus a 10 px offset.
- **Science-olympiad judge, 90 s:**
  - The question lands.
  - The "not yet" answer is the quietest line.
  - The footer contradicts the pickers.
  - Reads "IAE 19.15 vs 10.28" with no MOCK beside it.
  - Never discovers that the tabs redraw the chart.

## Minor observations

- The theme switch sits below the fold at the bottom of the sidebar.
- The Overview CTA floats far from its lede at 1920.
- Pipeline connectors are about 1.2:1.
- The footer status items run together.
- At 390, "Saturated steps" wraps and its values drop out of line.

## Questions to consider

1. Why is the one memorable element the least interactive-looking thing on the Simulation?
2. What should the screen do in the second a visitor breaks a controller?
3. With live sliders, what is "Run new episode" for?
4. Could the Overview's loop be the map of the five stress knobs?

## All findings (45: 0 P0, 5 P1, 17 P2, 23 P3)

| ID | P | H | Where | What | Fix round |
|---|---|---|---|---|---|
| F1 | P1 | 1 | Run button | No visible result; no episode number | fixed: episode number in the panel foot; each episode draws a new disturbance time; ghost of the previous run; announced |
| F2 | P1 | 6 | Metric strip | Tabs don't look clickable | fixed: strip caption "Pick a score to see it on the chart"; unselected tabs sit on the canvas tone; ink underline on the selected tab |
| F3 | P1 | 1 | Off-scale state | Broken state not designed | fixed: exit marker on the line, note names the controller and the step |
| F4 | P1 | 1 | Strip vs MOCK | No MOCK beside the scores | fixed: MOCK in the strip caption |
| F5 | P1 | 3 | Inspector | No reset | fixed: Reset in the Stress group |
| F6 | P2 | 1 | ≤899 px | Settings under the chart; cause and effect never together | open: listed in REVIEW |
| F7 | P2 | 6 | Strip | Values keyed only by a line glyph | open: the legend row names both lines directly under the strip |
| F8 | P2 | 6 | Panel foot | "Lower is better" far from the numbers | fixed: moved into the strip caption |
| F9 | P2 | 4 | Accent | Teal is series A and also control chrome | fixed: slider thumbs and the tab underline are ink; teal is kept for series A and the primary buttons |
| F10 | P2 | 5 | Actuator limit | Easier to the right | fixed: inverted in the shared engine |
| F11 | P2 | 6 | Slider stack | Five ungrouped sliders | partly: a visible "Stress" heading; no sub-groups |
| F12 | P2 | 2 | Inspector | Nothing links the sliders to "break" | fixed: visible "Stress" heading |
| F13 | P2 | 9 | Off-scale notice | Names nothing | fixed (with F3) |
| F14 | P2 | 8 | Overshoot tab | "no overshoot" label lands on the disturbance mark | fixed: no dot when there is no overshoot |
| F15 | P2 | 1 | Saturated tab | Evidence drawn under y, not the command u | open: a u(t) strip is a larger change |
| F16 | P2 | 4 | Saturation rows | Rows differ by colour and offset only | fixed: the dashed controller's ticks are hollow |
| F17 | P2 | 8 | Overview gate note | The honest answer is the quietest text | fixed: 16 px ink |
| F18 | P2 | 2 | Footer status | Contradicts Grid search/CEM | open: D-017 constant (GAP-7), question for Elzhan and Sanzhar |
| F19 | P2 | 8 | Shell at 1366 | Sidebar plus inspector take 42% | open: the sidebar is C's silhouette; listed in REVIEW |
| F20 | P2 | 6 | Legend | Setpoint missing | fixed: "Setpoint" entry |
| F21 | P2 | 2 | "Your gains" | Nothing to set | open: shared to all four, listed in REVIEW |
| F22 | P2 | 1 | Screen readers | Scores and notice not announced | fixed: polite summary in the panel |
| F23 | P3 | 4 | R-07 home | Footer at all widths, below the fold | partly: the footer still holds the full banner (R-07 met); the `min-height` that pushed it down is gone. R-16 is a question for Elzhan |
| F24 | P3 | 7 | Theme switch | Below the fold at the sidebar bottom | fixed: moved under the navigation |
| F25 | P3 | 4 | 390 strip | Values drop out of line | fixed: values align to the tab bottom |
| F26 | P3 | 8 | Overview h1 | "trusted?" alone | fixed: `text-wrap: balance` |
| F27 | P3 | 8 | Overview CTA ≥1440 | Button floats far from the lede | fixed: header width capped |
| F28 | P3 | 2 | Chart y axis | No label | fixed: "Output y, dimensionless" |
| F29 | P3 | 2 | Gain mismatch | No neutral mark at ×1.00 | open |
| F30 | P3 | 5 | Picker swap | Silent | partly: announced through the live region |
| F31 | P3 | 2 | Picker labels | "Solid line" names the encoding | fixed: a "Controllers" heading over the two pickers |
| F32 | P3 | 2 | Loop diagram | "u" alone | fixed: "command u" |
| F33 | P3 | 2 | Pipeline icons | Half glyph overstates "pending" | open |
| F34 | P3 | 8 | Pipeline connectors | About 1.2:1, no direction | open |
| F35 | P3 | 1 | Nav stubs | Look as live as the real screens | open: stubs are allowed by the brief |
| F36 | P3 | 10 | Hash | Doesn't say both runs share it | open |
| F37 | P3 | 8 | Caveat | Last and quietest line | fixed: moved into the panel foot |
| F38 | P3 | 8 | 390 values | 14 px | fixed: 16 px |
| F39 | P3 | 8 | Desktop values | 20 px, smaller than the title | fixed: 24 px |
| F40 | P3 | 4 | "of 80" | "of" set in mono | open |
| F41 | P3 | 6 | IAE legend | Line styles only, no fill vs hatch | open |
| F42 | P3 | 8 | IAE overlap | Areas overlap | open |
| F43 | P3 | 7 | Inspector | No preset scenarios | open |
| F44 | P3 | 10 | Sliders | No inline explanation | open |
| F45 | P3 | 8 | Footer status | Items run together | fixed: hairline separators |

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable critique-storage` was not run.

Questions skipped: headless run (the brief forbids stopping to ask; open questions go to Elzhan in the final report)
