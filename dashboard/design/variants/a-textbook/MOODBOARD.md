# A. Figure 1: mood board

![Mood board for direction A](moodboard.png)

**Idea.** A calm textbook page you can play with: one text column, numbered figures, controls inside the sentence.

## References, and the one thing taken from each

Shots are in `FusionMind-prompts/design/design-inputs/refs/shots/`.

| Reference | Shot | Taken |
|---|---|---|
| A1 Distill, *Why Momentum Really Works* | `A1-distill-momentum.jpg` | Sliders directly under the figure they change; numbered figures |
| A7 Bret Victor, *Up and Down the Ladder of Abstraction* | `A7-bret-victor-ladder.jpg` | Controls inside the sentence: "Compare [Legacy FFP] with [Your gains]" |
| A2 Bartosz Ciechanowski, *GPS* | `A2-ciechanowski-gps.jpg` | One idea per figure; words coloured like the line they name |
| A5 Observable Plot | `A5-observable-plot.jpg` | Thin axes, direct labels at the line ends |
| A6 Our World in Data grapher | `A6-owid-grapher.jpg` | A plain line under every figure saying what it shows |
| A8 Stripe Press | `A8-stripe-press.jpg` | Book-grade type on screen: serif body, running head, colophon |

The car in the A7 shot is that essay's own subject; only the sentence-controls pattern is taken. The dashboard shows no vehicles (R-09).

## Palette

All colours live in the tokens block of `src/page.html`; nothing else in the page uses a raw colour.

| Token | Light: textbook page | Dark: lecture-hall blackboard | Role |
|---|---|---|---|
| `--paper` | `#FBFBF9` | `#1F3B30` | Page; in dark a green blackboard, chosen on purpose (round 2) |
| `--ink` | `#1A1F2B` | `#ECEAE3` | Text, loop diagram, primary button |
| `--ink-2` | `#4B5263` | `#B4BBB2` | Secondary text, axes, setpoint line |
| `--rule` | `#C9CDD6` | `#55705F` | Hairlines, event marks |
| `--blue` | `#1F5FAD` | `#9CC3F0` | First controller (solid line and its picker), focus ring |
| `--ochre` | `#9A5A00` | `#EBC86E` | Second controller (dashed line and its picker) |
| `--sel` | `#D3E0F2` | `#2F5F7A` | Text selection |
| `--on-ink` | `#FBFBF9` | `#1F3B30` | Text on ink buttons |

## Type

- **Source Serif 4** (SIL OFL 1.1, `fonts/OFL-SourceSerif4.txt`): headlines at 56/40 px weight 600, body at 18 px with 1.6 leading, italic for the running head and captions.
- **Source Sans 3** (SIL OFL 1.1, `fonts/OFL-SourceSans3.txt`): controls, navigation, table heads, slider values.
- One size scale for both: 12, 14, 16, 18, 20, 24, 28, 40, 56 px. Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64 px.

## The four screens

The navigation is a table of contents under the running head.

1. **Overview** (built): the question, Figure 1 (the loop), where the study stands, one action ("Try to break the controller").
2. **Simulation** (built): "Break the controller". The sentence with two pickers, Figure 2 (the response) with five stress sliders under it, Table 2 (scores) in the margin, the identical-inputs note.
3. **Results + Tamper check**: one-line stub.
4. **Method**: one-line stub.

## Rationale

1. The audience reads before it plays, so the page is a textbook page: one column, numbered figures, captions.
2. The sentence is the legend: the names in "Compare … with …" are the pickers, drawn in their line's colour and dash.
3. Sliders sit directly under the figure they change, so cause and effect share one glance.
4. Serif text and thin axes say "a study", not "a product": nothing pretends to be live telemetry.
5. Dark is a green lecture-hall blackboard with chalk-coloured lines, not an inverted white page.
