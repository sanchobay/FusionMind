# B. Bench instrument: mood board

![Mood board for direction B](moodboard.png)

**Idea.** One lab instrument on a bench: a device body, a scope screen and a bank of five vertical faders.

## References, and the one thing taken from each

Shots are in `FusionMind-prompts/design/design-inputs/refs/shots/`.

| Reference | Shot | Taken |
|---|---|---|
| B3 Teenage Engineering | `B3-teenage-engineering.jpg` | Industrial precision: few colours, lowercase legends, exact alignment |
| B7 Open MCT | `B7-openmct-ui.jpg` | Time on x, telemetry readouts right next to the plot |
| B4 Windy | `B4-windy.jpg` | An instrument surface that stays readable without glow |
| B2 Grafana | `B2-grafana-play.jpg` | A source tag on every panel (here: the MOCK tag on the screen and the fader bank) |
| B5 NASA DSN Now | `B5-nasa-dsn-now.jpg` | Plain wording for status (the lamps: "merged", "pending", "not run") |
| B6 ESA Operations | `B6-esa-operations.jpg` | Sober control-room order: one screen, one control column |

The antenna (B5), the Earth screens (B6) and the camera tile (B7) belong to those sites; only the listed feature is taken. The dashboard shows no vehicles, planets or hardware photos (R-09).

## Palette

All colours live in the tokens block of `src/page.html`; nothing else in the page uses a raw colour.

| Token | Light: aluminium body, reflective LCD | Dark: graphite body, black screen | Role |
|---|---|---|---|
| `--bench` | `#ABABA5` | `#1C1D20` | Surface around the device |
| `--body` | `#D9D9D5` | `#2B2C30` | Device body |
| `--edge` | `#A3A4A0` | `#4A4C52` | Body edge, dividers, key edges |
| `--key` / `--key-down` | `#E6E6E2` / `#C9C9C4` | `#36373C` / `#232428` | Key caps; pressed key and current mode |
| `--bezel` | `#55575C` | `#404247` | Screen gasket: a 4 px edge around the screen (round 2; was a thick `#3A3B3F` bezel) |
| `--ink` / `--ink-2` | `#1C1D20` / `#4A4C52` | `#E8E6E1` / `#A7A9AE` | Text on the body |
| `--lcd` | `#C3CAB5` | `#0F1110` | Screen |
| `--lcd-ink` / `--lcd-dim` | `#15180F` / `#4A5040` | `#E8E6E1` / `#8E958F` | Text on the screen; setpoint and scale |
| `--lcd-grat` | `#A3AC95` | `#2A302C` | Graticule |
| `--ch-a` | `#15180F` | `#F2C744` | Channel A trace (solid) |
| `--ch-b` | `#1E3F9A` | `#56C2E6` | Channel B trace (dashed) |
| `--panel-a` / `--panel-b` | `#1C1D20` / `#1E3F9A` | `#F2C744` / `#56C2E6` | Channel keys printed on the body |
| `--run` / `--run-edge` / `--on-run` | `#F05A0A` / `#B54000` / `#1C1D20` | `#FF6B1F` / `#FF6B1F` / `#1C1D20` | The run key, the one loud colour |
| `--focus` | `#1E3F9A` | `#56C2E6` | Focus ring |

## Type

- **Barlow** 400/500/600 (SIL OFL 1.1, `fonts/OFL-Barlow.txt`): the screen headline, keys, legends (lowercase), body text.
- **Martian Mono** at 75 to 87.5 % width (SIL OFL 1.1, `fonts/OFL-MartianMono.txt`): readouts, fader values, the inputs hash.
- One size scale: 12, 14, 16, 18, 20, 24, 28, 40, 56 px. Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64 px.

## The four screens

The navigation is a row of mode keys on the device top bar; the current mode is the pressed key.

1. **Overview** (built): the question on the screen, the study lamps beside it, the loop printed on the panel, one orange key ("Try to break the controller").
2. **Simulation** (built): "Break the controller". The scope screen (two channels, graticule, readouts, inputs hash), channel pickers, the fader bank, the orange run key.
3. **Results + Tamper check**: one-line stub.
4. **Method**: one-line stub.

## Rationale

1. The simulation is a measurement, so the page is one bench instrument: body, screen, fader bank.
2. The scope screen is the memorable element: graticule, channel readouts, one sweep when you press run.
3. Few colours: a grey body, one orange run key, two channels that also differ by dash.
4. Lowercase legends and exact alignment from industrial design keep it precise, not science fiction.
5. Light is an aluminium body with a reflective LCD; dark is graphite with a black screen and no glow.
