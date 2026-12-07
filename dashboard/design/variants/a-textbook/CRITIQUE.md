Method: dual-agent (A: ac613a8524fce2b2f · B: a14968c312b0477f7)

# Impeccable critique: A. Figure 1 (`a-textbook`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

Reviewed state: the build before the fix round (2026-12-06, about 16:15). Assessment A read the source and 14 screenshots, with no browser and no detector. Assessment B ran the detector: the CLI on `index.html`, plus rendered scans at 1440 and 390. The **Fix round** column at the end says what the one fix round changed.

## Design health score

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | Visibility of system status | 2 | "Run new episode" changes almost nothing visible and shows no episode number. MOCK is the faintest text. Changes are silent to screen readers. |
| 2 | Match system / real world | 2 | Internal terms (merged, G2/G2b, IAE, FFP, CEM, in-sample) are not explained. "Your gains" promises an input that does not exist. |
| 3 | User control and freedom | 2 | No reset and no default marks. Browser Back leaves the page. |
| 4 | Consistency and standards | 3 | Coherent colour and dash, type roles and tables. But it breaks R-07 (title apart from subtitle and status), and the Run button is split from the sliders. |
| 5 | Error prevention | 3 | Actuator limit runs the opposite way to the other four sliders. |
| 6 | Recognition rather than recall | 3 | Sentence-as-legend is excellent. The sliders are below the fold at 1366×768, and the better values are not marked. |
| 7 | Flexibility and efficiency | 2 | Native keyboard only: no presets, no reset. |
| 8 | Aesthetic and minimalist design | 3 | Restrained. But the payoff numbers are caption-size, and in dark the theme toggle competes with the CTA. |
| 9 | Error recovery | 2 | The off-scale note does not say which line, why, or what to do. |
| 10 | Help and documentation | 2 | No definitions for IAE or saturation. Method is a stub. |
| **Total** | | **24/40** | **Acceptable** |

## Design specificity verdict

**LLM assessment.** The skeleton is borrowed and the details are authored.
- The skeleton is the Distill-style academic explainer: serif question, one dark button, a margin table, a numbered full-width figure, a colophon.
- The details are specific to this product:
  - the sentence is the legend, with each name in its line's colour and dash, carried to the line ends and to the Table 2 columns;
  - a correct block diagram that redraws vertically at 390;
  - booktabs tables that make the gate status read like a methods section;
  - a blackboard dark theme that is a second designed world.
- It avoids the AI-dashboard look entirely. Its risk is reading as a Distill clone.
- The weak points:
  - Figure 1 never says what is tuned;
  - breaking a controller has no designed form;
  - the signature (a select inside a wrapping sentence) is the part least certain to survive R-19 in Streamlit.

**Deterministic scan.**
- CLI on `index.html`: 0 findings.
- Rendered scans found stragglers only:
  - the margin note "…decides." (1440 light and dark);
  - the running head "…Exploration" (390, 3 lines);
  - the Overview note "…verification." (390);
  - the Figure 1 caption "…scale." (390).
- All are real and cosmetic, caught by the same rule. The LLM review listed two of them (F31, F32).
- No false positives. The fix round added `text-wrap: pretty` and `balance`. A rescan of the 390 Overview then returned `[]`.

**Visual overlays.** Not run: the brief forbids live servers and overlay injection. The detector's own headless scans of the `file://` page were used instead.

## Overall impression

A is the calmest and most credible of the four. Its best moment is dragging a slider and watching both coloured lines answer. Its biggest opportunity is the moment the visitor breaks the controller: the screen invites it and then acknowledges it with a 14 px note.

## What's working

1. **The sentence is the legend.** Solid blue and dashed ochre appear in the sentence the visitor reads, again at the line ends and again above the Table 2 columns, in both themes. Colour plus dash satisfies R-18.
2. **Honesty in the textbook grammar.** Table 1's gate rows, "(dev, in-sample)", "Identical inputs for both" and "One episode proves nothing" sit in captions and notes, where a scientist expects them. There is exactly one call to action.
3. **Craft across widths and themes.** The loop redraws vertically at 390, axes are thin, event marks are labelled, and units follow R-14. Contrast is at least 5.3:1 for every text pair, targets are 44 px, and there is a skip link.

## Priority issues

- **[F1 · P1] Run new episode looks broken.** The sliders apply live, so a run only redraws the noise seed. The lines move a few pixels and there is no episode number.
  - *Why it matters:* the one button on the screen appears to do nothing.
  - *Fix:* show the episode number in the captions, keep the previous episode as a faint ghost, and make each episode a visibly different draw.
  - *Suggested command:* /impeccable clarify
- **[F2 · P1] The sliders start below the fold at 1366×768.** The Overview CTA promises "break the controller", but the first screen shows no slider.
  - *Fix:* move Run into the slider row and cap the chart height on short viewports.
  - *Suggested command:* /impeccable layout
- **[F3 · P1] R-07 is broken.** The title sits at the top, while the subtitle and status sit at the foot.
  - *Fix:* keep the three together.
  - *Suggested command:* /impeccable layout
- **[F9 · P2] Breaking a controller has no designed form.** "A line left the plotted range." names no line, and the clipped line just vanishes.
  - *Fix:* name the line and the step, and mark the exit point.
  - *Suggested command:* /impeccable harden
- **[F7 · P2] Actuator limit gets milder to the right.** Pushing everything right relaxes it.
  - *Fix:* make right mean harsher on every slider.
  - *Suggested command:* /impeccable clarify

## Persona red flags

- **Jordan (first-time visitor):**
  - "Core: merged" and "G2b" mean nothing.
  - On a 1366×768 laptop, Jordan presses Run, sees nothing change, and never scrolls to the sliders.
  - Picks "Your gains" and looks for where to type gains.
  - Pushes Actuator limit right to make it harder and makes it easier.
- **Riley (stress tester):**
  - Maxes every slider and gets "A line left the plotted range." with no name.
  - Presses Run five times; only the hash changes.
  - Reads "optimization-based tuning: not yet implemented" in the colophon while Grid search and CEM are on screen.
  - Browser Back leaves the page, and nothing resets.
- **Sam (screen reader, keyboard):**
  - The keyboard path works.
  - Sliders announce "3", not "3 steps".
  - Scores and the off-scale note are never announced.
- **Science-olympiad judge, 90 s:**
  - At 1366×768 sees the chart but no sliders.
  - The status line is below the fold.
  - A photo shows "19.15 vs 10.28" much larger than the 12 px MOCK tag.
  - The answer to the headline ("not run") is the faintest table row.

## Minor observations

- Figure 1's "Schematic, not to scale." is filler.
- Five equal sliders sit in one ungrouped row.
- The setpoint is drawn as a ramp between steps 4 and 5.
- The running head and the text block have different left edges.
- The sentence ends with a caret followed by a full stop.

## Questions to consider

1. Live sliders or staged runs? Which one is "Break the controller"?
2. What does a broken controller look like in a textbook? An annotated second panel could be the peak this calm direction lacks.
3. If Streamlit cannot put a select inside a sentence, is a coloured sentence with ordinary pickers still "the sentence is the legend"?
4. Should the Overview headline answer its own question ("Not yet")?

## All findings (46: 0 P0, 3 P1, 19 P2, 24 P3)

Fix round: **fixed** = changed in this round and re-checked; **partly** = improved, not fully solved; **open** = not changed, with the reason.

| ID | P | H | Where | What | Fix round |
|---|---|---|---|---|---|
| F1 | P1 | 1 | Run new episode | Live sliders leave Run nothing visible to do; no episode number | fixed: each episode draws a new disturbance time and noise; episode number in Table 2; ghost of the previous episode; announced |
| F2 | P1 | 6 | Simulation 1366×768 | Sliders start below the fold | partly: Run moved into the slider row and Reset to the top of Figure 2; the chart height is capped on short viewports, but at 1366×768 the slider row still starts about 70 px below the fold |
| F3 | P1 | 4 | Running head vs colophon | R-07: title apart from subtitle and status | fixed: the colophon holds title, subtitle and status together; the running head is the short name. R-16 (banner above the fold) is an open question for Elzhan |
| F4 | P2 | 1 | MOCK tags | MOCK is the faintest text near result-looking numbers | fixed: "Figure 2 (MOCK data)." in the caption label; Table 2 keeps its MOCK tag, now beside the episode number |
| F5 | P2 | 4 | Run vs sliders | Run is split from the sliders by the chart | fixed (with F2) |
| F6 | P2 | 3 | No reset | Next visitor inherits a broken setup | fixed: Reset at the top of Figure 2 |
| F7 | P2 | 5 | Actuator limit | Gets milder to the right | fixed: inverted in the shared engine, so right is harsher; the value shown is still the limit |
| F8 | P2 | 6 | Sliders vs Figure 1 | What each slider acts on must be remembered | open: grouping the sliders by loop block changes the brief's slider row; listed in REVIEW |
| F9 | P2 | 9 | Off-scale note | Names no line, no step | fixed: names the controller and the step; a marker sits where the line leaves the plot |
| F10 | P2 | 1 | Live region | Changes are silent to screen readers | fixed: one polite summary after input settles |
| F11 | P2 | 6 | Table 2 | The lower value is not marked | fixed: lower value in its line's colour, weight 600, plus hidden "lower" |
| F12 | P2 | 8 | Table 2 values | Caption-size payoff numbers | fixed: 20 px |
| F13 | P2 | 2 | Picker options | "(dev, in-sample)", CEM, FFP not explained | open: needs copy-deck lines; listed in REVIEW |
| F14 | P2 | 2 | "Your gains" | Promises gains the visitor sets | open: shared to all four; question for the main design, listed in REVIEW |
| F15 | P2 | 10 | Table 2 | IAE and saturated steps not defined | open: copy-deck change; listed in REVIEW |
| F16 | P2 | 2 | Table 1 | "Core: merged", G2/G2b are internal words | open: the brief fixes this wording |
| F17 | P2 | 8 | Table 1 states | "not run" is the faintest row | fixed: states in full ink, "not run" at weight 600 |
| F18 | P2 | 2 | Figure 1 | Nothing marks the controller as the tuned part | fixed: note with a leader line on the controller |
| F19 | P2 | 8 | Dark theme toggle | Pressed fill competes with the CTA | fixed: pressed state is a 2 px ink outline, not a fill |
| F20 | P2 | 4 | Colophon status line | Says tuning is "not yet implemented" next to Grid search and CEM | open: D-017 constant (GAP-7), question for Elzhan and Sanzhar |
| F21 | P2 | 4 | Numbers in Source Sans | R-05 asks for JetBrains Mono | open: question for Elzhan (amend R-05 per direction or force the mono) |
| F22 | P2 | 9 | Tokens | No error colour for R-17 callouts | open: error states are outside the two built screens |
| F23 | P3 | 8 | Figure 1 caption | "Schematic, not to scale." is filler | fixed: "Only the controller's gains differ between the four methods." |
| F24 | P3 | 8 | Slider row | Five ungrouped sliders | open (see F8) |
| F25 | P3 | 6 | Slider tracks | No default marks | partly: Reset restores the defaults; no tick marks |
| F26 | P3 | 8 | Inputs row | The hash sits in the prime spot | partly: Run moved out; the hash stays with the identical-inputs line |
| F27 | P3 | 2 | Inputs hash | One hash does not show two runs share it | open |
| F28 | P3 | 4 | Header ≥900 | Running head and text block have different left edges | open |
| F29 | P3 | 4 | Colophon at 1024 | Three left edges | open |
| F30 | P3 | 4 | Table 2 header | First header cell is a `td`, so the rules stop short | fixed |
| F31 | P3 | 8 | Margin note | One-word last line | fixed: `text-wrap: pretty` |
| F32 | P3 | 8 | Overview lede at 1024 | One-word last line | fixed: `text-wrap: pretty` |
| F33 | P3 | 8 | Table 2 at 1024 | "Saturated steps" wraps | fixed: row heads do not wrap |
| F34 | P3 | 2 | Setpoint line | Drawn as a ramp | fixed: drawn as a step in the shared engine |
| F35 | P3 | 4 | Theme toggle label | Says "Dark theme" in both states | kept: with `aria-pressed` the label must stay the same in both states (toggle-button pattern); the pressed outline (F19) shows the state |
| F36 | P3 | 2 | "plant", "first-order lag" | Jargon | open |
| F37 | P3 | 2 | "Tier 1" in the colophon | Internal vocabulary | open: part of the D-017 constant |
| F38 | P3 | 3 | Navigation | Back leaves the page | fixed: navigation pushes history |
| F39 | P3 | 4 | Sliders | No `aria-valuetext` | fixed (shared engine) |
| F40 | P3 | 7 | Presenter | No shortcuts or prepared cases | open |
| F41 | P3 | 8 | 390 running head | Three italic lines | fixed: the running head is the short name |
| F42 | P3 | 6 | 390 | Table 2 sits far below the sliders | open |
| F43 | P3 | 8 | Sentence ending | Caret followed by a full stop | fixed |
| F44 | P3 | 6 | Pickers | The caret is small; the underline reads as a link | partly: larger caret; no hover tint |
| F45 | P3 | 1 | Streamlit build | No designed running state | open: app-build concern |
| F46 | P3 | 4 | R-10 in the app | A has no boxes for source badges | open: question for the build |

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable critique-storage` (which writes to the project's `.impeccable/` folder) was not run.

Questions skipped: headless run (the brief forbids stopping to ask; open questions go to Elzhan in the final report)
