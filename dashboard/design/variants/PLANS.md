# M6 dashboard: four design directions (plans)

Written before any page code, as the `frontend-design` skill asks: pass 1 is the plan, pass 2 reviews it against the AI-default looks and revises it. Elzhan picks one direction. This file does not pick.

## 0. Product context (stand-in for Impeccable's PRODUCT.md)

Impeccable wants a PRODUCT.md interview first. This run is headless and may write only inside `variants/`, so the context below is inferred from the brief, CONSTRAINTS.md and UI_RULES.md. Assumptions are marked [A].

- **What it is.** The M6 Streamlit dashboard of FusionMind, shown on one offline laptop at the WISPO 2026 booth.
- **Who looks at it.** Science-olympiad judges and visitors. They stand at arm's length to about 2 m [A] and spend 60 to 90 seconds [A, from the A1 "booth path 90 seconds"].
- **Its job.** Ask "Can automatic controller tuning be trusted?", show the loop under test and the honest gate status, then let the visitor try to break a controller on a mock plant.
- **Modes.** Overview is Read. Simulation is Operate.
- **What would feel wrong.** Glow, neon, holograms, the generic "AI dashboard", filler text, too many pages or buttons, any number that looks like a result.

## 1. Shared content (all four directions use these words)

Copy is fixed here so it cannot grow back into filler. Every paragraph is at most 2 lines at 1366 and 1440.

| Slot | Text |
|---|---|
| Question | Can automatic controller tuning be trusted? |
| Lede | We compare four ways to tune one controller on an abstract plant. |
| Honesty line | No plasma or engine is simulated. Every number on these screens is MOCK. |
| Gate rows | Core: merged. Protocol freeze (G2): pending. Gains freeze (G2b): pending. Held-out evaluation: not run. |
| Gate note | No result is shown until the held-out run passes verification. (Round 2: D drops it; its ticket stub already says "Held-out evaluation: not run".) |
| Overview CTA | Try to break the controller |
| Simulation title | Break the controller |
| Controllers | Legacy FFP, Your gains, Grid search (dev, in-sample), CEM (dev, in-sample) |
| Stress controls | Delay (steps), Gain mismatch (×), Disturbance, Sensor noise, Actuator limit (all dimensionless except delay) |
| Run | Run new episode (D: Hold to run a new episode; with reduced motion the label is "Run a new episode") |
| Scores | IAE (lower is better), Overshoot (%), Saturated steps (of 80) |
| Identical inputs | Identical inputs for both: same plant, setpoint, disturbance and noise draw. |
| Caveat | One episode proves nothing. The held-out test decides. |
| Stub 3 | Results + Tamper check: nothing to show until the held-out run passes verification. |
| Stub 4 | Method: plant, protocol, metrics and sources on one page. Not built in this mockup. |
| Banner (R-07) | Registered title, subtitle and the D-017 status line. Each direction gives them one quiet home (see section 4.2). |

The status line is rendered as a list, not as a string joined with middle dots. The repo constant (D-017) is stale (GAP-7): it says tuning is not there yet, while grid search and CEM are in the code. Since round 2 the variants show "tuning methods implemented; not yet evaluated on held-out data [wording pending Sanzhar]", marked as a placeholder. The final wording is Sanzhar's.

## 2. The four directions at a glance

| id | Name | Thumbnail silhouette (what a non-designer sees in 2 s) | Light / dark | The one memorable element |
|---|---|---|---|---|
| `a-textbook` | Figure 1 | White page, one text column, a wide numbered figure, small serif text | Textbook page / lecture-hall blackboard | The sentence is the legend: the controller names in "Compare [Legacy FFP] with [Grid search]" are the pickers, drawn in their line's colour and dash |
| `b-instrument` | Bench instrument | A grey device body with a big screen and a bank of five vertical faders | Aluminium body with reflective LCD / graphite body with black screen | The scope screen: graticule, channel readouts, a single-shot sweep when you press run |
| `c-product` | Workbench | App shell: wine sidebar and status bar, one panel with a metric strip over a chart, right inspector | Warm light app / plum dark app, the wine frame in both | Each score is a tab that draws its own evidence on the chart (IAE shades the error area, overshoot marks the peak, saturation ticks the steps) |
| `d-explainer` | Ticket | Bright yellow page, very large black headline, a chart on a paper sheet, a white paper ticket | Yellow field / deep blue field, the ticket stays paper | Hold to run: the button fills, digits roll into the new values, a ticket prints with a MOCK stamp |

## 3. Direction plans

Spacing scale for all four: 4 8 12 16 24 32 48 64. Font sizes for all four come from the R-04 scale: 12 14 16 18 20 24 28 40 56 (12 only for the MOCK tag). Each page has one tokens block; no colour value appears outside it.

### A. Figure 1 (calm textbook, explorable)

**References used:** A1 Distill (sliders directly under the figure, numbered figures), A2 Ciechanowski (one idea per figure, coloured words that match the drawing), A7 Bret Victor (controls inside the sentence), A5 Observable Plot (thin axes, direct labels), A6 OWID (a source line under every figure), A8 Stripe Press (book-grade type on screen).

**Physical scene.** A judge reads the booth laptop at arm's length in a bright hall: a printed page. In a dim hall or in the evening the same chapter is on the lecture-hall blackboard.

**Palette (4 to 6 named colours per theme)**

| Role | Light: textbook page | Dark: blackboard |
|---|---|---|
| Ground | Paper `#FBFBF9` | Board green `#1F3B30` (round 2; was `#233029`) |
| Text | Ink `#1A1F2B` | Chalk `#ECEAE3` |
| Secondary text, control lines | Ink grey `#4B5263` | Dust `#B4BBB2` |
| First controller (solid) | Spot blue `#1F5FAD` | Chalk blue `#9CC3F0` |
| Second controller (dashed) | Ochre `#9A5A00` | Chalk yellow `#EBC86E` |
| Hairlines (figure rules, decorative) | Rule `#C9CDD6` | Rule `#55705F` |

**Type.** Source Serif 4 (OFL): question, headings, running text, math variables in italic. Source Sans 3 (OFL): figure labels, captions, slider labels, nav, numbers in figures (tabular). Serif text and sans figure labels is the vernacular of physics textbooks.

**Layout (1440, Overview)**

```
running head: registered title, small italic                Overview  Simulation  Results + Tamper check  Method  [Dark]
----------------------------------------------------------------------------------------------------------------------
| text column (~680)                                          | margin (~280)                    |
| Can automatic controller                                    |                                  |
| tuning be trusted?                      (56, serif)         |                                  |
| We compare four ways ...                (20)                | margin note: honesty line        |
| Figure 1 ---------------------------------------------------------------------------- (text + margin width)
|   r(k) -> (Σ) -> [Controller] -> [Actuator: limit + delay] -> [Plant] -> y(k)       |
|           ^- ----------------- y(k) + sensor noise n(k) ---------------------------|  |
| Figure 1. The loop under test. Schematic, not to scale.                                         |
| Table 1. Where the study stands (three rules, two columns)  | margin: gate note                 |
| [ Try to break the controller ]                                                               |
colophon: title / subtitle / status list
```

**Layout (1440, Simulation)**

```
Break the controller                                            (40)
Compare [Legacy FFP v] with [Grid search (dev, in-sample) v].  (28; the pickers are underlined in their line's colour and dash)
Figure 2 ----------------------------------------------------------------------------------- MOCK
|  setpoint (dotted), first pick (solid blue), second pick (dashed ochre), labels at line ends   |
-----------------------------------------------------------------------------------------------
Delay  Gain mismatch  Disturbance  Sensor noise  Actuator limit        [ New episode ]   (sliders right under the figure)
Figure 2. Output y over 80 steps, dimensionless. Identical inputs for both ... sha256 ... MOCK
Table 2. Scores on this episode (MOCK). Lower is better.   controller | IAE | overshoot | saturated steps
One episode proves nothing. The held-out test decides.
```

**At 390.** Stays a book page, never cards: one column, the running head wraps to two small lines, the nav becomes a two-by-two table of contents, the sentence pickers stack, figures go edge to edge, sliders stack full width, the tables keep their rules.

**Principles.** Every visual has a number, a caption and a source line. Colour only marks the two controllers. No boxes around anything; rules and white space do the grouping. Nothing animates; the figure redraws as you move a slider.

**Pass 2 review against the AI defaults, and what changed.**
- First instinct was cream paper, a high-contrast italic serif headline and a terracotta second line: AI default 1 almost exactly. Changed to neutral white paper (`#FBFBF9`, no yellow cast), a text serif at text contrast (Source Serif 4, not a display Didone) and the two-colour textbook print (spot blue plus ochre).
- Risk of default 3 (broadsheet hairlines everywhere): rules appear only in the two tables (three rules each, the book convention) and under the running head. No multi-column newspaper layout.
- First dark idea was "the same page, inverted, on near-black": default 2. Changed to a blackboard: green-grey ground, chalk colours, same chapter. Both themes come from the classroom.
- The status line is a list, not a middle-dot string. No eyebrow labels, no all-caps labels, no arrows appended to buttons.

### B. Bench instrument (the console, as one lab instrument)

**References used:** B3 Teenage Engineering (industrial precision, few colours, lowercase legends, exact alignment), B7 Open MCT (time on x, telemetry readouts next to the plot), B4 Windy (an instrument surface that stays readable without glow), B2 Grafana (a source tag on every panel), B5 DSN Now (plain wording for live status), B6 ESA Operations (sober control-room order).

**Why "instrument" and not "panels".** A grid of dark panels would collapse into C and into the existing A1 dark mockup. One lab instrument keeps the control-room idea and stays honest: it is a measuring device, not a fusion console.

**Physical scene.** The laptop sits on the booth table; a judge leans in and plays without scrolling (everything fits 1366×768). Daylight: a light aluminium instrument with a reflective LCD. Dim hall: the graphite edition with a black screen.

**Palette**

| Role | Light: aluminium + LCD | Dark: graphite + black screen |
|---|---|---|
| Body | Aluminium `#D9D9D5` | Graphite `#2B2C30` |
| Legends, text | Legend ink `#1C1D20` | Legend white `#E8E6E1` |
| Secondary legends | Ink grey `#4A4C52` | Ash `#A7A9AE` |
| Screen | LCD `#C3CAB5` | Glass `#0F1110` |
| Channel A trace (solid) | LCD ink `#15180F` | Channel yellow `#F2C744` |
| Channel B trace (dashed) | LCD blue `#1E3F9A` | Channel cyan `#56C2E6` |
| Run key (the only accent) | Signal orange `#F05A0A` | Signal orange `#FF6B1F` |

**Type.** Barlow (OFL): legends, lowercase, like printed panel legends. Martian Mono (OFL): readouts only (measurements). No other faces.

**Layout (1366, Simulation, one screen, no scroll)**

```
+-- instrument body -----------------------------------------------------------------------------+
| (◈) FusionMind   [overview] [simulation] [results + tamper check] [method]          [dark key] |
| +-- screen (bezel) --------------------------------------+  +-- channels + faders -----------+ |
| | A  Legacy FFP  ____      B  Grid search  _ _ _   mock  |  | channel a  [Legacy FFP     v]  | |
| | +----+----+----+----+----+----+----+----+----+----+   |  | channel b  [Grid search    v]  | |
| | graticule 10 x 8, traces, step and disturbance marks   |  |  |    |    |    |    |          | |
| | 8 steps/div    0.25/div, dimensionless                 |  |  o    |    o    |    |  faders   | |
| | IAE  a 19.15  b 10.28 | overshoot ... | saturated ...  |  |  |    o    |    o    o          | |
| +--------------------------------------------------------+  | delay gain dist noise limit    | |
| identical inputs ... sha256 ...                     mock     | [        run episode        ]  | |
| nameplate: registered title / subtitle / status             +--------------------------------+ |
+------------------------------------------------------------------------------------------------+
```

**Layout (Overview).** Same body. The screen shows the question; four status lamps sit beside it (lamp plus words, never colour alone); below, the loop is printed on the panel as a signal-flow graphic with jacks at every port (the way synthesizer and test-gear panels print their block diagram); one orange key: "try to break the controller".

**At 390.** It becomes a handheld instrument: mode keys in a 2×2 block, the screen full width, the readouts under it, the five faders still vertical in one row (five 56 px faders fit 342 px), the run key full width. Still a device, not a stack of cards.

**Principles.** All controls visible at once. Mono only for measurements. Orange only on the run key. No glow, no gradients, no fake metal: flat vector rendering of a device. Motion only on run: the trace sweeps once, left to right (single-shot acquisition); with reduced motion it draws at once.

**Pass 2 review and what changed.**
- First instinct was the dark mission console with a cyan accent and a glowing grid: the A1 mockup again and AI default 2. Changed: light aluminium is the default, the dark edition is graphite hardware (`#2B2C30`, not near-black), traces are flat lines with no bloom.
- Risk of "mono as costume": mono is used only for measured values and the screen readouts; legends are Barlow.
- All-caps legends are the panel convention but also an AI tell; changed to lowercase legends (the Teenage Engineering convention).
- Risk of skeuomorphic kitsch: no textures, bevels or shadows on keys; identity comes from the body/screen/fader layout.

### C. Workbench (finished product)

**References used:** C4 Plausible (one stats row glued to one main chart, each stat a tab), C1 Linear (neutral surfaces, one accent, tight spacing), C2 Vercel Geist (token discipline, segmented control, deployment-pipeline status), C3 Stripe Docs (page header: title plus one line), C5 Radix Themes (accessible controls, a radius hierarchy, an inspector panel on the right).

**Physical scene.** The judge uses it like the software tools they know; some open it on a phone. Light by default; the dark theme is the app's own dark mode, neutral grey, not navy and not black.

**Palette**

| Role | Light | Dark |
|---|---|---|
| Canvas | Canvas `#F5F1F2` | Canvas `#211820` |
| Panels | Surface `#FFFFFF` | Surface `#2B2029` |
| Text | Ink `#1E1319` | Ink `#F1E9ED` |
| Secondary text | Slate `#5F525A` | Slate `#B9A9B2` |
| Control borders (≥ 3:1) | Steel `#8A7D85` | Steel `#8E7D88` |
| The one accent, also the first controller | Raspberry `#B4165E` | Raspberry `#FF85B8` |
| App frame (sidebar, status bar, phone tab bar) | Wine `#3A1029` | Wine `#3A1029` |

The second controller is drawn in Ink, dashed. One accent and one neutral: the Linear/Geist discipline. This is the round-2 palette; round 1 used cool greys with a teal accent (`#0B7A70` / `#4FC7B6`), see section 9.

**Type.** Atkinson Hyperlegible Next (OFL) for the interface and Atkinson Hyperlegible Mono (OFL) for numbers. Chosen for legibility at booth distance, not Inter.

**Layout (1440, Simulation)**

```
+ sidebar 256 ------+ main -------------------------------------------------+ inspector 320 ------+
| (◈) FusionMind     | Break the controller                          MOCK    | Run settings   MOCK |
| registered title   | +-- one panel -----------------------------------+  | Controller A  [v]   |
| (small, 3 lines)   | | [IAE        ][Overshoot   ][Saturated steps]   |  | Controller B  [v]   |
| ----------------   | |  Legacy 19.15  Legacy 18.7 %  Legacy 2 of 80   |  | Delay      3 steps  |
| Overview           | |  Grid   10.28  Grid    6.1 %  Grid   0 of 80   |  | Gain mismatch ×1.00 |
| Simulation  <      | | ---------------------------------------------- |  | Disturbance  0.30   |
| Results + Tamper   | | chart: the selected tab draws its evidence     |  | Sensor noise 0.020  |
| Method             | +------------------------------------------------+  | Actuator limit 2.0  |
| status list        | Identical inputs ... sha256 ...                      | [ Run new episode ] |
| [Dark theme]       | One episode proves nothing. The held-out test decides.|                    |
+--------------------+-------------------------------------------------------+---------------------+
```

**Layout (Overview).** Page header with the question, the lede and the one primary button on the right. Below: the gate pipeline (Core → G2 → G2b → Held-out, each node with an icon and a word), then the loop as a clean schematic in one panel, then the honesty line.

**At 390.** It becomes a phone app: a top bar with the name and the theme toggle, a bottom tab bar with the four screens, the metric tabs as three equal columns over the chart, the run settings as a section under the chart. Recognisable by the tab bar and the joined metric strip, not by cards.

**Principles.** One accent. Borders, not shadows. A radius hierarchy (panel 12, control 8, chip full). No identical cards: the metric strip and the chart are one object. Every metric explains itself on the chart.

**Pass 2 review and what changed.**
- First instinct was Inter, indigo, four KPI cards above a gradient area chart: the AI dashboard (defaults 4 and 5). Changed: Atkinson Hyperlegible, teal, no KPI cards (a joined strip that controls the chart), the only filled area is the IAE error area, which is what the metric measures.
- No soft grey shadow under every panel; no eyebrow labels; the status line is a list.
- Dark theme on near-black with one bright accent would be default 2; changed to a mid-dark neutral (`#18191C` canvas, `#202125` panels) with a muted teal.

### D. Ticket (data-journalism explainer + one tactile motion layer)

**References used:** D1 The Pudding (a saturated colour field; the reader does something, then reads the result), D7 FlowingData (the headline states the finding), D4 Datawrapper River (annotations with leader lines), D2 FT Visual Vocabulary (direct labels instead of a legend), M1 dqnamo Kitchen (hold to confirm, scramble digits, ticket and stamp, tactile press), M2 60fps.design (short exponential ease-out, 1 to 2 px press travel, nothing moves on its own).

**Physical scene.** A noisy booth; passers-by glance from 2 to 3 m. A large headline on one bold colour field catches them; the ticket is something to hold. Yellow in daylight; a deep blue field in a dim hall, where the ticket stays paper because it is an object.

**Palette**

| Role | Light: yellow field | Dark: blue field |
|---|---|---|
| Field | Signal yellow `#FFD234` | Night blue `#12204A` |
| Text, first controller (solid) | Ink `#000000` | Cream `#FFF6DC` (text), Signal yellow `#FFD234` (first controller) |
| Second controller (dashed) | Cobalt `#1D3FC4` | Sky `#9DB8FF` |
| Sheet under the chart (round 2) | Paper `#FFFCF2` | Deep blue `#0A1330` |
| Ticket paper | Paper `#FFFCF2` | Paper `#F6F0E1` |
| MOCK stamp | Stamp red `#C8211B` | Stamp red `#C8211B` |
| Secondary text | On the field: none, ink only (round 2; was ink brown `#3D3A2E`). On paper: `#4A4535` | On the sheet: mist `#C5CCE0` |

**Type.** Archivo (OFL, variable weight and width): heavy headline at normal width, regular text, a slightly narrow cut for ticket fields. Numbers use tabular figures so rolling digits do not jitter.

**Layout (1440, Overview)**

```
yellow field ---------------------------------------------------------------------------------------
FusionMind                                         Story   Break it   Results + Tamper   Method   [dark]
Can automatic controller        (56, heavy, left)
tuning be trusted?
We compare four ways to tune one controller on an abstract plant.                       (20)
1  The loop      diagram in ink on the field, three short annotations with leader lines
2  Where it stands
   +-- ticket (paper, soft shadow) ------------------------------+ - - stub - - +
   | FusionMind: AI-Driven ... (printed as the ticket's title)     |  held-out    |
   | core                 merged                                   |  evaluation  |
   | protocol freeze (G2) pending                                  |  not run     |
   | gains freeze (G2b)   pending                                  |              |
   +---------------------------------------------------------------+ - - - - - - -+
3  [ Try to break the controller ]
```

The numbers 1 2 3 are the booth path, a real sequence, so numbering carries information here.

**Layout (Simulation).** The headline states this episode's finding and rewrites itself after every run ("On this episode, Grid search (dev, in-sample) kept the error smaller."), with the caveat right under it. Two pickers with their line samples, the chart on the field with direct labels and two annotations, the five sliders in a row with large values, the hold-to-run pill, then the episode ticket that prints after each run, with the MOCK stamp.

**At 390.** Still a poster: the field, the heavy headline (40), the ticket turns vertical with the stub at the bottom, the hold button runs full width. The phone feels like holding the ticket.

**Principles.** One colour field, ink, paper. Motion only answers a press: hold fill (600 ms), digit roll (420 ms), ticket print (300 ms ease-out) and stamp (180 ms). With reduced motion the button is a plain click and everything appears at once.

**Pass 2 review and what changed.**
- First instinct was yellow plus black boxes, hard offset shadows and heavy condensed type: the neobrutalist default. Changed: no black boxes, no offset shadows; the ticket has a soft real shadow (offset plus blur) and a perforated stub; the headline is heavy but normal width; the button is a rounded pill.
- No single highlighted word in the headline; the dynamic headline changes as a whole sentence.
- Risk of copy creep in an "explainer": the copy deck above is the whole text; annotations are four words or fewer.

## 4. Hard questions

### 4.1 How does each direction stay recognisably different at 390 px?

Each direction keeps its object, not a card stack:
- **A** stays a book page: running head, one text column, edge-to-edge figures, rules in the tables, a table-of-contents nav.
- **B** becomes a handheld instrument: the body colour, the screen block and the row of five vertical faders survive at 390.
- **C** becomes a phone app: bottom tab bar, joined metric strip, settings section under the chart.
- **D** stays a poster with a ticket: the yellow (or blue) field, heavy type, a vertical ticket with the stub at the bottom.

### 4.2 Where does the registered title live without dominating every screen? (open question to Elzhan)

One answer per direction; each also carries the subtitle and the status line together, as R-07 asks:
- **A:** the book's running head at the top of every screen (small italic), plus the colophon at the foot with subtitle and status. *Fix round:* R-07 needs title, subtitle and status together, so the running head is now the short name "FusionMind" and the colophon holds all three.
- **B:** the instrument's nameplate, a small plate along the bottom edge of the body.
- **C:** the project name in the sidebar header (three small lines); on a phone, the page footer. *As built:* the footer holds the registered title with the subtitle and status at every width (R-07); the sidebar shows the short name.
- **D:** printed as the event title on the status ticket and on every episode ticket, plus a small colophon at the foot. *Fix round:* dropped from the episode ticket (twice per screen was noise); the colophon carries title, subtitle and status together.

### 4.3 The ONE memorable element of each direction

- **A:** the sentence is the legend (Bret Victor plus Ciechanowski): the controller names inside "Compare … with …" are the pickers, underlined in the line's own colour and dash.
- **B:** the scope screen, with its graticule, channel readouts and a single-shot sweep on run.
- **C:** score tabs that draw their own evidence on the chart.
- **D:** hold to run, then the printed episode ticket with the MOCK stamp.

### 4.4 Hold-to-run in Streamlit without breaking D-027

Honest answer: a real hold gate needs JavaScript, so it needs a custom component. `st.button` fires on release and cannot measure how long it was held. A CSS `:active` fill can imitate the press (pure CSS, allowed by D-027), but the click still fires on any short tap, so it is decoration, not a gate. A one-way `st.components.v1.html` iframe can animate but cannot send the run back to Python; a bidirectional `declare_component` can, and that is exactly what D-027 forbids without Elzhan's or Sanzhar's approval. The rest of D's motion degrades cleanly: the ticket and the stamp are kit HTML with a CSS keyframe that runs when Streamlit re-renders the block, and the rolling digits become instant numbers. The reduced-motion version of D (click, instant numbers) is therefore also the D-027-safe Streamlit version.

## 5. The manager's hypothesis, checked

- **Distinct enough?** The four suggested directions are distinct in intent, but the manager's sketches show the risk is real: all four sketches are a white or black page, one centred column, the same block diagram and the same chart. Distinctness has to come from silhouette and colour field, not from fonts. The plans above give each direction its own silhouette (text column, device body, app shell, poster with ticket) and its own colour field.
- **Dark cards + one accent.** That collapse would happen between B and C. B is reinterpreted as one instrument (body, screen, faders), not a panel grid; C keeps panels but no dark-by-default and no KPI cards.
- **A stronger fourth?** Considered an engineering-drawing sheet (zone frame, title block holding the registered title). Rejected: it is paper plus vector lines and collapses into A at thumbnail size. The four suggested directions stay, with B reinterpreted.
- **Copy growing back.** Guarded by the copy deck in section 1 and by `_tools/check.py`, which measures every paragraph's line count at 1366 and 1440.

## 6. Where these differ from the manager's sketches, and why

| Axis | Manager sketches | These variants | Why |
|---|---|---|---|
| Silhouette | Same centred column in all four | Text column / device / app shell / poster | 2-second thumbnail test |
| Colour field | White or black in all four | Paper or blackboard / aluminium or graphite / grey app / yellow or blue field | Light and dark designed per world, not inverted |
| Type | Serif or sans swaps | Four type systems (Source Serif + Sans; Barlow + Martian Mono; Atkinson Next + Mono; Archivo) | Typography carries the personality |
| Loop diagram | One shared block diagram | Textbook diagram with Σ / panel signal flow with jacks / product schematic / ink drawing with annotations | The diagram belongs to its world |
| Chart | One shared chart style | Textbook plot / scope graticule / product chart with metric overlays / annotated newsroom chart | Same data, four grammars |
| Interaction | Sliders + button everywhere | Live sentence / faders + sweep / metric tabs / hold + ticket | One memorable element each |
| Wording | Long captions in places | Fixed copy deck, ≤ 2 lines per paragraph, checked | Elzhan hates filler |
| Checks | None recorded | Spacing, font-size, contrast, targets, focus, overflow, offline, wording and MOCK checks per page | 100/100 bar |

## 7. Shared engineering decisions

- **Mock plant.** `_shared/engine.js` rewrites the manager's `mock-sim-shared.js` model: first-order lag plant, PID or legacy law, actuator limit with clamp anti-windup, transport delay, sensor noise, a step disturbance at a step drawn per episode (38 to 52, so each run is visibly new), 80 steps, seeded noise. Gains are MOCK, not tuned results. Nothing reads `results/`.
- **Two controllers on screen, slot colours.** The first pick is solid, the second dashed, each with its direction's colour. A controller's own identity colour (D-025) matters once Results shows all four; that screen is a stub here.
- **Self-contained pages.** Each `index.html` is built from `src/page.html` by `_tools/build.py`: the engine is inlined and the fonts are embedded as base64. The `.woff2` files and their OFL texts stay next to the page in `fonts/`.
- **Tooling.** `_tools/shoot.py` (screenshots), `_tools/check.py` (acceptance checks), `_tools/sheets.py` (moodboards, compare pairs, COMPARISON.png). Playwright from `C:\Projects\fm-tools\venv`, one headless browser at a time, closed after each batch; every non-`file:` request is blocked and counted.

## 8. Fix round (after the critiques)

One round, applied after the four Impeccable critiques (see each `CRITIQUE.md`, column "Fix round").

- **What a run means.** All four critiques found that "Run new episode" changed almost nothing visible.
  - The engine now draws a new disturbance step per episode (38 to 52) as well as a new noise draw. It shows the episode number and announces a one-line summary to screen readers.
  - **A and C stay live** (sliders redraw at once). After a run, a thin ghost of the previous episode stays on the chart until the next change.
  - **B and D are staged.** Sliders and pickers only arm the next run, and the screen keeps the last run until the next one.
    - B's run key shows "armed" and sweeps the new traces over a ghost of the last ones.
    - D's run row says "Settings changed", and only a run rewrites the finding and prints a ticket.
    - In Streamlit this maps to `st.form` with a submit button.
- **Recovery.** Every direction has Reset (stress settings back to the defaults; the controllers stay).
  - Actuator limit is inverted, so right is harsher on all five sliders.
  - When a line leaves the plot, the note names the controller and the step, and a small triangle marks the exit.
- **Scores.** The lower value in each row or column is marked, with a hidden "(lower)" for screen readers:
  - A and B: in the line's colour at weight 600;
  - C: bold;
  - D: a highlighter on the ticket.
  - D's finding is built from all three scores. It says so when they disagree, and it says when a controller lost control.
- **Hold to run (D).** Progress is a bar along the pill's bottom edge, at least 3:1 in both themes. The run fires when the pointer is released after the bar is full, so sliding off aborts it (WCAG 2.5.2). Keyboard runs at once; with reduced motion a click runs.
- **Per direction**, see each `CRITIQUE.md`. The largest changes:
  - **A:** R-07 banner in the colophon; Run in the slider row.
  - **B:** the device is capped and centred; it fits 1366×768; reset key; setpoint in the legend.
  - **C:** strip caption with MOCK; theme switch under the navigation; Stress and Controllers headings.
  - **D:** run control at the head of the ticket column; the print animation keeps no clip.

## 9. Round 2: independent review and fix

A second pass by a reviewer who did not build round 1. The evidence is in each direction's `REVIEW-R2.md`; the "found" numbers come from `checks-r1.json` (the stricter checker run on the untouched round-1 build).

**Decisions that apply to all four**

- **One window per screen on a desktop.** At 1366×768, 1440×900 and 1920×1080 each of the two screens is exactly one window: no scroll, the banner and every working part above the fold, no empty band over 96 px. The loop and the chart take whatever height is left. Below 1200 px wide, or under 700 px high, the page scrolls as before. Reason: round 1 left large empty bands and footers that floated mid-screen or sat below the fold (R-16).
- **Larger screens get larger type, not more emptiness.** At 1800×1000 and up, type steps up one size and the columns widen.
- **Theme control.** Two named options, Light and Dark; the current one is marked and carries `aria-pressed`. Each direction draws it its own way: text buttons in the running head (A), two keys with lamps (B), a segmented control on the rail (C), a pill pair (D). Round 1 had a single button that read "Dark theme" in both themes.
- **Status line.** See section 1: a marked placeholder until Sanzhar words it.
- **Sliders.** Every handle is a real 44 × 44 px target with a smaller drawn cap; the track runs between the cap's end positions. B's fader thumbs are 44 × 44 too. Round 1 measured 18, 32 × 16, 20 and 24 px.
- **The checker got stricter, not looser.** New or tightened rules: slider thumb size and contrast measured from the painted pixels; every text block at most 2 lines at every width; MOCK on every number in every state; one window per screen; empty bands; theme control; banner made of title, subtitle and status together; colliding chart labels.

**Per direction**

- **A. Figure 1.**
  - The dark theme is a green blackboard on purpose: `#1F3B30`. Round 1's `#233029` was a grey that drifted green and read as an accident. Chalk white, chalk blue and chalk yellow stay.
  - The section itself is the page grid, so the header, the figure and the colophon share one left and one right edge.
  - The sentence with the two pickers no longer breaks to 3 lines on a phone; the table names never break mid-name.
- **B. Bench instrument.**
  - The device fills the window (round 1 left up to 367 px of bare bench under it at 1920).
  - The thick dark bezel around the light LCD was heavy. It is now a 4 px gasket in `#55575C`: enough to say "a screen set into a body", no more.
  - The lower score is shown in inverse video, which survives without colour.
  - Faders: 44 × 44 thumbs, keyboard-operable, tick marks drawn at real pixel size.
- **C. Workbench.**
  - New palette. The mint button on a near-black app was the default "AI SaaS" accent, and on the comparison sheet C's light theme sat too close to A and its dark theme too close to B.
  - Now: a wine frame (`#3A1029`: sidebar, status bar, phone tab bar) in both themes, one raspberry accent (`#B4165E` / `#FF85B8`), warm neutrals, and a plum dark (`#211820`) instead of near-black.
  - The banner is a full-width status bar at the bottom, so the inspector fits 768 px.
  - On a desktop the settings column ends level with the chart panel: the five sliders share the spare height, and Reset and Run sit on the panel's bottom edge. (Before this, about 230 px of the column were empty under the Run button at 1920.)
  - Open point: the house MOCK colour is pink (`#F0A6CA` in `tokens.css`). C's MOCK tags are ink on a neutral, not pink, so the two do not meet, but Elzhan should look at it.
- **D. Ticket.**
  - Data sits on a sheet under the chart: paper by day, deep blue by night. The claims stay on the field. This cuts the saturated yellow in the first Simulation window from 79 % to about half, and puts the lines on a calm ground.
  - No grey text on the yellow: every word on the field is ink. (The old olive grey measured 7.9:1; it passed, but it looked muddy.)
  - On a desktop the ticket sits above the run button and prints upwards, like a receipt. The sliders and the run button share the bottom band: set the stress, then run.
  - The finding always opens "In this mock episode"; the caveat, with a MOCK tag, sits directly under it.
  - The chart says which run it shows ("Episode N, as it ran.") and adds "Settings changed since." when the sliders have moved on.
  - The lower score gets a highlighter and a pen ring, so it never rests on colour alone.

