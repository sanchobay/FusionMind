# Review of the running app after round 4: clarity

2026-12-07. Reviewed: the Streamlit app in `dashboard/` as it runs on http://localhost:8501, against the owner's brief `ROUND4-clarity.md`. Reviewer: Claude Fable 5.2, the same model that built it. The three critique passes were run by reviewer agents with fresh context (they saw screenshots and source, not my reasoning), plus the Impeccable detector. No real non-specialist has read the screens yet: "understood in about one minute" is a reading, not a user test.

**Result: 32 of 32 checks pass on the running app over 132 page states; dashboard tests 133 passed; core suite 296 passed. Honest score: 88 of 100.** The twelve points are defects 1 to 8 in the list at the end.

## What changed

1. The rocket is gone: the flight view, the "test vehicle" drawings and the Overview drawing are deleted with their code. The only craft left is the small marker in the Mars example.
2. The bench has a thrust gauge: two dials (A solid needle, B dashed) next to the scope, driven by the same simulator output in the same frame.
3. "Example: a mission to Mars" is a second display of the bench: live, with the two controllers' real responses, relative figures only, caption always on screen.
4. Plain words on every screen; the three gain letters sit behind one "advanced" disclosure.
5. Every screen opens with one sentence, "What you're looking at: ...". After each run the bench states a verdict computed from that run ("B did better: ...", "About the same: ...").
6. Overview is three lines (the system, the test, why it matters), the loop in plain labels, the state of the study, one orange key to the bench.
7. Results without a run shows one calm line on what will appear and when. Tamper check says what a fingerprint is and what its check cannot catch.
8. `check_app.py` gained a jargon check, a verdict check, a gauge check, a Mars check and a check that no block of the display runs over its neighbour.

## How it was checked

- **The running app.** One Streamlit instance and one Chromium at a time. [`check_app.py`](check_app.py), output in [`check-results.json`](check-results.json): four screens, six sizes (390, 1024, 1280x720, 1366, 1440, 1920; 1280x720 stands for windows that must scroll), two themes; the bench in seven states per size (start, sealed, Mars example, hardest case, hardest case on the Mars example, "advanced" open, a run with the visitor's own settings). Last run: 32 of 32 checks; lowest text contrast 4.69:1 over 9978 text runs; smallest text 12 px; 720 samples of the two dials equal to y(k) and r(k) of the run; 2280 frames of the Mars example with no label over another and no line through the legend; 23 keyboard stops with a visible focus ring, 11 of them inside the bench; with reduced motion both displays show the final frame at once and a play key.
- **Browser against Python.** The bench computes in the browser. On every load it repeats 28 reference runs, 7 input fingerprints and 84 verdict sentences made by the Python backend and shows numbers only if all are identical. A second sweep ([`parity_cases.py`](parity_cases.py)) compared 240 runs, 60 input fingerprints and 720 verdict sentences for random settings: all identical, the runs to the last bit.
- **Tests.** `pytest dashboard/tests`: 133 passed (the verdict rules: A better, B better, a tie, a failure, swing, settling, rounding; the Python rule against the browser copy on more than a thousand made-up score pairs; the bench at zero disturbance against the saved practice runs). Core suite: 296 passed, core untouched.
- **Detector.** Impeccable `detect`, engine 0.1.35, telemetry, update check and sign-in offer off: no finding on the four live screens at 1366x768 and 390x844, in each of the three passes. It does not look inside the bench frame; the reviewers and `check_app.py` covered that.
- **By eye.** I read fresh screenshots after each change: every screen at 1366x768 and 390 wide after the last change to the screens; after the last change to the bench, both of its displays at 1366x768 (the hardest case included) and at 1280x720, and the Mars example also at 1920x1080, 1024 and 390. That reading found three defects of pass 3 (L2, L3 and L6 below) which no script had caught; each one is now a check. The last two (L7, L8) came from the new legend check and from trying window sizes that are not on the list.

No video and no screenshot is delivered in round 4 (brief, section 6). The round-3 pictures of the removed flight view are in `round3/`.

## Wording: before and after

| Before (round 3) | After (round 4) |
|---|---|
| IAE | total error over time (lower is better) |
| overshoot | overshoot: how far it swings past the target |
| saturated steps | time at full or zero power |
| settling time | "A settled on it sooner (30 steps against 55)", "only A settled on the new target" |
| setpoint | target; "new target" where it changes |
| command u, actuator, plant | power; "limit and delay"; "simplified model" |
| Legacy FFP | Legacy controller (unchanged) |
| Your gains | Your own settings |
| Grid search (dev, in-sample) | Computer search (grid) |
| CEM (dev, in-sample) | Computer search (CEM) |
| analytic PID | a classic formula |
| Kp, Ki, Kd fields in view | one "advanced" disclosure: "push · memory · damping (Kp · Ki · Kd)" |
| faders: delay, gain mismatch, disturbance, sensor noise, actuator limit | delay, model mismatch, disturbance size, sensor noise, power limit; one plain line each on hover or focus |
| MOCK · dev, in-sample | MOCK · practice data, not the final result |
| dev sample A | practice run 1 |
| steps | time steps |
| payload hash mismatch: episodes.csv | The fingerprint of episodes.csv does not match the one recorded with the run. |
| manifest, payload hash | fingerprint of the file ("a short code computed from a file") |
| held-out split (in body text) | runs the searches never saw |
| the final test run | one recorded attempt ("run" is kept for one simulated run of one controller) |
| pending | not yet |
| Checks passed: 0 of 8 (before anything ran) | Checks run: 0 of 8 |
| "Illustration on a simplified first-order model. No plasma or engine is simulated." | "Simplified model: no plasma or engine is simulated." |
| Python simulator: 28 of 28 runs identical | Simulator check: 28 of 28 runs match the study's code. |
| scores with no sentence | a verdict computed from the run: "B did better: A's total error was 1.8× as large as B's. Before the disturbance, A swung past the new target 3× as far as B." |
| (no orientation line) | every screen: "What you're looking at: ..." |
| eight gate names from the loader | "Record is in the current format", "Test used the unseen data", "Files match their fingerprints", "Summary matches the single runs", ... |

Three phrases differ from the brief's suggestions, on purpose:
- "Legacy controller (unchanged)", not "fixed legacy settings": on a screen called "Break the controller" a reviewer read "fixed" as "repaired".
- "time at full or zero power", not "time at the limit": the core counts the steps at either end of the power range.
- "total error over time" in the table head; "(lower is better)" is said once, in the table's caption, for all three columns.

The registered status line keeps "held-out" and "[wording pending Sanzhar]". The banned words of R-08 are absent ("thrust" was allowed by the brief; see `GAPS_FOR_SANZHAR.md` item 13).

## The gauge decision

Two round dials side by side, A with a solid needle and B with a dashed one, as in the scope's legend (`DECISIONS.md` D-044). One dial with two needles was rejected: at the bench's size (a dial is about 200 px at 1366x768) the needles cover each other whenever the controllers agree, which is most of a run, and one reading cannot serve two needles. Each dial has the scope's own 1 to 5 scale, 41 ticks, a target mark on the rim with the core's 2% band, a thick arc for the range of thrust since the last event and a reading in the mono font. The needle is the simulator output y(k) of the run the scope draws, set in the same animation frame. At rest the reading is that range ("2.8-3.9") under the word "range", not the value of the last step (D-045, R-14). Reduced motion: the final frame at once, plus a play key. The orange key, the end seal with the input fingerprint and its tie-in with Tamper check are as in round 3.

## Reading each screen as a 16-year-old would

| Screen | What am I looking at? | What happened? | Who won? | Why should I trust it? | Where a reader may still stumble |
|---|---|---|---|---|---|
| Overview | "a study that compares two ways for a computer to find controller settings, and where that study stands today." A controller is explained with a thermostat. | Nothing yet, and the list says so: simulator done, rules and settings "not yet", final test "not run". | Nobody: "No result is shown until the final test passes every check." | Third line: rules fixed in advance, any edit leaves a trace, the final test uses unseen runs. | "(CEM)" is a name with no expansion; the nameplate's subtitle is registered wording and is not plain. |
| Break the controller | "two controllers, A and B, each taking engine thrust to a new target, then holding it through a disturbance." | The orange key: two traces climb to the dotted target, the marked disturbance pushes them, the dials follow. | The headline under the display: "B did better", "A did better", "About the same" or "Both failed", with the reason in one or two sentences. | The seal ("sealed · verified", the fingerprint of the inputs), "A and B got identical inputs", the MOCK tag and the caveat beside the seal. | The first press with the default settings ends "About the same"; "model units"; "time at full or zero power" needs a second look. |
| Results | "where the result of the final test will appear. The final test has not been run yet." | Nothing: "No final result yet", then when it will appear. | Nobody, and the screen says so. | Eight checks in plain names (none run yet), four lines on how the test works, three drawers: open, locked, locked. | The screen is mostly empty until the final test exists. |
| Tamper check | "the saved record of the practice runs, under a seal. Alter one number and the seal breaks." | One key: 11.5517 becomes 10.3965 in a copy; the stamp turns red, "The check rejected the altered copy." | The check. | Four lamps: untouched copy passes, altered copy rejected, saved files unchanged, temporary copy deleted. The foot-note states what a file check cannot catch. | The file name "episodes.csv" and the short fingerprints are shown as they are. |

## Critique passes

Each pass: the Impeccable detector on the live pages, a heuristic critique (`design-critique`: Nielsen's ten), a UX-writing critique (`ux-writing`) and the `web-design-guidelines` review. One line per finding: finding, then fix.

### Pass 1: thrust gauge and Mars example

Heuristics:
- H1 The verdict was not the headline and the table's marks followed another rule → verdict lead at 24 px with the winner's badge, two lines kept; marks follow the verdict's 10% rule.
- H2 Resting dials made the last instant the headline, and the arc from step 0 hid the movement → the resting reading is the range since the last event; the arc counts from the last event.
- H3 "Thrust wasted" is total error under a physical name → kept (the owner's own example), worded "wasted N× as much thrust on corrections"; the mapping line states the assumption; flagged for Sanzhar.
- H4 The error plot could be read as a flight path to scale → scale note "orbits roughly to scale (tilted view); drift not to scale"; the two events are labelled like the chart's.
- H5 The first view opened on "Your own settings" → default pair is legacy against CEM.
- H6 The run has two parts and overshoot covers only the first → the head sentence names both parts; scores and verdict say "new target".
- H7 "practice run A" collided with controller A → practice runs are numbered.
- H8 The Mars view shows one controller at a time → kept (two keys, as the brief asks); the planned arc is dotted so that dashes keep meaning "B".
- H9 Each press silently switched to another practice run → a changed setting repeats the same run, with the earlier one as thin lines.
- H10 The large-screen rule could never fire (the frame is at most about 1,460 px wide) → rule moved to frames of 1,400 × 800 and up.
- H11 "Up is harsher" was untrue for model mismatch → that fader runs ×1.00 to ×2.00; hint "Up is harder"; a small mark shows each fader's start.
- H12 The caveat was far from the verdict → caveat sits beside the seal; the simulator check moved under the run key; the seal note starts "Verified:".
- H13 On a phone the run key was about 1,700 px down → the run key comes first.

UX writing:
- U1 "practice run A" → "practice run 1" (same as H7).
- U2 Running line → "Running: closer to the thrust target is better."
- U3 "the target" was ambiguous → "the new target"; an overshoot the table prints as 0.0% reads "did not swing past the new target".
- U4 Fader hints named mechanisms → one plain line each ("how shaky the thrust reading is", "the most power allowed. Up is tighter.").
- U5 "output" → "thrust".
- U6 Seal note pronouns → "Verified: A and B got identical inputs. The fingerprint of those inputs, rechecked after the run, is unchanged."
- U7 Tie phrase → "total errors less than 10% apart".
- U8 "N× lower" has no agreed meaning → "N× as large as", "N× as far".
- U9 Mars text → "Bars: thrust wasted on corrections. Shorter is better."
- U10 "Python simulator" → "Simulator check: 28 of 28 runs match ...".
- U11 Bank hint → "Up is harder. Select a slider to see what it does."
- U12 Head sentence rewritten as one sentence with both parts of the run.
- U13 Mars event label → "new thrust target" (a "new target" next to Mars reads as a new destination).
- U14 Chart label for screen readers starts "Chart:".

Guidelines:
- G1 Layout was not recomputed after sealing or on a display change → relayout on both; the screen part is observed for size changes.
- G2 A broken seal was not announced → the live region says "seal broken: do not trust this run".
- G3 A run could not be interrupted → the key again, or Escape, skips to the end.
- G4 Counts could break across lines → non-breaking spaces in "N steps", "N of M".
- G5 A clamped entry gave no feedback → "Set to X." after the allowed range.
- G6 Legend badges were hidden from screen readers → readable; the single letters are marked not to be translated.
- G7 The MOCK tag could overflow on a phone → it wraps.
- G8 Focus rings at the frame's edge were cut → the frame is 6 px wider on each side.

Detector: no finding at desktop sizes; one phone-width note on a stand-alone copy of the frame (in the app the frame sits inside the page's padding: false positive).
Not taken: a 60/40 split of the plot row; removing the names repeated in the table (the table must stand alone for a screen reader).

### Pass 2: the wording pass

First-time reader and heuristics (no finding of the highest severity):
- R1 The verdict said "did not swing past" under a dial that showed a swing after the disturbance → the second sentence opens "Before the disturbance, ...".
- R2 After a picker change the old run sat under the new name → names on the display, in the table and on the Mars keys are those of the run shown.
- R3 "Legacy controller (fixed)" read as "repaired" → "Legacy controller (unchanged)".
- R4 The Mars bars lost their name after a run → the sentence starts "Bars: ...".
- R5 The Tamper foot-note was opaque → rewritten: what would pass the file check, and what would still show the edit.
- R6 "one recorded run" was ambiguous beside the bench's runs → "one recorded attempt".
- R7 The 11.5517 of Tamper check did not match the bench's 16.13 for the same practice run → "as saved (no added disturbance)"; a test shows the bench gives 11.55 with the disturbance at zero.
- R8 "the drift is not" was a dangling phrase → "drift not to scale".
- R9 "Checks passed: 0 of 8" read as eight failures → "Checks run: 0 of 8".
- R10 Traces struck through the chart's names → names drawn above the traces with a rim in the screen's colour.
- R11 On a phone the third table head was cut in the hardest case → smaller digits in the table on phones.
- R12 "match the original" (which original?) → "match the study's code".

UX writing, guidelines, truth to the code:
- W1 "swing" meant two things (the dial's range and the overshoot) → the dial says "range".
- W2 "engine model" beside "no engine is simulated" → "simplified model"; the hints say "thrust".
- W3 "24" and "48" on the axis had no unit → "48 time steps".
- W4 The idle line "The orange key starts one" named a colour → "No run yet. Press "Hit it with a disturbance"."
- W5 With the disturbance fader at zero the key still said "Hit it with a disturbance" → "Run it with no disturbance".
- W6 The caveat hid that the searches were tuned without a disturbance → "For this bench, the searches were tuned on these practice runs, with no disturbance. The final test will use unseen runs."
- W7 "time at the power limit" counted only one end in words, both in code → "time at full or zero power".
- W8 A raw core message could reach the screen as "Technical detail: ..." → "Failed check: " and the check's plain label.
- W9 "Summary recomputes from the single runs", "taken as proportional" → "Summary matches the single runs", "Assumed: ...".
- W10 "Rules and settings were fixed first" claimed more than the check tests → "Record names the fixed rules and settings".
- W11 Fingerprint was never defined → Tamper check: "A fingerprint is a short code computed from a file. Change the file and the code changes."
- W12 The gauge key said "since the disturbance" before any run → it follows the state; the spoken label agrees.
- A1 The frame had no name → "Break the controller: test bench".
- A2 The three "advanced" fields had no description and a corrected entry was silent → described; the correction is announced.
- A3 Status lines were not announced → `role="status"` on the Tamper answer and the hidden screen line.
- A4 A slider's value was read twice → once.
- A5 The MOCK tag was all capitals by CSS → as written; only MOCK is in capitals.
- A6 In the verified state of Results: a hyphen for minus, protocol codes for the controllers, a `span` in a definition list → true minus, the bench's names, `dd`.

### Pass 3: Overview, then the last look

- O1 "fitting the runs it practised on" was a specialist's phrase → "memorising its practice runs".
- O2 "the rules are fixed", "cannot be quietly edited" beside a status of "pending" → future tense; "any edit to the results leaves a trace"; the list says "not yet".
- O3 The schematic's labels were 9.8 and 11.2 px at 1366x768, and the checker had passed them (it scaled by width; the drawing is limited by height) → drawing redone at 1244 × 246 units with larger labels: 13.5 and 15 px; the checker now measures the letters as rendered.
- O4 "command" on the first wire → "power"; blocks renamed "controller", "limit and delay", "simplified model".
- O5 The drawers drawing said "protected" twice → "open: the bench uses it", "locked: for the real tuning", "locked: one recorded attempt".
- L1 With the longer name the display's top line wrapped at 1366x768 → tighter key padding and gap; one row with the longest pair of names.
- L2 On the Mars example at 1366x768 the second row of "Bars: ..." lay under the caption → the sentence has a row of its own under the view; the mapping line is one row.
- L3 In the hardest case the score table's heads wrapped and squeezed the Mars panel until its caption lay on the verdict → head shortened to the brief's phrase ("... past the target"); heads stay on one line.
- L4 No script had caught L2 or L3 → new check "no block of the display runs over its neighbour", run in every state and size, the hardest case with the longest names included. Run against the code before the fix it fails on all three faults.
- L5 "B swung past the new target more than 100× as far as A" for 0.2% against 98.6% → a swing under half a percent beside a real one reads "barely swung past the new target".
- L6 At 1920x1080 the legend under the Mars drawing took two rows and the Mars orbit ran through "flown by A" (seen on a screenshot of the first full run) → a legend of two rows gets a strip of its own; the Mars check now fails when a line of the drawing runs through the legend, and did so on the code before the fix.
- L7 The new legend check then failed at 1024: the legend was measured while its key still read "flown"; a moment later it read "flown by A", wrapped to a second row and lay on the Mars orbit → the legend is measured with the words it will hold (either craft's letter, the longer scale note); its line samples are 20 px, which gives the one-row legend at 1366x768 18 px to spare, not 2.
- L8 Trying sizes that are not on the list (1280x720, 1366x700, a maximised browser on a 1536x864 laptop): the bench kept one viewport although its display no longer fitted, so the caption lay on the verdict and, on the Mars example, the legend on the drawing; in a scrolling frame 16 px of the bench were cut off under the frame's edge → the display keeps the height of its content, the bench sees the overflow and lets the page scroll; the legend's strip counts in that height; a scrolling frame is as tall as its content. `check_app.py` now runs 1280x720 as a sixth size and fails when any size cuts the bench off; `tests/test_app_smoke.py` keeps the three parts of the fix in place.

Not taken in passes 2 and 3: a plainer nameplate (registered wording; `GAPS_FOR_SANZHAR.md` item 19); one Tamper key that changes its label instead of two keys (Streamlit rebuilds the block); marking the whole bench as not to be translated (only the brand and the letters A and B are).

## Remaining defects (ranked)

1. **Not read by real non-specialists.** The one-minute goal rests on my reading and on two reviewer agents. Three points.
2. **The first press ends "About the same".** With the default settings the legacy controller and the CEM search are within 10% on practice run 1. It is true, and it is not a strong opening; `EXPLAIN-RU.md` gives two one-fader moves that show a clear winner each way. One point.
3. **Assistive technology.** The screen and theme keys cannot say which is on (`st.button` has no `aria-pressed`; a hidden status sentence stands in). On Tamper check the key is replaced after a press, so keyboard focus is lost. Two points.
4. **Phone compromises.** At 390 px the score table's heads wrap to as many as four lines and the Mars view labels only the disturbance. One point.
5. **Results is mostly empty** while no final test exists. One point.
6. **The nameplate is not plain** ("reduced-order, fusion-propulsion-inspired", "Tier 1"): registered wording, left for Sanzhar. One point.
7. **Small things a careful judge may see.** The bench's head sentence says "through a disturbance" even when that fader is at zero (the key then reads "Run it with no disturbance"); the Mars view flies one controller at a time; "CEM", "grid", "model units" and "episodes.csv" stay as names. One point.
8. **Windows shorter than 768 px scroll.** One viewport holds from 1366x768 up, as the brief asks. A maximised browser on a small laptop is shorter than that (about 1366x650 or 1536x740): the page then scrolls, and on some of those sizes the gauge display still fits one viewport while the Mars example does not, so the layout changes when the display is switched. Full screen (F11) removes it; `EXPLAIN-RU.md` says so. The overlap in such windows and the legend fault at 1024 were found only in the last pass, by trying windows that were not on the checked list; other unlisted sizes may still hide a fault. Two points.
9. The detector cannot look inside the bench frame; Streamlit's own frame code prints console warnings (not errors).
10. The installer of the critique skills wrote `.claude/skills/` and `skills-lock.json` in the repository root, outside `dashboard/`. Both are untracked; the owner decides whether to keep them.
11. Still open from round 3: literal px for line widths and radii (R-02); `backend/assumptions.py` and two tuning helpers are tested but unused by the four screens.

## Honest score

**88 of 100.** By measurement the app meets the brief: no vehicle imagery, a gauge and a Mars example on real simulator output, plain words with the jargon check clean, one sentence and one verdict per screen, one viewport from 1366x768 up. The twelve points are defects 1 to 8: the largest is that nobody outside the project has yet tried to read it; the newest is that the layout was only ever measured at six window sizes.

---

# Review of the running app: direction B on the real dashboard (round 3)

2026-12-06. Reviewed: the Streamlit app in `dashboard/`, not a mockup. Reviewer: Claude Fable 5.2, the same model that built it, so this is not an independent review. The bar is the acceptance list of the round-3 brief (`ROUND3-full-B.md`, with `ROUND3-B-STEER.md` on top). Nothing was lowered to pass.

**Result: 21 of 21 acceptance rows pass by measurement. Honest score: 94 of 100.** The six points are defects 1 to 5 in the list at the end: they are small, but a careful judge would see them.

## How it was checked

- **The running app.** One Streamlit instance (headless, port 8765) and one Chromium at a time (Playwright). The script is [`check_app.py`](check_app.py); its output is [`check-results.json`](round3/check-results.json): **20 of 20 checks pass over 60 page states** (four screens, five sizes, two themes, plus the run, sealed and broken-seal states).
- **Browser against Python.** The bench computes in the browser. On every load it repeats 28 reference runs made by the Python backend and shows numbers only if they are identical. A second sweep (`parity_cases.py`) compared 240 runs at random fader settings: identical to the last bit.
- **Detector.** Impeccable `detect`, engine 0.1.35 as already installed, with telemetry, update check and sign-in offer switched off by its own switches (`DO_NOT_TRACK=1`, `IMPECCABLE_NO_TELEMETRY=1`, `IMPECCABLE_NO_UPDATE_CHECK=1`) and an empty scratch folder as its home. Result per target in [`detector-results.json`](round3/detector-results.json). No `update` was run. The engine's own network traffic was not captured, so "no telemetry" rests on those switches.
- **Tests.** `pytest dashboard/tests` and the core suite; counts in [`../../REVIEW-BACKEND.md`](../../REVIEW-BACKEND.md).
- **By eye.** Every picture of the final run in [`round3/shots/`](round3/shots/): the 1440 light ones and the phone Overview and Break the controller at full size, the rest on contact sheets. The video as a sheet of one frame per second.

## Acceptance table

| # | Requirement | Evidence (measured) | Result |
|---|---|---|---|
| 1 | Four screens in direction B: Overview, Break the controller, Results, Tamper check. Method text as a short section, not a fifth screen | Four screen keys in the top bar. "Method" is a section of Results: a short list and the splits drawing. `round3/shots/*-1440-light.png`. Each screen renders in both themes in the tests (8 cases) | **Pass** |
| 2 | B's tokens, fonts, both themes, Light and Dark keys with lamps | Colours only in `ui/tokens.py`, taken from the B variant; both themes define the same token names (tests). Barlow and Martian Mono are bundled with their OFL texts in `static/fonts/`. Two theme keys, the lamp of the current one is lit | **Pass** |
| 3 | 3 to 5 instrument-style drawings, hand-authored SVG, correct in both themes | Five: the test vehicle with its thruster and dimension callouts (Overview), the control loop with controller, actuator and plant drawn as blocks (Overview), the tune, dev and test splits (Results), the sealed run folder that breaks (Tamper check), the flight view (Break the controller). All drawn with `currentColor` and tokens. No blur, glow or filter anywhere in the styles. `linear-gradient` appears three times in `bench.css`, each time with one colour: it paints the fader slot and the line on the thumb as flat stripes | **Pass** |
| 4 | Mission animation with one button, part of the instrument | The flight view sits in the same screen as the scope and shares its height scale. The one button is the orange run key "Hit it with a disturbance". `round3/shots/mission-1-before`, `-2-disturbance`, `-3-sealed`, `round3/mission.webm`, `round3/mission.gif` | **Pass** |
| 5 | Driven by the real simulator output; the mapping written in one line under the scene | The vehicles move on the same y(k) and u(k) as the traces. Line under the scene: "height = output y · tilt = setpoint − output · exhaust length = command u". Browser = Python: 28 of 28 reference runs and 7 of 7 input hashes on every load; 240 of 240 random runs and 60 of 60 hashes in the sweep | **Pass** |
| 6 | Labelled MOCK / dev, in-sample; honest caption; no mission numbers | "MOCK · dev, in-sample" on the screen and on the score table. Caption on the screen: "Illustration on a simplified first-order model. No plasma or engine is simulated." No days, fuel, delta-v or distance anywhere in the interface text (searched) | **Pass** |
| 7 | The run ends sealed: stamp with the input hash and "verified"; the same stamp turns red on the Tamper check | Bench: "sealed · verified, inputs 967c…8a41" after the hash of the inputs is computed again. Tamper check: "seal broken · rejected" in red with the altered file's hash. `round3/shots/mission-3-sealed-1440-dark.png`, `round3/shots/tamper-broken-1440-light.png` | **Pass** |
| 8 | Reduced motion: a static final frame plus a play key | With reduced motion on: 250 ms after the key the run is sealed, all 48 points are drawn, the play key is shown; play runs the sweep and seals again. `round3/shots/mission-reduced-motion-static-1440-dark.png` | **Pass** |
| 9 | Placement decided, with a one-line reason | Inside Break the controller. `DECISIONS.md` D-033: the vehicles move on the very y(k) and u(k) the scope is drawing, so the picture can be checked against the trace at a glance, and the run key stays the one button | **Pass** |
| 10 | R-09 conflict handled openly | `DECISIONS.md` D-032 with Elzhan's wording, `UI_RULES.md` R-09 rewritten, `GAPS_FOR_SANZHAR.md` item 10. The exhaust is a line with tick marks whose length is the command | **Pass** |
| 11 | Faders with built-ins only; same results as the backend | Real vertical range inputs inside Streamlit's built-in `st.iframe`, computed in the browser. No custom component anywhere in the code (searched). Same numbers as the Python backend: row 5 | **Pass** |
| 12 | Backend owned and reviewed; tests green | `REVIEW-BACKEND.md`: four real defects fixed. `pytest dashboard/tests`: 72 passed. Core suite: 296 passed | **Pass** |
| 13 | Results: four honest states; no invented number today | NO_RESULTS, INFRA_ONLY, EVIDENCE, INVALID each have a test. Today the screen shows NO_RESULTS and no number (test). The demo states are off unless `FM_DEMO_STATES` is set, and carry no numbers | **Pass** |
| 14 | Tamper check: one action on a temporary copy, the seal breaks, reset | One key, "Alter one number", then "Reset". Four lamps report: untouched copy verifies, altered copy rejected, committed files unchanged, temporary copy deleted. A test refuses any edit inside `results/` | **Pass** |
| 15 | Sizes 390, 1024, 1366, 1440, 1920 in both themes, no horizontal scroll | No horizontal overflow in 60 page states | **Pass** |
| 16 | One viewport at 1366 × 768, 1440 × 900, 1920 × 1080 | No vertical scroll on any screen, both themes. Fader travel: 128, 195 and 320 px (B: 190 px at 1440) | **Pass** |
| 17 | Targets 44 px; visible focus; keyboard | Every button, select and input is at least 44 px. 23 focus stops, 12 inside the bench, a ring on each. Arrow keys move a fader (delay 0 to 2), Enter runs and seals, Enter and Space work on the screen and theme keys | **Pass** |
| 18 | No raw hex outside the tokens; MOCK on every number; wording R-07 to R-14; status line | Guard tests: colours only in the tokens, no banned wording. Live: every number sits in a block with a MOCK tag; no banned wording in visible text; the nameplate with title, subtitle and "tuning methods implemented; not yet evaluated on held-out data [wording pending Sanzhar]" is on every screen | **Pass** |
| 19 | Contrast; network 0; console errors 0 | Lowest text contrast 4.69:1 over 3572 text runs; smallest text 12 px. 0 requests to another host and 0 console errors in 60 page states | **Pass** |
| 20 | Shots, video up to 20 s, GIF up to 8 MB | 24 pictures in `round3/shots/`. `round3/mission.webm`: 11.2 s read by ffprobe, 0.58 MB, 1366 × 768, dark: two seconds idle, one key press, the sweep, three seconds sealed. `round3/mission.gif`: 0.89 MB, 960 px wide | **Pass** |
| 21 | Detector clean | Source scan: no findings. 24 live views (4 screens, 2 themes, 1440 × 900, 1366 × 768, 390 × 844): no findings, after one fix (below). The detector does not look inside the bench frame, so the frame document was scanned as a page of its own: no findings at 1440 and 1366; at 390 it flags the note under the run key as touching the window edge, which is true only for that copy (in the app the frame starts 17 px in, measured); the copy with that inset has no findings | **Pass** |

The detector judges patterns, not layout: an empty result means "none of its rules fired on these 33 targets", nothing more.

## Side by side with the B variant

| B variant, round 2 (static page) | Real app, round 3 |
|---|---|
| ![B variant, simulation](../variants/b-instrument/shots/fold/simulation-1440-light.png) | ![App, Break the controller](round3/shots/break-sealed-1440-light.png) |
| ![B variant, overview](../variants/b-instrument/shots/fold/overview-1440-light.png) | ![App, Overview](round3/shots/overview-1440-light.png) |

| | B variant | Real app |
|---|---|---|
| Body, screen, top bar, lamps, type, colours | The reference | The same tokens and fonts. Kept |
| Screens | overview, simulation, results + tamper check, method | overview, break the controller, results, tamper check. Method is a section of Results |
| Traces | Drawn from made-up series | The simulator's output for the chosen controllers and fader settings (dev split) |
| Scope | Scope only | Scope plus the flight view on the same height scale |
| Faders | 190 px of travel at 1440 × 900 | 195 px at 1440 × 900, 128 px at 1366 × 768, 320 px at 1920 × 1080 |
| Pickers | A label line above each picker | At desktop sizes one row each: channel badge, trace sample, picker. The words "channel A, solid" stay for screen readers. On a phone the label line is shown as in B |
| "Your gains" | Nothing to set (open item in round 2) | Three fields, Kp, Ki and Kd, inside the demo range |
| Run key | "run new episode" | "Hit it with a disturbance": runs the next dev sample, sweeps, seals |
| Seal | None | Stamp with the input hash; the same stamp breaks on the Tamper check |
| Proof that the screen is honest | None needed (static) | Lamp line "Matches the Python simulator on 28 of 28 reference runs"; no numbers if it does not |
| Theme keys | Carry `aria-pressed` | Do not (defect 1) |

## The one review-and-fix pass

The first full run of the check on the running app was the review. Found and fixed:

1. Streamlit's own "skip to content" link and its main region took focus without a ring. Ring added.
2. Text under 12 px on a phone: the file endings in the sealed-run drawing (11.2 px) and the notes in the splits drawing (11.6 px). Both drawings changed; the smallest text is 12 px now.
3. In the vehicle drawing the label "disturbance d" touched the ruler. Moved.
4. The faders had about 80 px of travel at 1440 × 900 against 190 px in B. The pickers and the gain fields now take one row each at desktop sizes; travel is 195 px.
5. Results did not say in a machine-readable way where its numbers come from. The screen now carries a "mock" or "evidence" mark that the check reads.
6. Two crash paths in the results loader (a cut-off journal, a manifest that is not an object) now give INVALID. Details in `REVIEW-BACKEND.md`.

The pictures of the final run showed three more things. They were fixed and the whole check was run again:

7. In the flight view the channel letter rode on the vehicle and was cut off when the output went near the top of the scale. The letters are pinned to the top corners now.
8. The check claimed "about 11 s" for the video without measuring; ffprobe read 14.5 s, the first 4 s of it the page loading. The check now cuts the loading part (measured from the end of the recording, because the recorder can start late) and reads the length with ffprobe: 11.2 s.
9. Detector: the rounded seal stamp inside the screen was read as a card inside a card (Results, Tamper check, bench). The stamp is a square frame now, which also looks more like a stamp.

## Remaining defects

Ranked by how much a judge at the booth would notice.

1. **The screen and theme keys do not tell a screen reader which one is on.** B's keys carried `aria-pressed`; Streamlit's button cannot. A hidden line "Screen: Overview. Theme: light." stands in, and the lit lamp shows it to the eye. Cost: 2 points.
2. **Near the edges of the scale the vehicle drawing is cut by the screen edge**: the nose above about y = 4.5, the exhaust below about y = 1.8. The trace beside it stays exact. Cost: 1 point.
3. **Results has little on it while the state is NO_RESULTS**: four empty readouts in a large screen. Honest, but it looks unfinished next to the bench. Cost: 1 point.
4. **One viewport holds at the three required sizes (and at 1536 × 864), not at 1280 × 720.** A projector of that size gets a page that scrolls (821 px of content). Cost: 1 point.
5. **Some text blocks run over two lines**, which round 2 did not allow. Measured after the final run: at 1440 px three blocks on Results run to three lines (two Method items and the note under the checks); at 390 px ten blocks do, the longest four lines (the explanation on Results). The three-line headline on Overview is meant. Cost: 1 point.
6. The detector cannot see inside the bench frame. It scanned a copy of the frame document in its start state, not the embedded, sealed state.
7. Streamlit's own frame code prints console warnings: "Unrecognized feature: …" for entries of its `allow` list, and one that a frame with scripts and the same origin can leave its sandbox. They are warnings, not errors, and come from how Streamlit embeds any HTML. The frame holds only this project's own document; nothing from another source is put into it.
8. Drawing labels scale with their drawing. Below about 360 px wide, or in a 1200 × 700 window, some fall under 12 px. Neither is one of the five tested sizes.
9. `UI_RULES.md` R-02 (no raw px outside the tokens) is met for colours, spacing and type sizes, not for line widths, radii and fixed part sizes. Written down in `UI_RULES.md`.
10. `backend/assumptions.py` and two helpers in `backend/tuning.py` are tested but not used by the four screens.

## Open, not defects

- The status line is a placeholder until Sanzhar words it (`GAPS_FOR_SANZHAR.md`).
- Sanzhar has not yet seen the vehicle drawing and the flight view (`GAPS_FOR_SANZHAR.md` item 10).
- Who may let the dashboard read the held-out run once it exists (`REVIEW-BACKEND.md`, open question).
