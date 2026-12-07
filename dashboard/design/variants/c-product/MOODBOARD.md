# C. Workbench: mood board

![Mood board for direction C](moodboard.png)

**Idea.** A finished product: an app shell, score tabs glued to one chart, run settings in an inspector.

## References, and the one thing taken from each

Shots are in `FusionMind-prompts/design/design-inputs/refs/shots/`.

| Reference | Shot | Taken |
|---|---|---|
| C4 Plausible (live demo) | `C4-plausible-demo.jpg` | One stats row glued to one main chart; each stat is a tab |
| C1 Linear | `C1-linear.jpg` | Neutral surfaces, one accent, tight spacing |
| C2 Vercel Geist | `C2-vercel-geist.jpg` | Token discipline, the segmented theme control, status as a pipeline |
| C3 Stripe Docs | `C3-stripe-docs.jpg` | Page header: a title plus one line |
| C5 Radix Themes | `C5-radix-themes.jpg` | Accessible controls, a radius hierarchy (12 px panels, 8 px controls), an inspector on the right |

## Palette

All colours live in the tokens block of `src/page.html`; nothing else in the page uses a raw colour.

| Token | Light: warm light app | Dark: plum dark app | Role |
|---|---|---|---|
| `--canvas` | `#F5F1F2` | `#211820` | App background |
| `--surface` | `#FFFFFF` | `#2B2029` | Panels, inspector |
| `--sunken` | `#F9F5F6` | `#251B23` | Score tabs, hover |
| `--line` | `#E6DDE1` | `#40323C` | Borders and dividers |
| `--ink` | `#1E1319` | `#F1E9ED` | Text; the dashed controller line; slider caps |
| `--slate` | `#5F525A` | `#B9A9B2` | Secondary text; the setpoint line |
| `--steel` | `#8A7D85` | `#8E7D88` | Control borders, axes, slider tracks (3:1 against the surface) |
| `--accent` / `--on-accent` | `#B4165E` / `#FFFFFF` | `#FF85B8` / `#2A0B1C` | The one accent, raspberry: the solid controller line, primary button |
| `--accent-soft` | `#F7E3EC` | `#4A2038` | Soft accent ground |
| `--rail` / `--rail-ink` / `--rail-dim` | `#3A1029` / `#FFFFFF` / `#E3CBD6` | the same | The wine app frame: sidebar, status bar, phone tab bar; its text |
| `--rail-on` / `--rail-edge` | `#651D47` / `#B08A9E` | the same | Current page on the rail; control edges on the rail |

Round 2 replaced the first palette (cool greys, a teal accent `#0B7A70` / `#4FC7B6`). Mint on a near-black app is the default "AI SaaS" look, and on the comparison sheet C sat too close to A in light and to B in dark.

## Type

- **Atkinson Hyperlegible Next** (SIL OFL 1.1, `fonts/OFL-AtkinsonHyperlegibleNext.txt`): everything that is words, 700 for titles.
- **Atkinson Hyperlegible Mono** (SIL OFL 1.1, `fonts/OFL-AtkinsonHyperlegibleMono.txt`): numbers in the score tabs, the inputs hash.
- One size scale: 12, 14, 16, 18, 20, 24, 28, 40, 56 px. Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64 px.

## The four screens

The navigation is a left sidebar at 1200 px and up, a top bar below that, and a bottom tab bar on a phone.

1. **Overview** (built): page header (the question, one line, the honesty line, the primary button), "Where the study stands" as a pipeline, the loop in a panel.
2. **Simulation** (built): "Break the controller". Score tabs (IAE, Overshoot, Saturated steps) glued to the chart, each tab drawing its own evidence; the inspector with two pickers, five sliders and "Run new episode".
3. **Results + Tamper check**: one-line stub.
4. **Method**: one-line stub.

## Rationale

1. It should feel like a tool a reviewer already knows: sidebar, one main panel, an inspector.
2. Each score is a tab that draws its own evidence on the chart, so a number always points at the curve.
3. A wine frame and one raspberry accent on warm neutral surfaces; the study status reads as a pipeline.
4. It maps almost one to one onto Streamlit: sidebar, tabs, selectbox, slider, one chart.
5. Its risk is blandness, so the evidence tabs carry the personality.
