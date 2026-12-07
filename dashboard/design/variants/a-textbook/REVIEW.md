# Review: A. Figure 1 (`a-textbook`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

A calm textbook page you can play with. One text column carries numbered figures and tables, and the two controller pickers sit inside a sentence. The dark theme is a blackboard.

Files:
- [`index.html`](index.html) (open by double-click; `?theme=dark#simulation` opens the dark Simulation);
- [`MOODBOARD.md`](MOODBOARD.md) and [`moodboard.png`](moodboard.png);
- [`CRITIQUE.md`](CRITIQUE.md) (Impeccable critique, 46 findings, with the fix-round outcome of each);
- [`AUDIT.md`](AUDIT.md) (17/20);
- [`shots/`](shots/) (20 full-page screenshots);
- [`compare/`](compare/);
- [`checks.json`](checks.json).

## Self-score: 95/100 against the acceptance list

The score is measured against the brief's acceptance list only. The design critique (24/40 on Nielsen's heuristics before the fix round) and the audit (17/20 after it) are separate; their open items are in the discrepancy list below.

| Acceptance item | Weight | Score | Evidence |
|---|---|---|---|
| Thumbnails tell the directions apart in 2 s | 10 | 9 | `COMPARISON.png`: a white book page and a green blackboard. In light, it is the closest of the four to C at thumbnail size (both pale), but the silhouettes differ: one centred column versus an app shell. |
| Minimal copy; no paragraph over 2 lines; no idle button | 8 | 6 | Every paragraph is at most 2 lines at 1024 and wider (checked), and every button has a job. At 390, two paragraphs run 3 lines: the registered title (fixed wording) and the picker sentence (the longest controller name). |
| Light and dark both designed | 8 | 8 | Paper and blackboard: separate token sets, not an inversion. |
| Contrast ≥4.5 body, ≥3 large text and chart lines | 8 | 8 | All text pairs and all chart and diagram strokes pass in both themes at all five widths (checked). |
| Targets ≥44 px, visible focus, keyboard works | 8 | 8 | Checked in both themes: Tab to nav → Enter → arrow keys move a slider → Enter runs. |
| Reduced motion respected | 5 | 5 | Nothing animates; Run is a click. A has no hold, so the click is the only path. |
| Spacing 4–64 scale; font sizes from one scale | 6 | 6 | Every margin, padding and gap, and every font size, is on the scales (checked). |
| No raw hex outside the tokens block | 4 | 4 | Checked. |
| No horizontal scroll at 1920/1440/1366/1024/390; nothing clipped; charts readable at 390 | 8 | 7 | All pass (checked). −1: at 1366×768 the slider row starts about 70 px below the fold. |
| Zero network requests | 4 | 4 | Playwright blocks and counts every non-`file:` request: 0. |
| OFL/MIT fonts with licence files | 4 | 4 | Source Serif 4 and Source Sans 3 (OFL), with licences in `fonts/`. No icon font. |
| Wording R-07..R-14 | 10 | 10 | The banner is together in the colophon on every page (R-07). "AI" appears only in the registered title, only the four method names are used, no `pid_fixed`, no imagery, MOCK on every number (all checked). |
| No console errors; detector clean | 5 | 5 | 0 console errors. Detector: CLI `[]`; four rendered scans `[]`. |
| Content complete (both screens as specified) | 12 | 11 | Everything the brief lists is built. −1: "Your gains" is offered with no gains to set (shared by all four). |
| **Total** | **100** | **95** | |

## Side by side with two references

### A1 Distill, *Why Momentum Really Works*

[`compare/A1-distill-momentum.png`](compare/A1-distill-momentum.png), against Simulation, light, 1440.

**Taken:**
- the sliders sit directly under the figure they drive;
- figures are numbered and captioned;
- one text column and a serif display.

**Matches:**
- Figure 2's slider row sits under the chart with live values beside each label, as in Distill's figure.
- The caption label starts with the figure number.

**Differs:**
- Distill puts one large figure first and the prose after it. A opens with the sentence and Table 2, so the chart starts lower.
- Distill's figure is a picture of the idea (the descent path). A's is a time plot, which is what the brief asks for but is less striking.
- Distill uses colour inside the figure only. A also colours the words in the sentence: blue solid and ochre dashed.

### A7 Bret Victor, *Ladder of Abstraction*

[`compare/A7-bret-victor-ladder.png`](compare/A7-bret-victor-ladder.png), against Simulation, light, 1440.

**Taken:** controls inside the sentence ("Compare [Legacy FFP] with [Grid search (dev, in-sample)]").

**Matches:**
- The pickers are part of the prose, styled as underlined words in the line's colour and dash.
- Changing one redraws the figure at once, because A is live.

**Differs:**
- Victor's essay scrubs a parameter by dragging a number inside the text. A uses native selects, which are keyboard and screen-reader friendly but less direct.
- Victor shows many small multiples. A shows one figure with a ghost of the previous episode.

## Discrepancies

1. **Slider row below the fold at 1366×768** (about 70 px). Cause and effect are not on one laptop screen (CRITIQUE F2, partly fixed).
2. **R-16: the registered banner is not above the fold at 1366×768.** It sits in the colophon, which meets R-07. Open question for Elzhan.
3. **R-05: numbers are set in Source Sans with tabular figures, not JetBrains Mono.** Open question for Elzhan.
4. **"Your gains" has nothing to set.** Shared by all four; a decision for the main design.
5. **The colophon status line contradicts the pickers.** "optimization-based tuning: not yet implemented" sits next to Grid search and CEM: a D-017 constant (GAP-7), question for Elzhan and Sanzhar.
6. **IAE and saturated steps are not defined on the page** (F15). This needs a copy-deck line.
7. **Picker options are not explained** ("(dev, in-sample)", CEM, FFP; F13).
8. **The five sliders are not grouped by the loop block they act on** (F8, F24).
9. **At 390 the picker sentence runs 3 lines** and Table 2 sits far below the sliders (F42).
10. **Payload:** 491 KB, the heaviest of the four (two embedded variable font families; see AUDIT).
11. **An early exit triangle can sit on the "setpoint step" label** (AUDIT, P3).
12. **Against A1:** the chart is not the first thing on the Simulation, as Distill's figure is.

## How buildable it is in Streamlit

Mostly straightforward:
- The pages map to Streamlit multipage navigation.
- The live behaviour maps to Streamlit's rerun-on-change: every slider change reruns the script and redraws.
- The ghost of the previous episode needs only the last result in `st.session_state`.
- Figure 2 can be an Altair or Plotly line chart with direct end labels and event rules, styled from the same tokens.
- Table 2 and Table 1 can be small HTML tables through `st.markdown` (or a styled `st.dataframe`).
- The two fonts are bundled as static files.

The signature is the hard part. Inline pickers inside a sentence have no native widget. They can be approximated with `st.columns`, two `st.selectbox` widgets with collapsed labels, and markdown words between them. That holds at desktop widths but not at 390, where the columns stack.

Live recompute on every slider move is cheap for this mock plant. The real app must keep it cheap or debounce it.
