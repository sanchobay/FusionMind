# Review: D. Ticket (`d-explainer`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

A data-journalism poster: a bright yellow field (deep blue in dark), a heavy headline that states this episode's finding, hold to run, and a printed paper ticket with a MOCK stamp.

Files:
- [`index.html`](index.html);
- [`MOODBOARD.md`](MOODBOARD.md) and [`moodboard.png`](moodboard.png);
- [`CRITIQUE.md`](CRITIQUE.md) (48 findings, with the fix-round outcome of each);
- [`AUDIT.md`](AUDIT.md) (17/20);
- [`shots/`](shots/);
- [`compare/`](compare/);
- [`checks.json`](checks.json).

## Self-score: 97/100 against the acceptance list

Measured against the brief's acceptance list only. The critique (23/40 before the fix round) and the audit (17/20) are separate; their open items are in the discrepancy list.

| Acceptance item | Weight | Score | Evidence |
|---|---|---|---|
| Thumbnails tell the directions apart in 2 s | 10 | 10 | `COMPARISON.png`: the only saturated field (yellow, or deep blue in dark) with a white ticket. |
| Minimal copy; no paragraph over 2 lines; no idle button | 8 | 7 | At 1024 and wider every paragraph is at most 2 lines (checked), including the generated finding. Every button has a job: hold to run, reset, theme, CTA. At 390 the registered title in the colophon runs 3 lines (fixed wording). |
| Light and dark both designed | 8 | 8 | Yellow and deep-blue fields; the ticket stays paper in both, with a paper-safe key colour. |
| Contrast ≥4.5 body, ≥3 large text and chart lines | 8 | 8 | Checked in both themes, all widths. The hold-progress bar is at least 3:1 against the pill. |
| Targets ≥44 px, visible focus, keyboard works | 8 | 8 | Enter or Space runs at once. The hold tests pass: a short press does nothing, a long press runs. |
| Reduced motion respected | 5 | 5 | The hold becomes a click; no roll, print or stamp (checked). |
| Spacing 4–64 scale; font sizes from one scale | 6 | 6 | Checked. |
| No raw hex outside the tokens block | 4 | 4 | Checked. |
| No horizontal scroll; nothing clipped; charts readable at 390 | 8 | 7 | All pass. −1: at 1366×768 the Overview loop starts below the fold and the fold cuts the Simulation slider row (labels above, handles below), and below 600 px the chart drops its end labels (the pickers carry the line samples). |
| Zero network requests | 4 | 4 | 0. |
| OFL/MIT fonts with licence files | 4 | 4 | Archivo (OFL), with its licence in `fonts/`. |
| Wording R-07..R-14 | 10 | 10 | The colophon holds title, subtitle and status together on every page. The finding always begins "In this mock episode". All other wording rules checked. |
| No console errors; detector clean | 5 | 5 | 0 errors. CLI `[]`. After the dark secondary ink was retuned, all four rendered scans are `[]`. |
| Content complete | 12 | 11 | All built. −1: "Your gains" has nothing to set (shared). |
| **Total** | **100** | **97** | |

## Side by side with two references

### D1 The Pudding

[`compare/D1-pudding.png`](compare/D1-pudding.png), against Overview, light, 1440.

**Taken:** a saturated colour field: do something, then read the result.

**Matches:**
- A full-bleed field.
- A heavy headline.
- One pill call to action.
- The loop drawn in ink on the field, with short notes.

**Differs:**
- The Pudding fronts illustrated story cards. D has no imagery (R-09), so type and field carry the page.
- The Pudding changes field colour per story. D keeps one field per theme.

### M1 dqnamo Kitchen

[`compare/M1-dqnamo-kitchen.png`](compare/M1-dqnamo-kitchen.png), against Simulation, light, 1440.

**Taken:** hold to confirm, rolling digits, ticket and stamp.

**Matches:**
- The hold pill with a progress bar.
- Digits that roll into their new values on a run.
- A paper ticket with a perforated stub and a stamped MOCK.

**Differs:**
- The reference shows one object on white. D puts the interaction on a working bench with a chart and five sliders, so the ticket competes with the chart for attention.
- D's run fires on release after the bar fills, so sliding off aborts it (WCAG 2.5.2).

## Discrepancies

1. **Hold-to-run needs a custom Streamlit component** (CRITIQUE F3). D-027 forbids that without Elzhan's or Sanzhar's approval. The click version (the reduced-motion behaviour) is the shippable one.
2. **Each run overwrites the one episode ticket**, so there is no history to compare (F20).
3. **At 1366×768 the Overview loop starts below the fold (F16), and the fold cuts the Simulation slider row** (labels above it, handles below it).
4. **R-16: the full banner (the colophon) is not above the fold** on the Overview at 1366×768. The status ticket above the fold carries only the title. Open question for Elzhan.
5. **R-05: numbers are set in Archivo, not JetBrains Mono.** Open question for Elzhan.
6. **"Your gains" has nothing to set** (shared).
7. **The colophon status line contradicts the pickers** (D-017 constant, GAP-7).
8. **IAE is not glossed on the ticket** (F15).
9. **Below 600 px the chart drops its end labels**; the pickers carry the line samples (F24).
10. **Loop notes:** the noise leader crosses its label (F27), and the notes are dropped at 390 (F28).
11. **Five sliders are not grouped, and the slider tracks are fiddly at 4–6 px per step** (F39, F40).
12. **Picker labels say "Solid line" and "Dashed line", not "controller"** (F41).
13. **Against D1:** without imagery the poster relies on type and field alone.
14. **Against M1:** on a full bench the ticket competes with the chart.

## How buildable it is in Streamlit

**What ports cleanly:**
- **The field, the type and the headline:** theme settings plus a bundled Archivo, and an `st.markdown` heading.
- **The finding sentence:** Python built from the same three scores.
- **Pickers and sliders:** `st.selectbox` and `st.slider` in `st.columns(5)`, with CSS for the pill shape and the large values. The CSS needs re-checking on Streamlit upgrades.
- **The chart:** Altair with direct end labels and two annotation layers.
- **The staged runs:** `st.form` with a submit button. "Settings changed" cannot be live inside a form (no callback before submit), so it becomes a static hint.
- **The ticket:** an HTML block with a CSS keyframe that plays on re-render (pure CSS, allowed). The rolling digits become instant numbers.

**What does not port:** hold-to-run. A real hold gate needs JavaScript that sends the run back to Python, which is a bidirectional custom component, and D-027 forbids that without approval. Without it, D ships the click version.

Effort: medium, plus one approval question.
