Method: dual-agent (A: af89134c1cbe222c0 · B: a14968c312b0477f7)

# Impeccable critique: D. Ticket (`d-explainer`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

Reviewed state: the build before the fix round (2026-12-06, about 16:15).
- **Assessment A** read the source and 12 screenshots. It also checked numbers with a Python port of the mock plant, which reproduces the screenshots exactly.
- **Assessment B** ran the detector: the CLI, plus rendered scans at 1440 and 390.

The **Fix round** column says what the one fix round changed.

## Design health score

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | Visibility of system status | 2 | At 1366×768 the run pill is below the fold. Live sliders leave a run little to show, and digits scramble during drags. The dark hold fill is about 1.3:1. |
| 2 | Match system / real world | 2 | The headline reports IAE only. IAE, "plant" and G2/G2b are never explained. Actuator limit gets harder to the left. |
| 3 | User control and freedom | 2 | No reset. Each run overwrites the last ticket. Sliding off the pill does not cancel a hold. |
| 4 | Consistency and standards | 3 | The same pill is a click on the Overview and a hold on the Simulation. The printed ticket changes without a reprint. |
| 5 | Error prevention | 2 | The hold turns a normal click into a failure, and holding Enter fires a burst of runs. |
| 6 | Recognition rather than recall | 3 | Slider values have no scale, and the previous episode vanishes. |
| 7 | Flexibility and efficiency | 2 | No reset or presets, and every pointer run costs a 600 ms hold. |
| 8 | Aesthetic and minimalist design | 3 | Strong poster hierarchy. Noise: the title twice per screen, a leader through "being", a run-on colophon. |
| 9 | Error recovery | 2 | The off-scale note names nothing, and extreme settings still produce a confident winner. |
| 10 | Help and documentation | 2 | Plain notes on the loop help. Nothing explains IAE or the slider scales. |
| **Total** | | **23/40** | **Acceptable** |

## Design specificity verdict

**LLM assessment.** Half of D is authored for FusionMind, and its identity sits in the other half.
- **Specific to this product:**
  - the status ticket's stub isolating "Held-out evaluation: not run";
  - the episode ticket's stub, which carries the inputs fingerprint;
  - a motion sequence that ends on a red MOCK stamp;
  - the loop with four-word plain notes;
  - a chart with direct labels and annotations.
- **Generic:** the frame. A signal-yellow field, a heavy grotesque, a black pill CTA and a soft-shadow white card could front a fintech app.
- **The borrowed signature:** hold-to-run comes from a kitchen-ordering app. It signals an irreversible act, and the live sliders left it nothing to reveal.
- D leads with its least specific parts and under-uses its most specific idea: receipts that cannot change and carry a fingerprint.

**Deterministic scan.**
- CLI: 0 findings.
- Rendered scans:
  - 1440 light: one straggler on the finding sentence ("smaller.").
  - 1440 dark: the same straggler, plus two `gray-on-color` warnings on `p.caveat` and the colophon sentence (`--ink-2` #C9CCDA on `--field` #12204A).
  - 390: stragglers on "…verification.", "…decides." and the colophon title.
- **The two `gray-on-color` warnings** were about legibility, not contrast: the pair is 9.87:1 (passes AAA). The fix round still moved the dark `--ink-2` to #D0D5E6, a lighter tint of the field's hue, and the dark rescans (1440 Simulation, 390 Overview) returned `[]`.
- The stragglers are real and cosmetic. The fix round added `text-wrap: balance` on the finding and `pretty` on body text, and the 1440 light rescan returned `[]`.

**Visual overlays.** Not run: no live server or overlay injection is allowed in this run.

## Overall impression

D has the strongest poster of the four and a real idea in the ticket. Its signature, hold-to-run, had almost nothing to reveal because the sliders already updated everything live. It also turned every normal click into a failure, and it printed the ticket out of view at 1366×768.

## What's working

1. **The ticket carries the honesty.**
   - "Held-out evaluation: not run" sits on the stub.
   - The inputs fingerprint and "Identical inputs for both" sit on the episode stub.
   - The sequence ends on the word MOCK.
2. **Chart and diagram grammar.**
   - Direct end labels encode each line by colour and by dash.
   - "overshoot" is pinned to the actual peak.
   - The picker labels carry line samples.
   - The loop notes are plain language.
3. **Discipline.**
   - At most 2 lines of copy; the caveat sits directly under the claim.
   - Nothing moves on its own, and the reduced-motion path is complete.
   - Dark is designed: the ticket stays paper.

## Priority issues

- **[F2 · P1] Live sliders leave the run nothing to say.** Visitors cannot tell a preview from a run.
  - *Fix:* sliders and pickers set a pending setup, and the run commits it. Only then do the chart, the finding and the ticket change. In Streamlit this is an `st.form` submit.
  - *Suggested command:* /impeccable clarify
- **[F1 · P1] The run pill is below the fold at 1366×768, and the ticket prints away from the hand.**
  - *Fix:* put the run control at the head of the ticket column so the ticket prints from under it.
  - *Suggested command:* /impeccable layout
- **[F3 · P1] Hold-to-run cannot ship under D-027.**
  - *Fix:* present the click form as the shippable version and get approval before choosing the hold.
  - *Suggested command:* /impeccable shape
- **[F11, F19 · P2] The finding crowns a winner on IAE alone,** even when the other scores disagree or both lines are off the chart.
  - *Fix:* build the sentence from all three scores, with a failure sentence when a line leaves the chart.
  - *Suggested command:* /impeccable clarify
- **[F14 · P2] No reset.**
  - *Fix:* a quiet Reset pill beside the run.
  - *Suggested command:* /impeccable harden

## Persona red flags

- **Jordan (first-time visitor):**
  - Reads the 28 px winner sentence as the answer.
  - Sees random digits on the ticket while dragging.
  - Clicks the run and gets "Keep holding…".
  - The ticket prints out of view, and the numbers barely change.
- **Riley (stress tester):**
  - Pushes all five sliders right: both lines leave the plot, but the headline still crowns a winner.
  - Notices "Episode 1" changing its numbers without a reprint.
  - Holds Enter and fires a burst of episodes.
  - No reset.
- **Sam (screen reader, keyboard, low vision):**
  - Hears nothing after a run unless the winner flips.
  - Sliders have no units.
  - The dark hold fill is about 1.3:1, and the dashed ticket key is about 1.05:1 in dark.
- **Science-olympiad judge, 90 s:**
  - The claim cites only "error" while the ticket shows a worse overshoot.
  - Cannot tell a live preview from a run, a rigour red flag in a trust project.

## Minor observations

- After the first print the ticket loses its shadow (the clip-path stays on).
- The leader line strikes through "being".
- The colophon status list runs on.
- The registered title appears twice per screen.
- The "disturbance hits" dot sits on the setpoint, not on a response line.

## Questions to consider

1. What if the hold meant "freeze the setup, then look"?
2. What if the tickets piled up, showing that one episode proves nothing?
3. Should the poster answer its own question ("not run yet")?
4. Without the hold, which needs approval, is D still D?

## All findings (48: 0 P0, 3 P1, 17 P2, 28 P3)

| ID | P | H | Where | What | Fix round |
|---|---|---|---|---|---|
| F1 | P1 | 1 | Simulation 1366×768 | Run below the fold; ticket prints away from the hand | fixed: the run control heads the ticket column; the title line was dropped from the episode ticket |
| F2 | P1 | 1 | Run vs live sliders | A run carries almost no news | fixed: sliders and pickers set a pending setup ("Settings changed" on the run row); only a run redraws the chart, rewrites the finding and prints a ticket. Each episode also draws a new disturbance time |
| F3 | P1 | 4 | Streamlit port | Hold needs a custom component under D-027 | open: question for Elzhan if D is chosen; the click version (reduced motion) is the shippable one |
| F4 | P2 | 4 | Episode ticket | A printed ticket changes without a reprint | fixed (with F2) |
| F5 | P2 | 1 | Ticket digits | Scramble on every slider input | fixed: digits roll only on a run (shared engine) |
| F6 | P2 | 1 | Hold pill, dark | Fill about 1.3:1 | fixed: progress is a bar along the pill's bottom edge, at least 3:1 in both themes |
| F7 | P2 | 5 | Run pill | A click fails | partly: the hold stays as D's signature; the short-press hint stays |
| F8 | P2 | 5 | Run pill, keyboard | Holding Enter fires a burst | fixed: repeated keydowns are ignored |
| F9 | P2 | 7 | Run pill, motor access | Only a 600 ms hold | partly: Enter and Space run at once; with reduced motion a click runs |
| F10 | P2 | 5 | Finding vs caveat | 28 px claim, 16 px caveat | fixed: finding 24 px, caveat 20 px in ink |
| F11 | P2 | 2 | Finding text | IAE only; hides the trade-off | fixed: built from all three scores; says when they disagree |
| F12 | P2 | 2 | Actuator limit | Harder to the left | fixed: inverted in the shared engine |
| F13 | P2 | 6 | Sliders | No min, max or default mark | partly: Reset restores defaults |
| F14 | P2 | 3 | Simulation | No reset | fixed: Reset pill beside the run |
| F15 | P2 | 2 | Ticket "IAE" | Never glossed | open: copy-deck change |
| F16 | P2 | 2 | Overview 1366×768 | Loop below the fold | open |
| F17 | P2 | 1 | Reduced motion and screen readers | A run is near-silent | fixed: "Episode N printed." in the run row's live hint; the finding, also live, is rewritten on each run |
| F18 | P2 | 1 | Ticket position | Prints far from the hand | fixed (with F1) |
| F19 | P2 | 9 | Extreme settings | Off-scale note names nothing; a winner is still crowned | fixed: failure sentence when a line leaves the chart; the note names the controller and the step |
| F20 | P2 | 6 | After runs | Each run overwrites the ticket | open: a stub history is a larger change; listed in REVIEW |
| F21 | P3 | 4 | Ticket after print | Shadow lost after the first print | fixed: the print animation no longer keeps the clip |
| F22 | P3 | 4 | Ticket key, dark | Dashed key about 1.05:1 on paper | fixed: paper-safe key colour |
| F23 | P3 | 6 | Diagram vs sliders | Different words | open |
| F24 | P3 | 6 | Chart <600 px | End labels dropped | open: the pickers carry the line samples |
| F25 | P3 | 9 | Off-scale note | Quiet, unnamed | fixed (with F19) |
| F26 | P3 | 8 | Overview loop | Leader strikes through "being" | fixed: middle-anchored leaders end below the text |
| F27 | P3 | 4 | Loop notes | Noise leader crosses the label | open |
| F28 | P3 | 10 | Loop at 390 | Notes dropped | open |
| F29 | P3 | 1 | Theme toggle | Label never changes | kept: with `aria-pressed` the label must stay the same (toggle-button pattern); the pressed state is now a filled pill |
| F30 | P3 | 4 | Nav vs title | "Simulation" vs "break" | open: page names are fixed by the brief |
| F31 | P3 | 8 | Colophon status | Run-on list | fixed: hairline separators |
| F32 | P3 | 8 | Episode ticket | Registered title twice per screen | fixed: dropped from the episode ticket (R-07 is met by the colophon) |
| F33 | P3 | 8 | Tickets at 2–3 m | Read as white cards | open |
| F34 | P3 | 1 | Hold fill easing | Looks done early | fixed: linear fill |
| F35 | P3 | 3 | Hold | Sliding off does not cancel | fixed: leaving the button cancels |
| F36 | P3 | 1 | Range inputs | No `aria-valuetext` | fixed (shared engine) |
| F37 | P3 | 1 | Finding live region | Rewritten on every input | fixed: rewritten only on a run |
| F38 | P3 | 3 | `.pill` | `touch-action: none` on the CTA too | fixed: only on the hold control |
| F39 | P3 | 7 | Slider tracks | Fiddly 4–6 px per step | open |
| F40 | P3 | 8 | Slider row | Five ungrouped sliders | open |
| F41 | P3 | 2 | Picker labels | Don't say "controller" | open |
| F42 | P3 | 2 | Status ticket | G2/G2b not glossed | open: copy-deck decision |
| F43 | P3 | 2 | Fingerprint | Labelled "sha256" but not SHA-256 | fixed: the mock no longer names an algorithm |
| F44 | P3 | 2 | "Your gains" | Nothing to set | open: shared to all four |
| F45 | P3 | 8 | Chart axes | "time (step)" crowds the last tick | open |
| F46 | P3 | 8 | "disturbance hits" | Dot on the setpoint | fixed: anchored on the solid line at the episode's disturbance step |
| F47 | P3 | 8 | Header at 390 | Tall 2×2 nav | open |
| F48 | P3 | 6 | Overview honesty line | MOCK as a plain word | open |

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable critique-storage` was not run.

Questions skipped: headless run (the brief forbids stopping to ask; open questions go to Elzhan in the final report)
