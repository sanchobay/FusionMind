Method: dual-agent (A: a29bac6a6fbd39d4b · B: a14968c312b0477f7)

# Impeccable critique: B. Bench instrument (`b-instrument`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

Reviewed state: the build before the fix round (2026-12-06, about 16:15).
- **Assessment A** read the source and 15 screenshots. It also ran an in-memory copy of the mock plant, which reproduced the screenshot readouts exactly.
- **Assessment B** ran the detector: the CLI, plus rendered scans at 1440 and 390.

The **Fix round** column says what the one fix round changed.

## Design health score

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | Visibility of system status | 2 | The run key has no episode count, wipes the previous trace, and is nearly silent with reduced motion and to screen readers. |
| 2 | Match system / real world | 2 | Jargon leaks (IAE, dimensionless, u, merged). "A trace left the screen" collides with channel A. The step is drawn as a ramp. |
| 3 | User control and freedom | 2 | No reset and no default marks. The next visitor starts from the last one's settings. |
| 4 | Consistency and standards | 3 | The theme toggle looks like a fifth screen key. The status line contradicts the pickers (shared, known). |
| 5 | Error prevention | 3 | MOCK sits about 400 px from the scores. Picking the same controller twice swaps silently. |
| 6 | Recognition rather than recall | 3 | The setpoint is unnamed and the readout rows show only A/B. |
| 7 | Flexibility and efficiency | 2 | Only native keyboard support. Nothing restores a known state. |
| 8 | Aesthetic and minimalist design | 3 | Fader legends collide. The Simulation overflows 1366×768, there is dead aluminium at 1440 and 1920, and the dark bezel disappears. |
| 9 | Error recovery | 2 | Going off screen is one fader away. The message never says which channel. |
| 10 | Help and documentation | 2 | IAE and the stress controls are never explained. |
| **Total** | | **24/40** | **Acceptable** |

## Design specificity verdict

**LLM assessment.** B is authored for this product and is most convincing on the Simulation.
- Every part comes from the lab-instrument world:
  - the device body, the bezel and the screen;
  - a fader bank;
  - a 10×8 graticule with centre-axis subdivisions;
  - a per-division scale legend in place of axis titles;
  - A/B channel chips that keep one letter, colour and dash from the legend to the pickers to the readouts;
  - lamps for gate status;
  - a single orange run key and a nameplate.
- These match the product's structure: two controllers on identical inputs are two channels, and a run is an acquisition.
- **Where it thins:**
  - The Overview is a sentence on a green screen above a textbook diagram.
  - In dark, the bezel merges with the glass.
  - Above 1440 the device stretches like a web page.
- **The biggest gap:** the metaphor was visual, not behavioural. Live faders left the single-shot sweep with nothing to acquire.

**Deterministic scan.**
- CLI: 0 findings.
- Rendered scans found stragglers only, both at 390: the nameplate title "…Exploration" (3 lines) and the lamp note "…verification.".
- All real and cosmetic; no false positives.
- The fix round added `text-wrap`.

**Visual overlays.** Not run: no live server or overlay injection is allowed in this run.

## Overall impression

B has the most distinctive object and the best single screen of the four: the scope. It is weakest where a 90-second visit needs it most. The run key had no clear meaning, there was no reset, and breaking the controller was not designed as a moment.

## What's working

1. **A real scope grammar, not a chart in costume.**
   - Graticule, per-division scale and a fixed vertical scale.
   - The channel letter, colour and dash stay the same across the legend, the pickers and the readouts.
   - The dark edition reads as an oscilloscope in a second.
2. **Honesty in objects.**
   - Lamps say filled, half or empty plus a word, never colour alone.
   - MOCK tags sit on the screen and on the stress bank.
   - "Identical inputs for both" sits at the foot of the screen.
   - The registered title is confined to the nameplate.
3. **System discipline.**
   - Orange appears only on the run and CTA keys.
   - Mono is used only for measured values.
   - Lowercase panel legends; 44 px targets; a 3 px focus ring.
   - At 390 it stays a device.

## Priority issues

- **[F1 · P1] The run key has no clear meaning.**
  - Faders redraw live, so a run only re-draws the noise.
  - Each press wipes the previous trace, so the numbers jump for no visible reason.
  - The sweep never plays on the visitor's own change.
  - *Fix:* make it a single-shot instrument. Faders and pickers arm the next run, and the run acquires over a dim ghost of the previous trace.
  - *Suggested command:* /impeccable clarify
- **[F2 · P1] No reset.**
  - The next visitor starts from the last one's settings, possibly with every trace already off screen.
  - *Fix:* a secondary "reset" key in the stress bank header.
  - *Suggested command:* /impeccable harden
- **[F5, F6 · P2] Going off screen is not designed.**
  - The note names no channel and can point at the wrong one.
  - *Fix:* name the channel with its chip and mark the exit with an overrange triangle.
  - *Suggested command:* /impeccable harden
- **[F11 · P2] The Simulation does not fit 1366×768.**
  - *Fix:* shorter faders and tighter padding on short viewports.
  - *Suggested command:* /impeccable layout
- **[F12, F13 · P2] The device stretches like a web page, and the dark bezel vanishes.**
  - *Fix:* make the device a fixed-size object centred on the bench, and make the dark bezel visible.
  - *Suggested command:* /impeccable layout

## Persona red flags

- **Jordan (first-time visitor):**
  - Doesn't know the dotted line is the target.
  - Pushes gain mismatch up, sees the dashed line fly off, and reads "A trace left the screen" as channel A.
  - Presses run: the overshoot jumps 18.7 → 20.3 % with no episode count.
- **Riley (stress tester):**
  - Delay 8 plus mismatch ×2.00 sends every trace off screen, and the only response is one 14 px note.
  - No reset and no default marks.
- **Sam (screen reader, keyboard, 200% zoom):**
  - Faders announce "3" without units.
  - Nothing is announced after a run.
  - At 200% zoom the faders sit far below the chart.
- **Science-olympiad judge, 90 s:**
  - The nameplate says tuning is "not yet implemented" while Grid search and CEM are offered.
  - Notices the step drawn as a ramp.
  - The persuasive moment (one fader breaks the tuned controller while Legacy holds) is not framed.

## Minor observations

- "u" is the only signal without a word.
- Lamp rows use sentence case, while every other panel label is lowercase.
- Readouts at 20 px are small at 1–2 m.
- At 390, "results + tamper check" wraps inside a half-width key.

## Questions to consider

1. What if the faders only armed the instrument, and run fired a single-shot acquisition over a ghost of the previous trace?
2. One fader breaks Grid search while Legacy FFP holds. What if that overrange moment were the loudest thing on the page?
3. Should the instrument be a fixed-size object on the bench?
4. Could the Overview's screen already be measuring something?

## All findings (38: 0 P0, 2 P1, 16 P2, 20 P3)

| ID | P | H | Where | What | Fix round |
|---|---|---|---|---|---|
| F1 | P1 | 1 | Run key | Live faders leave run nothing to acquire; previous trace wiped | fixed: single-shot. Faders and pickers arm (the run key shows "armed"), and run acquires over a dim ghost of the last trace with the sweep. Each episode also draws a new disturbance time |
| F2 | P1 | 3 | Stress bank | No reset | fixed: "reset" key in the bank header |
| F3 | P2 | 1 | Screen top row | No episode number | fixed: "episode N" beside the screen's MOCK tag |
| F4 | P2 | 6 | Chart | Setpoint unnamed, same ink as event marks | fixed: setpoint in the screen legend; event marks use a different dash |
| F5 | P2 | 2 | Scale line | "A trace left the screen" is ambiguous | fixed: names the channel and the step |
| F6 | P2 | 1 | Chart | Off-screen state not designed | fixed: overrange triangle where the trace leaves the screen; the note names the channel |
| F7 | P2 | 6 | Readouts | No cue for the lower value | fixed: lower value at weight 600 in its channel colour, plus hidden "lower" |
| F8 | P2 | 6 | Readouts at 1440/1920 | Chips far from values; names hidden | fixed: the controller name shows beside the chip from 600 px up (phones keep it for screen readers only) |
| F9 | P2 | 5 | Readouts | MOCK about 400 px from the scores | fixed: MOCK in the readouts header row |
| F10 | P2 | 8 | Fader legends | "disturbance sensor noise" reads as one phrase | fixed: channel strips with hairline dividers and bottom-aligned two-line legends |
| F11 | P2 | 8 | Simulation 1366×768 | Overflows the fold by about 50 px | fixed: shorter faders and tighter spacing when the viewport is under 820 px tall |
| F12 | P2 | 8 | 1440 and 1920 | Device stretches; empty aluminium | fixed: the device is capped and centred on the bench and no longer stretches to the window height |
| F13 | P2 | 8 | Dark theme | Bezel and glass about 1.07:1 | fixed: dark bezel is now a visible grey |
| F14 | P2 | 4 | Top bar | Theme toggle looks like a fifth screen key | fixed: no indicator light, set apart by a divider |
| F15 | P2 | 1 | 390 | Faders about 500 px below the chart | open: listed in REVIEW |
| F16 | P2 | 10 | Readouts | IAE never explained | open: copy-deck change shared by all directions |
| F17 | P2 | 4 | Nameplate | Status line contradicts the pickers | open: D-017 constant (GAP-7), question for Elzhan and Sanzhar |
| F18 | P2 | 1 | Screen readers | No live region | fixed (shared engine plus a hidden region on the screen) |
| F19 | P3 | 6 | Stress bank | Five faders in one row | open: would reorder the brief's slider list |
| F20 | P3 | 6 | Overview loop | Jacks only at input and output | open |
| F21 | P3 | 2 | Overview loop | "u" has no word | fixed: "command u" |
| F22 | P3 | 2 | Lamps | "Core: merged" is git jargon | open: the brief fixes this wording |
| F23 | P3 | 6 | Fader scales | No range ends, no default mark | partly: reset restores defaults |
| F24 | P3 | 2 | Chart | Step drawn as a ramp | fixed: the setpoint is drawn as a step |
| F25 | P3 | 8 | ≥1600 | Flat graticule cells | partly: the device is capped (F12) |
| F26 | P3 | 6 | Faders | No `aria-valuetext` | fixed (shared engine) |
| F27 | P3 | 5 | Pickers | Silent swap | partly: the swap is now announced through the live region |
| F28 | P3 | 2 | Inputs line | Mock value labelled "sha256" | fixed: the mock no longer names an algorithm |
| F29 | P3 | 4 | Lamps | Sentence case on a lowercase panel | open: the brief's status words are kept as written |
| F30 | P3 | 8 | Overview screen | Right half of the green screen is empty | open |
| F31 | P3 | 6 | Chart at 1024 and 390 | The step mark loses its label | fixed: the step label stays at every width |
| F32 | P3 | 8 | 1024 and 390 | MOCK wraps to its own row | open |
| F33 | P3 | 8 | Overview at 390 | CTA below the first phone screen | open |
| F34 | P3 | 8 | Screen keys at 390 | Uneven 2×2 keys | fixed: equal key heights |
| F35 | P3 | 8 | Readouts | 20 px is small at 1–2 m | open |
| F36 | P3 | 7 | Booth host | No presets | partly: reset (F2) |
| F37 | P3 | 8 | Light theme | Body vs bench only about 1.24:1 | fixed: darker bench |
| F38 | P3 | 6 | Scale line | Nothing says y is the output | fixed: "y (output)" |

**Not saved:** the brief allows writes only inside `dashboard/design/variants/` and `STATUS.md`, so `impeccable critique-storage` was not run.

Questions skipped: headless run (the brief forbids stopping to ask; open questions go to Elzhan in the final report)
