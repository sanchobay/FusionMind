# Review, round 2: B. Bench instrument (`b-instrument`)

Second review, 2026-12-06, by a reviewer who did not build round 1 (Claude Fable 5.2). The bar is the acceptance list in `BRIEF.md`. Nothing was lowered to pass.

**Result: 13 of 13 acceptance items pass. 100/100 on the acceptance list.** Three things outside the list are still open; they are at the end.

## How it was checked

- **Before.** The round-1 build was re-shot and measured with a stricter `_tools/check.py`. That result is kept as [`checks-r1.json`](checks-r1.json): 27 of 37 checks passed. It is the "found" column below.
- **After.** [`checks.json`](checks.json): 37 of 37 checks pass, over 52 page states (two screens, five widths, two themes, plus the run states).
- **Detector.** Impeccable `detect`: the static scan and 8 rendered views (1440, 1366 and 390 px, both themes) all return `[]`. It ran on this machine only: no update, no telemetry, nothing saved outside this folder.
- **By eye.** Every shot in [`shots/`](shots/) (full page) and [`shots/fold/`](shots/fold/) (first window only). Names: `<screen>-<width>-<theme>.png`.
- The round-1 screenshots were replaced by the new ones, so the "found" evidence is a measured value, not a picture.

## Acceptance list

| # | Item | Found in round 1 | Now | Evidence |
|---|---|---|---|---|
| 1 | Thumbnails tell the directions apart in 2 s | Pass | **Pass** | [`../COMPARISON.png`](../COMPARISON.png), row B. Pair notes below. |
| 2 | No paragraph over 2 lines; no button without a job | **Fail.** 3 lines at 390 px: the Method stub and the "lower is better" corner of the score table. The theme key's job could not be proven: it read "Dark theme" in both themes | **Pass** | 0 text blocks over 2 lines in 52 states. 12 jobs proven (4 mode keys, call to action, 2 theme keys, 2 pickers, fader, run, reset). `shots/simulation-390-light.png` |
| 3 | Light and dark both designed | Pass | **Pass** | Light: aluminium body, reflective LCD `#C3CAB5`, ink traces. Dark: graphite body, black glass `#0F1110`, yellow and cyan traces. `shots/fold/simulation-1440-dark.png` |
| 4 | Contrast: 4.5:1 body, 3:1 large text and chart lines | Text passed (lowest 4.95:1). **Fail** on the picker edges: 1.77:1 in light, 1.63:1 in dark (a field edge needs 3:1) | **Pass** | Lowest text 4.95:1 ("setpoint", `simulation-390-light`). Lowest trace 4.95:1. Picker edges now pass the 3:1 check. |
| 5 | Targets 44 px; visible focus; keyboard works | **Fail.** Fader thumbs 32 × 16 px | **Pass** | Thumbs 44 × 44 px (the 32 × 16 cap is drawn inside; 11.18:1; slot 5.93:1). Arrow keys move every fader at 1440, 1366 and 390 px. Smallest target 115 × 44 px. Focus ring passes in both themes. |
| 6 | Reduced motion respected | Pass | **Pass** | Run is a click; 0 running animations (no sweep). |
| 7 | Spacing scale; font sizes from one scale | Pass | **Pass** | 0 off-scale values (at least 483 spacing values per state). |
| 8 | No raw hex outside the tokens block | Pass | **Pass** | 0. |
| 9 | No horizontal scroll at five widths; nothing clipped; chart readable at 390 | Pass | **Pass** | Scope at 390: 316 × 200 px, smallest type 14 px, traces 2.5 px, 7 labels. `shots/simulation-390-light.png` |
| 10 | Zero network requests | Pass | **Pass** | 0 requests. |
| 11 | OFL fonts with licence files | Pass | **Pass** | Barlow, Martian Mono; `fonts/OFL-Barlow.txt`, `fonts/OFL-MartianMono.txt`. No icon font. |
| 12 | Wording R-07 to R-14, MOCK on every number | **Fail.** "first" in the off-screen note; "not yet implemented" on the nameplate. MOCK labels were complete | **Pass** | The note says "earlier". 0 wording violations. Every number sits in a block with a visible MOCK label, in all 52 states. Title, subtitle and status sit together on the nameplate on all four screens. Status: "tuning methods implemented; not yet evaluated on held-out data [wording pending Sanzhar]". |
| 13 | No console errors; detector clean | **Fail.** 25 console errors: a negative rectangle width during the sweep at 1024 px | **Pass** | 0 errors. Detector `[]` (after one round-2 fix, defect 11). |

## Manager notes

| Note | Found | Now |
|---|---|---|
| Theme button label | True: one key that read "Dark theme" in both themes | Two keys, "light" and "dark". The lamp of the current one is lit, and it carries `aria-pressed`. `shots/fold/simulation-1366-light.png` |
| Footer wording | True | Placeholder wording with a visible "[wording pending Sanzhar]" mark. |
| Empty lower band on the Overview | 187 px of bare bench under the device at 1440, 367 px at 1920; on Simulation 113 and 293 px | The device fills the window. Under the nameplate: 21 px at 1366, 33 px at 1440 and 1920. The loop and the scope take the spare height. `shots/fold/overview-1440-light.png` |
| Faders: thumb at least 44 px, keyboard-operable | 32 × 16 px; the keys worked | 44 × 44 px, measured from the browser's own thumb box. Arrow keys move every fader. |
| The thick dark bezel around the light panel reads heavy | True: a thick `#3A3B3F` frame | Softened to a 4 px gasket in `#55575C`. It still says "a screen set into a body", which is the reason to keep any edge at all. |

## Defects, ranked by how much a judge at the booth would notice

1. **A third of the screen was bare bench** under the device on a large monitor. Fixed: the device fills the window.
2. **The theme key was ambiguous.** Fixed: two keys with lamps.
3. **The nameplate said tuning is not there, next to Grid search and CEM.** Fixed with a marked placeholder.
4. **The bezel was heavy.** Fixed: a thin gasket.
5. **Fader thumbs were 32 × 16 px.** Fixed: 44 × 44 px, same drawn cap.
6. **25 console errors** when the sweep ran at 1024 px. Fixed: the sweep fraction is clamped.
7. **Picker edges were nearly invisible** (1.63:1 to 1.77:1). Fixed.
8. **The lower score was marked by colour and weight only.** Fixed: inverse video, which needs no colour.
9. **Text ran to 3 lines on a phone** in two places. Fixed.
10. **"first" in the off-screen note** (wording rule). Fixed: "earlier".
11. **Detector, round 2:** grey text on a coloured ground. The inverse-video score on channel B was LCD grey on blue. Fixed: inverse video now uses the screen's own ink for both channels.

**AI-made tells, by eye:** no glow, no neon on black, no glass, no card grid. The dark edition is graphite hardware, not a near-black console.

**Filler copy:** none found. No copy was added; one caption was shortened.

## Thumbnail pairs

- **B and A:** distinct. A device body with a screen; a white page with a text column.
- **B and C:** distinct now. B dark is neutral graphite; C dark is plum with a wine frame.
- **B and D:** distinct. Grey hardware against a yellow or deep-blue poster.

## Still open (outside the acceptance list)

1. **Status-line wording** is a placeholder until Sanzhar words it.
2. **R-05:** readouts are set in Martian Mono, not JetBrains Mono.
3. **"Your gains" has nothing to set.** This is shared by all four.

The Streamlit notes in [`REVIEW.md`](REVIEW.md) still stand: vertical faders need custom CSS or a component. Where `REVIEW.md`, `CRITIQUE.md` or `AUDIT.md` disagree with this file, this file is current.
