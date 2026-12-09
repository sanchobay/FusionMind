# Review, round 2: D. Ticket (`d-explainer`)

Second review, 2026-12-06, by a reviewer who did not build round 1 (Claude Fable 5.2). The bar is the acceptance list in `BRIEF.md`. Nothing was lowered to pass.

**Result: 13 of 13 acceptance items pass. 100/100 on the acceptance list.** Five things outside the list are still open; they are at the end.

## How it was checked

- **Before.** The round-1 build was re-shot and measured with a stricter `_tools/check.py`. That result is kept as [`checks-r1.json`](checks-r1.json): 28 of 39 checks passed. It is the "found" column below.
- **After.** [`checks.json`](checks.json): 39 of 39 checks pass, over 52 page states (two screens, five widths, two themes, plus the run states). D has two checks the others do not: a short press does nothing, a long press runs.
- **Detector.** Impeccable `detect`: the static scan and 8 rendered views (1440, 1366 and 390 px, both themes) all return `[]`. It ran on this machine only: no update, no telemetry, nothing saved outside this folder.
- **By eye.** Every shot in [`shots/`](shots/) (full page) and [`shots/fold/`](shots/fold/) (first window only). Names: `<screen>-<width>-<theme>.png`.
- **Yellow share.** `_tools/field_share.py` counts the pixels in the field colour on a first-window shot. The round-1 shots were measured the same way before they were replaced.
- The round-1 screenshots were replaced by the new ones, so the "found" evidence is a measured value, not a picture.

## Acceptance list

| # | Item | Found in round 1 | Now | Evidence |
|---|---|---|---|---|
| 1 | Thumbnails tell the directions apart in 2 s | Pass | **Pass** | [`../COMPARISON.png`](../COMPARISON.png), row D. Pair notes below. |
| 2 | No paragraph over 2 lines; no button without a job | **Fail.** 3 lines at 390 px: the registered title, and the headline finding when both lines leave the chart. The theme button's job could not be proven: it read "Dark theme" in both themes | **Pass** | 0 text blocks over 2 lines in 52 states. 12 jobs proven (4 nav links, call to action, 2 theme options, 2 pickers, slider, run, reset). `shots/simulation-390-light.png` |
| 3 | Light and dark both designed | Pass | **Pass** | Light: yellow field `#FFD234`, black ink, the chart on a paper sheet. Dark: navy field `#12204A`, cream ink; the yellow moves from the ground to the line, the button and the marks. The ticket stays paper in both. `shots/fold/simulation-1366-dark.png` |
| 4 | Contrast: 4.5:1 body, 3:1 large text and chart lines | Pass. Lowest 5.67:1 (the blue line and its label on yellow). The small olive-grey text on yellow measured 7.87:1 | **Pass** | Lowest body text 7.51:1. The red MOCK stamp is 5.01:1 (large bold text, needs 3:1; `simulation-390-dark`). Lowest chart line 7.99:1. All text on the yellow is now black, 14.5:1. |
| 5 | Targets 44 px; visible focus; keyboard works | **Fail.** Slider handles 24 × 24 px | **Pass** | Handles 44 × 44 px (28 px cap; handle and track 14.52:1). Smallest target 92 × 44 px ("Overview"). Keyboard flow and focus ring pass at 1440 and 390 px, both themes; Enter runs an episode without a hold. |
| 6 | Reduced motion respected (hold becomes a click) | Pass | **Pass** | With reduced motion the button reads "Run a new episode" and one click runs; 0 running animations. Without it: a short press does nothing, a long press runs. |
| 7 | Spacing scale; font sizes from one scale | Pass | **Pass** | 0 off-scale values (at least 443 spacing values per state). |
| 8 | No raw hex outside the tokens block | Pass | **Pass** | 0. |
| 9 | No horizontal scroll at five widths; nothing clipped; chart readable at 390 | **Fail.** At 390 px a leader line crossed the "disturbance hits" label | **Pass** | Chart at 390: 334 × 280 px, smallest type 14 px, lines 3 px, 12 labels, no leader lines. `shots/simulation-390-light.png` |
| 10 | Zero network requests | Pass | **Pass** | 0 requests. |
| 11 | OFL fonts with licence files | Pass | **Pass** | Archivo, one family; `fonts/OFL-Archivo.txt`. No icon font. |
| 12 | Wording R-07 to R-14, MOCK on every number | **Fail.** "first" in the off-chart finding; "not yet implemented" in the status line; in 40 states a number had no MOCK label in its block (the step number in the finding, "Episode 2 printed.") | **Pass** | The finding starts "In this mock episode," and has a MOCK tag in its block. The hint has no number. Title, subtitle and status sit together on all four screens. Status: "tuning methods implemented; not yet evaluated on held-out data [wording pending Sanzhar]". |
| 13 | No console errors; detector clean | Pass | **Pass** | 0 errors. Detector `[]`. |

## Manager notes

| Note | Found | Now |
|---|---|---|
| Theme button label | True: one button that read "Dark theme" in both themes | Two pills, Light and Dark. The current one is filled and carries `aria-pressed`. `shots/fold/simulation-1366-dark.png` |
| Footer wording | True | Placeholder wording with a visible "[wording pending Sanzhar]" mark. |
| The full yellow is loud for a long session | True. Yellow filled 79 % of the first Simulation window at 1440×900 (77 % at 1366×768, 86 % at 1920×1080) | The chart sits on a paper sheet: yellow is 53 %, 47 % and 56 % of the window. The Overview keeps the full field (81 %): it is the poster, and a visitor leaves it after one click. The navy theme is one click away. |
| Contrast of the small grey text on yellow | Measured 7.87:1. It passed, but it looked muddy | Removed. Every word on the yellow is black, 14.5:1. Grey text is only on paper now. |
| The verdict must always sit with "one episode proves nothing" | It did | Kept, and made stricter: the caveat is the next line in the same block, with a MOCK tag, in every state. The verdict itself now only describes scores: "the scores disagree. Check each row.", "scored lower on all three", "never scored worse", "lost control at step N". |

## Defects, ranked by how much a judge at the booth would notice

1. **The screens did not fit the laptop.** Overview was 1044 px tall in a 768 and a 900 px window; the fold cut the loop diagram (563 to 855 px) and hid the banner. Simulation was 1001 px. Fixed: one window per screen at 1366×768, 1440×900 and 1920×1080 (banner at 679 to 768, 803 to 900 and 974 to 1080 px).
2. **Too much saturated yellow on the screen people stay on.** Fixed: the chart is on a paper sheet, about half the window.
3. **The theme button was ambiguous.** Fixed: Light and Dark.
4. **The status line said tuning is not there, next to Grid search and CEM.** Fixed with a marked placeholder.
5. **The headline verdict claimed more than one mock episode can show** ("kept the error smaller"), and its step number had no MOCK label. Fixed: it describes the scores, starts with "In this mock episode," and carries a MOCK tag.
6. **Slider handles were 24 px.** Fixed: 44 px.
7. **On a phone a leader line ran through a chart label**, and two texts ran to 3 lines. Fixed: the phone chart has plain labels and no leaders.
8. **The muddy grey on yellow.** Fixed: removed.
9. **"first" in the off-chart finding** (wording rule). Fixed: "lost control at step N".
10. **By eye, on the first round-2 build:** the leader from "the part being tuned" to the Controller box was missing, and "setpoint r" touched the plus sign at 1920 px. Both fixed.

**AI-made tells, by eye:** no gradient, no glass, no card grid, no eyebrow labels. One family, one ground colour, one drawn object (the ticket).

**Filler copy:** the ticket's event line and the note under it said nothing new. Both were cut.

## Thumbnail pairs

- **D and A:** distinct. A yellow or navy poster against a white or green text page.
- **D and B:** distinct. A flat poster against a device body with a screen.
- **D and C:** distinct. No frame and no panels; C has a wine frame and three columns.

## Still open (outside the acceptance list)

1. **Status-line wording** is a placeholder until Sanzhar words it.
2. **Hold-to-run needs a custom Streamlit component** (D-027). The click version, which is what reduced motion already shows, is the one that ships without it.
3. **Five sliders in one row are short.** The handle travels 100 px at 1366 and 1440 px (151 px at 1920). On the two finest sliders one step is 3 to 5 px. Arrow keys step exactly.
4. **R-05:** numbers are set in Archivo with tabular figures, not JetBrains Mono.
5. **"Your gains" has nothing to set.** This is shared by all four.

The Streamlit notes in [`REVIEW.md`](REVIEW.md) still stand. Where `REVIEW.md`, `CRITIQUE.md` or `AUDIT.md` disagree with this file, this file is current.
