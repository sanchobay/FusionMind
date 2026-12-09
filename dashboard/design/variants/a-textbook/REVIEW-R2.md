# Review, round 2: A. Figure 1 (`a-textbook`)

Second review, 2026-12-06, by a reviewer who did not build round 1 (Claude Fable 5.2). The bar is the acceptance list in `BRIEF.md`. Nothing was lowered to pass.

**Result: 13 of 13 acceptance items pass. 100/100 on the acceptance list.** Three things outside the list are still open; they are at the end.

## How it was checked

- **Before.** The round-1 build was re-shot and measured with a stricter `_tools/check.py`. That result is kept as [`checks-r1.json`](checks-r1.json): 28 of 37 checks passed. It is the "found" column below.
- **After.** [`checks.json`](checks.json): 37 of 37 checks pass, over 44 page states (two screens, five widths, two themes, plus the run states).
- **Detector.** Impeccable `detect`: the static scan and 8 rendered views (1440, 1366 and 390 px, both themes) all return `[]`. It ran on this machine only: no update, no telemetry, nothing saved outside this folder.
- **By eye.** Every shot in [`shots/`](shots/) (full page) and [`shots/fold/`](shots/fold/) (first window only). Names: `<screen>-<width>-<theme>.png`.
- The round-1 screenshots were replaced by the new ones, so the "found" evidence is a measured value, not a picture.

## Acceptance list

| # | Item | Found in round 1 | Now | Evidence |
|---|---|---|---|---|
| 1 | Thumbnails tell the directions apart in 2 s | Pass, but the dark ground was a grey that drifted green | **Pass** | [`../COMPARISON.png`](../COMPARISON.png), row A. Pair notes below. |
| 2 | No paragraph over 2 lines; no button without a job | **Fail.** 3 lines: the registered title and the picker sentence at 390 px; the table names at every width. The theme button's job could not be proven: it read "Dark theme" in both themes | **Pass** | 0 text blocks over 2 lines in 44 states. 12 jobs proven (4 nav links, call to action, 2 theme options, 2 pickers, slider, run, reset). `shots/simulation-390-light.png` |
| 3 | Light and dark both designed | Pass with a caveat: dark ground `#233029` | **Pass** | Light: white page, print blue and ochre. Dark: green blackboard `#1F3B30`, chalk blue `#9CC3F0`, chalk yellow `#EBC86E`. `shots/fold/simulation-1440-dark.png` |
| 4 | Contrast: 4.5:1 body, 3:1 large text and chart lines | Pass, lowest 5.28:1 | **Pass** | Lowest text 5.28:1 (the "Grid search" end label, `simulation-1440-light`). Lowest chart line 5.28:1. |
| 5 | Targets 44 px; visible focus; keyboard works | **Fail.** Slider handles 18 × 18 px | **Pass** | Handles 44 × 44 px (20 px cap, 10.1:1; track 6.19:1). Smallest target 79 × 44 px ("Overview"). Keyboard flow and focus ring pass at 1440 and 390 px, both themes. |
| 6 | Reduced motion respected | Pass | **Pass** | Run is a click; 0 running animations. |
| 7 | Spacing scale; font sizes from one scale | Pass | **Pass** | 0 off-scale values (at least 471 spacing values per state). |
| 8 | No raw hex outside the tokens block | Pass | **Pass** | 0. |
| 9 | No horizontal scroll at five widths; nothing clipped; chart readable at 390 | Pass | **Pass** | Chart at 390: 342 × 240 px, smallest type 14 px, lines 2.5 px, 10 labels. `shots/simulation-390-light.png` |
| 10 | Zero network requests | Pass | **Pass** | 0 requests. |
| 11 | OFL fonts with licence files | Pass | **Pass** | Source Serif 4, Source Sans 3; `fonts/OFL-SourceSerif4.txt`, `fonts/OFL-SourceSans3.txt`. No icon font. |
| 12 | Wording R-07 to R-14, MOCK on every number | **Fail.** "first" in the off-chart note; "not yet implemented" in the status line. MOCK labels were complete | **Pass** | The note says "earlier". 0 wording violations. Every number sits in a block with a visible MOCK label, in all 44 states. Title, subtitle and status sit together on all four screens. Status: "tuning methods implemented; not yet evaluated on held-out data [wording pending Sanzhar]". |
| 13 | No console errors; detector clean | Pass | **Pass** | 0 errors. Detector `[]`. |

## Manager notes

| Note | Found | Now |
|---|---|---|
| The theme button reads "Dark theme" while dark is on | True, and below 1440 px it was an icon only | Two named options, Light and Dark. The current one is filled and carries `aria-pressed`. `shots/fold/simulation-1366-light.png` |
| Footer: "optimization-based tuning: not yet implemented" | True | Placeholder wording with a visible "[wording pending Sanzhar]" mark. Sanzhar decides the final text. |
| The dark background drifts green | True: `#233029` | A green blackboard on purpose: `#1F3B30`. Written down in `PLANS.md` section 9 and in the tokens block. |
| Empty band under the figure at 1440; the footer floats | The page was 983 px tall in a 768 and a 900 px window; the banner sat at 836 to 983 px. At 1920 px, 145 px of empty page | Each screen is exactly one window at 1366×768, 1440×900 and 1920×1080. The figure takes the spare height. Banner at 681 to 768, 805 to 900 and 968 to 1080 px. Largest empty band 83 px (limit 96). `shots/fold/overview-1440-light.png` |

## Defects, ranked by how much a judge at the booth would notice

1. **The screens did not fit the laptop.** Overview 983 px and Simulation 1063 px in a 768 px window; the banner and the run button were below the fold. Fixed: one window per screen.
2. **The theme button was ambiguous.** Fixed: Light and Dark.
3. **The status line said tuning is not there, next to Grid search and CEM.** Fixed with a marked placeholder.
4. **The dark theme looked like a mistake**, a grey with a green cast. Fixed: a clear blackboard green.
5. **Slider handles were 18 px.** Fixed: 44 px handles, and the track still lines up with the labels.
6. **Text broke badly on a phone.** The picker sentence ran to 3 lines and a controller name split mid-name in the table. Fixed: "Compare [A]" and "with [B]" stay whole; names never break.
7. **The header, the figure and the colophon had three different left edges** (by eye). Fixed: the section is one grid.
8. **"first" in the off-chart note** (wording rule). Fixed: "earlier".
9. **Detector, on the first version of the new theme control:** a side-tab and a cramped-padding warning. Fixed: one outline, no divider.

**AI-made tells, by eye:** none of gradient text, glass, glow, card grids, eyebrow labels. The paper is neutral white, not cream; the inks are blue and ochre, not terracotta.

**Filler copy:** none found. No copy was added.

## Thumbnail pairs

- **A and B:** distinct. A white page with a text column; a grey device with a screen.
- **A and C:** distinct now. C has a wine frame and a raspberry accent; A has neither.
- **A and D:** distinct. White or green against yellow or deep blue.

## Still open (outside the acceptance list)

1. **Status-line wording** is a placeholder until Sanzhar words it.
2. **R-05:** numbers are set in Source Sans 3 with tabular figures, not JetBrains Mono.
3. **"Your gains" has nothing to set.** The picker offers it, but no screen takes gains. This is shared by all four.

The Streamlit notes in [`REVIEW.md`](REVIEW.md) still stand. Where `REVIEW.md`, `CRITIQUE.md` or `AUDIT.md` disagree with this file, this file is current.
