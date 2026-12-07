# D. Ticket: mood board

![Mood board for direction D](moodboard.png)

**Idea.** A data-journalism poster: a bright field, a headline that states the finding, hold to run, a printed ticket.

## References, and the one thing taken from each

Shots are in `FusionMind-prompts/design/design-inputs/refs/shots/`.

| Reference | Shot | Taken |
|---|---|---|
| D1 The Pudding | `D1-pudding.jpg` | A saturated colour field; the reader does something, then reads the result |
| M1 dqnamo Kitchen | `M1-dqnamo-kitchen.jpg` | Hold to confirm, rolling digits, a printed ticket with a stamp, a tactile press |
| D7 FlowingData | `D7-flowingdata.jpg` | The headline states the finding ("In this mock episode, … scored lower on all three.") |
| D4 Datawrapper River | `D4-datawrapper-river.jpg` | Annotations with leader lines ("overshoot", "disturbance hits") |
| D2 FT Visual Vocabulary | `D2-ft-visual-vocabulary.jpg` | Direct labels at the line ends instead of a legend |
| M2 60fps.design | `M2-60fps-design.jpg` | Short ease-out, 1 to 2 px press travel, nothing moves on its own |

## Palette

All colours live in the tokens block of `src/page.html`; nothing else in the page uses a raw colour. The ticket stays paper in both themes. The chart sits on a sheet: paper by day, deep blue by night (round 2).

| Token | Light: yellow field | Dark: deep blue field | Role |
|---|---|---|---|
| `--field` | `#FFD234` | `#12204A` | Page field |
| `--ink` | `#000000` | `#FFF6DC` | Every word and line on the field (no grey on the yellow) |
| `--sheet` / `--sheet-ink` / `--sheet-ink-2` | `#FFFCF2` / `#000000` / `#4A4535` | `#0A1330` / `#FFF6DC` / `#C5CCE0` | The sheet under the chart; its text; axis titles and the setpoint line |
| `--sheet-a` | `#000000` | `#FFD234` | First controller (solid) |
| `--sheet-b` | `#1D3FC4` | `#9DB8FF` | Second controller (dashed) |
| `--paper` / `--paper-ink` / `--paper-ink-2` | `#FFFCF2` / `#000000` / `#4A4535` | `#F6F0E1` / `#000000` / `#4A4535` | The tickets |
| `--perf` | `#B9B2A0` | `#A79F8A` | Ticket rules and the perforation |
| `--stamp` | `#C8211B` | `#C8211B` | The MOCK stamp |
| `--pill` / `--on-pill` / `--pill-fill` | `#000000` / `#FFD234` / `#FFD234` | `#FFD234` / `#000000` / `#000000` | Buttons and the hold-progress bar |
| `--paper-b` | `#1D3FC4` | `#1D3FC4` | Dashed-line key on the paper ticket |
| `--hi` | `#FFD234` | `#FFD234` | Highlighter on the lower score (always with an ink pen ring) |
| `--shadow` / `--shadow-soft` | `#0000002E` / `#0000001F` | `#00000059` / `#00000040` | The ticket's lift off the field |
| `--focus` | `#000000` | `#FFD234` | Focus ring |

## Type

- **Archivo** variable, weight 100 to 900 and width 62 to 125 % (SIL OFL 1.1, `fonts/OFL-Archivo.txt`): 800 for headlines, 400 for body, 600 at 87.5 % width on the tickets.
- One size scale: 12, 14, 16, 18, 20, 24, 28, 40, 56 px. Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64 px.

## The four screens

The navigation is a row of pills on the field; the current page is the filled pill.

1. **Overview** (built): the question as a poster headline, one line, the honesty line, one pill ("Try to break the controller"); the status ticket ("Where it stands", with the held-out evaluation on the stub); the loop with plain-word notes.
2. **Simulation** (built): "Break the controller". The finding sentence with its caveat and a MOCK tag; the chart on a sheet, with the two pickers as its key, direct labels and annotations; five sliders with big values; the printed episode ticket with the MOCK stamp and the inputs hash; "Hold to run a new episode" under the ticket.
3. **Results + Tamper check**: one-line stub.
4. **Method**: one-line stub.

## Rationale

1. A newcomer's question deserves a poster, not a console: a bright field and a headline that states the finding.
2. You do something (hold to run), then read the result on a printed ticket with a MOCK stamp.
3. Holding makes each episode deliberate; with reduced motion it is a plain click.
4. The chart sits on a sheet with direct labels and leader-line notes; the field is left for the claims.
5. Dark keeps the ticket as paper on a deep blue field, so the object stays the same.
