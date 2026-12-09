# Review, round 2: C. Workbench (`c-product`)

Second review, 2026-12-06, by a reviewer who did not build round 1 (Claude Fable 5.2). The bar is the acceptance list in `BRIEF.md`. Nothing was lowered to pass.

**Result: 13 of 13 acceptance items pass. 100/100 on the acceptance list.** Four things outside the list are still open; they are at the end.

## How it was checked

- **Before.** The round-1 build was re-shot and measured with a stricter `_tools/check.py`. That result is kept as [`checks-r1.json`](checks-r1.json): 30 of 37 checks passed. It is the "found" column below.
- **After.** [`checks.json`](checks.json): 37 of 37 checks pass, over 44 page states (two screens, five widths, two themes, plus the run states).
- **Detector.** Impeccable `detect`: the static scan and 9 rendered views (1920, 1440, 1366 and 390 px, both themes) all return `[]`. It ran on this machine only: no update, no telemetry, nothing saved outside this folder.
- **By eye.** Every shot in [`shots/`](shots/) (full page) and [`shots/fold/`](shots/fold/) (first window only). Names: `<screen>-<width>-<theme>.png`.
- The round-1 screenshots were replaced by the new ones, so the "found" evidence is a measured value, not a picture.

## Acceptance list

| # | Item | Found in round 1 | Now | Evidence |
|---|---|---|---|---|
| 1 | Thumbnails tell the directions apart in 2 s | Weak. Light C sat close to A (a white page with dark text). Dark C sat close to dark B (near-black with one accent) | **Pass** | [`../COMPARISON.png`](../COMPARISON.png), row C: a wine frame and a raspberry accent in both themes. Pair notes below. |
| 2 | No paragraph over 2 lines; no button without a job | **Fail.** The registered title ran to 3 lines at 390 px. Every button had a job | **Pass** | 0 text blocks over 2 lines in 44 states. 15 jobs proven (4 nav links, call to action, 2 theme options, 2 pickers, 3 score tabs, slider, run, reset). `shots/simulation-390-light.png` |
| 3 | Light and dark both designed | Pass, but dark was the stock dark app | **Pass** | Light: rose-grey canvas `#F5F1F2`, white panels, raspberry `#B4165E` with white text. Dark: plum canvas `#211820`, pink `#FF85B8` with dark text. The wine frame stays in both. `shots/fold/simulation-1440-dark.png` |
| 4 | Contrast: 4.5:1 body, 3:1 large text and chart lines | Text passed (lowest 5.21:1). Lowest line 3.37:1. **Fail** on the slider handle: its fill was 1.00:1 against the panel, only the outline showed | **Pass** | Lowest text 6.53:1 ("Run new episode", `simulation-390-light`). Lowest line 3.92:1 (the outline of a loop block, `overview-1440-light`). Handle 13.14:1, track 3.92:1. |
| 5 | Targets 44 px; visible focus; keyboard works | **Fail.** Slider handles 20 × 20 px | **Pass** | Handles 44 × 44 px (20 px solid knob; arrow keys move every slider). Smallest target 232 × 44 px ("Overview"). Keyboard flow and focus ring pass at 1440 and 390 px, both themes. |
| 6 | Reduced motion respected | Pass | **Pass** | Run is a click; 0 running animations. |
| 7 | Spacing scale; font sizes from one scale | Pass | **Pass** | 0 off-scale values (at least 452 spacing values per state). |
| 8 | No raw hex outside the tokens block | Pass | **Pass** | 0. |
| 9 | No horizontal scroll at five widths; nothing clipped; chart readable at 390 | Pass | **Pass** | Chart at 390: 332 × 220 px, smallest type 14 px, lines 2 px, 11 labels. `shots/simulation-390-light.png` |
| 10 | Zero network requests | Pass | **Pass** | 0 requests. |
| 11 | OFL fonts with licence files | Pass | **Pass** | Atkinson Hyperlegible Next and Mono; `fonts/OFL-AtkinsonHyperlegibleNext.txt`, `fonts/OFL-AtkinsonHyperlegibleMono.txt`. No icon font. |
| 12 | Wording R-07 to R-14, MOCK on every number | **Fail.** "first" in the off-chart note; "not yet implemented" in the status line. MOCK labels were complete | **Pass** | The note says "earlier". 0 wording violations. Every number sits in a block with a visible MOCK label, in all 44 states. Title, subtitle and status sit together on all four screens. Status: "tuning methods implemented; not yet evaluated on held-out data [wording pending Sanzhar]". |
| 13 | No console errors; detector clean | Pass | **Pass** | 0 errors. Detector `[]` (after one round-2 fix, defect 8). |

## Manager notes

| Note | Found | Now |
|---|---|---|
| Footer wording | True | Placeholder wording with a visible "[wording pending Sanzhar]" mark. |
| Theme control | Already a Light and Dark pair with the current one filled | Kept. It passed the new check unchanged. |
| Simulation, dark: half the page is empty below the chart | At 1920×1080: 238 px of empty panel under the chart. On the Overview: 327 px at 1920, 147 px at 1440. At 1366×768 the opposite: the page was 857 to 909 px tall and scrolled | Each screen is exactly one window at 1366×768, 1440×900 and 1920×1080. The chart and the loop take the spare height. Largest empty band 75 px (limit 96). `shots/fold/simulation-1920-dark.png` |
| The mint button on dark is close to the generic "AI SaaS" accent | True by eye. The detector has no rule for a hue, so it stayed silent | Mint and teal are gone. Raspberry `#B4165E` in light, pink `#FF85B8` in dark, a wine frame `#3A1029`, a plum dark ground. Flat colour, no gradient, no glow. |

## Defects, ranked by how much a judge at the booth would notice

1. **The screens did not fit.** On a laptop the Overview was 857 px tall in a 768 px window and the banner was below the fold (752 to 857 px). On a large monitor a third of the Overview was empty. Fixed: one window per screen.
2. **Dark C looked like every generated dashboard:** near-black, one mint accent. It was also the pair closest to dark B. Fixed: its own palette and frame.
3. **The status line said tuning is not there, next to Grid search and CEM.** Fixed with a marked placeholder.
4. **Slider handles were 20 px and hard to see:** they were filled with the panel's own colour, so only a thin outline showed. Fixed: 44 px handles with a solid knob in the text colour.
5. **By eye, round 2: the settings column stopped short.** At 1920 px about 230 px of the column were empty under the Run button (about 120 px at 1440). Fixed: the five sliders share the spare height; Reset and Run sit level with the chart panel's bottom edge.
6. **The registered title ran to 3 lines on a phone.** Fixed.
7. **"first" in the off-chart note** (wording rule). Fixed: "earlier".
8. **Detector, round 2:** cramped padding, six times, on the small "lower" mark (it was a CSS border triangle). Fixed: the mark is a drawn triangle.

**AI-made tells, by eye:** C is the direction nearest to the stock app kit, so it was held to that list. No gradient, no glass, no glow, no grid of equal cards, no eyebrow labels. One chart panel with its score tabs attached, one settings column, one accent.

**Filler copy:** none found. The two short lines in the chart panel each do a job: one says how to use the tabs, one says what the shading is.

## Thumbnail pairs

- **C and A:** distinct now. A wine frame and panels; A is a bare page with a text column.
- **C and B:** distinct now. Plum and raspberry with a side rail; B is neutral grey hardware with a screen and faders.
- **C and D:** distinct. Three quiet columns; D is one flat field of colour.

## Still open (outside the acceptance list)

1. **Status-line wording** is a placeholder until Sanzhar words it.
2. **The new accent sits near the pink the existing mockup uses for MOCK** (`#F0A6CA`). C's own MOCK tags are neutral, so the two never meet here. If the app keeps pink for MOCK, look at the accent again.
3. **R-05:** numbers are set in Atkinson Hyperlegible Mono, not JetBrains Mono.
4. **"Your gains" has nothing to set.** This is shared by all four.

The Streamlit notes in [`REVIEW.md`](REVIEW.md) still stand. Where `REVIEW.md`, `CRITIQUE.md` or `AUDIT.md` disagree with this file, this file is current.
