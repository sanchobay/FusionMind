# M6 dashboard — UI rules

These rules apply to the mockup now and to the Streamlit kit later. Rules marked ⚙ are checked by `tools/check_mockup.py` today; the A2 kit tests (T-M6-KIT, T-M6-CLAIMS) will re-check them in the app.

**Round 4 (2026-12-07, clarity):** R-08, R-09, R-10, R-11 and R-14 are amended for the app; see "Round 4: clarity" at the end (DECISIONS D-042..D-056).

**Round 3 (2026-12-06):** the real app follows direction B "Bench instrument" (DECISIONS D-031..D-040). R-05 and R-09 are changed in place; the other differences for the app are listed under "Direction B in the real app" at the end. In the app the rules are checked by `dashboard/tests/test_guards.py` and, on the running app, by `design/final/check_app.py`.

## Tokens and styling
- **R-01 ⚙ Colour values live only in token files.** Hex and `rgb()`/`hsl()` colours appear only in `tokens.json` and the generated `tokens.css`; in the app, only in `dashboard/kit/tokens.py`. Pages and components use `var(--…)`.
- **R-02 ⚙ No raw px outside tokens.** Px values appear only in `tokens.css`. The single exception is `@media` conditions, which cannot use variables.
- **R-03 ⚙ Spacing comes only from the scale:** 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64. Line widths come from their own scale (1 · 2 · 3 · 4). Computed padding, margin and gap must be on the scale. The one exception is `auto` margins (centring).
- **R-04 ⚙ Font sizes come only from:** 12 · 14 · 16 · 18 · 20 · 24 · 28 · 40 · 56.
  - Body text is ≥ 16 px at 1920 and ≥ 15 px at 1366 (this mockup: 18 and 16).
  - 12 px is used only for uppercase micro-labels (badges, MOCK tags, section captions).
- **R-05 Numbers.** All numbers use the monospace face with tabular numerals (readouts, numeric table cells, chart ticks, hashes): JetBrains Mono in the A1 mockup, **Martian Mono in the app (direction B, D-031)**. The minus sign is U+2212.
- **R-06 ⚙ Inline styles.** The only allowed inline style is the `--pos` custom property of a slider mock.

## Claims and honesty
- **R-07 ⚙ Banner on every page.** The registered title, the subtitle and the status line appear together on every page. The status line comes from one constant (D-007, D-017).
- **R-08 ⚙ Forbidden wording.** These never appear outside the registered title: "AI" (the word on its own), AI-powered, AI controller, fusion engine simulator, validated, machine learning, neural, breakthrough, "first" as a claim, learns, realistic, flight-ready, rocket, spacecraft, satellite, Isp. ("thrust" left this list in round 4, D-052: the owner asks for a thrust gauge.)
- **R-09 ⚙ Imagery (amended by Elzhan 2026-12-06, D-032; amended again in round 4, D-043: see the end of this file).** No emoji or pictographs. One line-drawn spacecraft/thruster illustration is allowed, with the honest caption "Illustration on a simplified first-order model. No plasma or engine is simulated."; on screen it is named "test vehicle", and its exhaust is a plain line whose length is the command u. Instrument-style line drawings of the control loop, the sealed run and the data splits are allowed too. Still no reactors, plasma, planets, flames-as-decoration or agency logos, and no photo, render, glow or gradient. (The A1 mockup keeps the old rule: no vehicle imagery, glyph ◈ only.)
- **R-10 ⚙ Every number has a source label.** In the mockup, every number sits in a `data-mock` block with a visible MOCK tag. In the app, every number sits in a card or KPI row whose header carries exactly one source badge (EVIDENCE / DEV / TEXTBOOK / PUBLISHED / WHAT-IF / LEGACY / VERIFIER).
- **R-11 Controller names.**
  - Before G2b, only "Legacy FFP", "Your gains", "Grid search (dev, in-sample)" and "CEM (dev, in-sample)" appear.
  - Protocol names (C, B2, B1, C_nom, legacy_ffp) appear only in EVIDENCE results and the Methodology protocol table.
  - `pid_fixed` never appears.
- **R-12 Results are shown only when verified.** Results numbers appear only in the EVIDENCE state. NO_RESULTS, INFRA_ONLY and INVALID show no comparative numbers and no zeros.
- **R-13 Hash claims.** Never claim that a live hash equals a committed hash. "Identical inputs" refers only to two live runs.
- **R-14 Axes.** Every chart axis has a unit or says "dimensionless". Time is in "step". Final-step error is never a headline metric.

## Layout and states
- **R-15 ⚙ Width.** No horizontal scroll at 1920, 1366 or 1024. The content column is at most 1280 px.
- **R-16 Above the fold.** At 1366×768, the banner and the key status of Overview and Results are visible without scrolling.
- **R-17 States.** Each data view has defined states: empty (dashed panel, "nothing is shown" wording), loading (spinner text plus static skeleton, no heavy animation), error (red callout; failed runs are counted, not hidden), hover, focus (2 px accent outline with 2 px offset) and disabled.
- **R-18 Colour never carries meaning alone.** Badges, callouts and statuses always have text. Chart series differ by dash pattern as well as colour.
- **R-19 Streamlit only.** Build only from `st.*` widgets plus the kit CSS layer, or kit HTML parts via `st.markdown` inside `dashboard/kit/`. A missing part is a **kit gap**: add it to the kit with a test, never patch a page locally.
- **R-20 ⚙ Offline.** No external request, no CDN, fonts bundled.

## Direction B in the real app (round 3)
How the rules read for the app in `dashboard/` (the A1 mockup keeps the text above):
- **R-01 / R-02 / R-03 / R-04.** Colours live only in `dashboard/ui/tokens.py` (tested). Spacing and type sizes come from the same two scales as `var(--s1..s8)` and `var(--f12..f56)`. Literal px remain for line widths, corner radii, fixed part sizes (lamp, fader slot, column limits) and media conditions: this is a known difference from R-02, not checked.
- **R-06.** No inline `style` attribute in the app.
- **R-10.** Until a verified held-out run exists, every number sits in a block that carries a visible MOCK tag ("MOCK · dev, in-sample", "MOCK · what-if", "MOCK · demo range"). The seven badge kinds are replaced by this tag, the lamps and the seal stamp (D-031). Checked on the running app.
- **R-15 / R-16.** No horizontal scroll at 390, 1024, 1280, 1366, 1440 and 1920 wide. At 1366×768, 1440×900 and 1920×1080 each of the four screens fits one viewport; narrower or shorter windows scroll vertically.
- **R-17.** Focus is a 3 px outline in the focus colour with a 2 px offset. Targets are at least 44 px.
- **R-19.** The kit is `dashboard/ui/` (kit.py, art.py, page.py and the CSS in `ui/assets/`). Everything that calls Python is a native widget; static panels are kit HTML through `st.markdown`; the bench is one built-in `st.iframe` with its own script (D-035). No custom component.

## Round 4: clarity (2026-12-07)
How the rules read for the app after the owner's round-4 brief (DECISIONS D-042..D-056). Checked by `dashboard/tests/` and, on the running app, by `design/final/check_app.py`.
- **R-08.** "thrust" is allowed: it is the name of the controlled quantity. The rest of the list stays banned. The Mars example says "craft", never the banned words.
- **R-09 (imagery).** No vehicle imagery: the flight view, the "test vehicle" and the Overview drawing are gone. Allowed: instrument drawings (the scope, the two thrust dials, the loop diagram, the sealed run, the data splits) and, only inside the display "Example: a mission to Mars", plain line marks for the Sun, two orbits, two planets and one small craft, under the always-visible caption "Illustrative example. The mission is not simulated; only the controller's response is real." Still no emoji, mascots, photos, renders, glow, gradients, reactors, plasma or agency logos. The gauge caption is "Simplified model: no plasma or engine is simulated."
- **R-10 (source labels).** The tags are in plain words: "MOCK · practice data, not the final result" and "MOCK · what-if". Every number on screen sits in a block that carries one. Counts of checks ("Checks run: 0 of 8", "Simulator check: 28 of 28 runs match the study's code.") and short fingerprints are not measured numbers.
- **R-11 (controller names).** On screen: "Legacy controller (unchanged)", "Your own settings", "Computer search (grid)", "Computer search (CEM)"; the analytic PID is "a classic formula". Protocol names stay out of the interface until verified results exist. `pid_fixed` never appears.
- **R-14.** Unchanged, and applied to the gauge: a resting dial shows the range of thrust since the last event, never the value of the last step (D-045). The scope's axes say "thrust, model units" and "time steps".
- **R-21 Plain words (new).** Outside the "advanced" disclosure the interface does not use: IAE, ITAE, Kp, Ki, Kd, saturated, in-sample, dev, split, manifest, payload, setpoint, settling. "Overshoot" appears only together with its explanation ("overshoot: how far it swings past the target"). No exclamation marks, no emoji, no "Let's". The registered status line (R-07) is the one place that says "held-out", with "[wording pending Sanzhar]".
- **R-22 One sentence on what the screen shows (new).** Every screen has exactly one h1 and exactly one sentence that starts "What you're looking at:".
- **R-23 The verdict is computed (new).** The line under the display is made from the numbers of the run on screen (D-048). Under 10% difference it says "About the same". It is never typed in.
- **R-24 The Mars example is relative only (new).** No days, distances, speeds or fuel. The one sentence is a ratio of the two total errors (D-047).
- **R-25 One word, one meaning (new).** "Run" is one simulated run of one controller; "attempt" is the one recorded final test; "range" is what a resting dial shows; "swing past the target" is the overshoot. A name on the display is the name of the run shown, not of the picker (D-056).
- **R-26 Nothing runs over its neighbour (new).** No block of the bench display may hold more than its box, in any state, size or theme, the hardest case with the longest names included; the score table's heads stay on one line on desktop sizes. No line of a drawing runs through its legend. Text inside a drawing is at least 12 px as rendered. A window too short for one viewport scrolls: nothing overlaps and nothing is cut off under the frame's edge (1280x720 is checked for this). Checked on the running app.
