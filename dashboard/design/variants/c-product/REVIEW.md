# Review: C. Workbench (`c-product`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

A finished product: an app shell with a left navigation, score tabs glued to one chart, and run settings in an inspector on the right. Each score tab draws its own evidence on the chart.

Files:
- [`index.html`](index.html);
- [`MOODBOARD.md`](MOODBOARD.md) and [`moodboard.png`](moodboard.png);
- [`CRITIQUE.md`](CRITIQUE.md) (45 findings, with the fix-round outcome of each);
- [`AUDIT.md`](AUDIT.md) (18/20);
- [`shots/`](shots/);
- [`compare/`](compare/);
- [`checks.json`](checks.json).

## Self-score: 96/100 against the acceptance list

Measured against the brief's acceptance list only. The critique (24/40 before the fix round) and the audit (18/20) are separate; their open items are in the discrepancy list.

| Acceptance item | Weight | Score | Evidence |
|---|---|---|---|
| Thumbnails tell the directions apart in 2 s | 10 | 9 | `COMPARISON.png`: the only one with a left sidebar and a right inspector. In light it is pale like A, but the silhouette differs: an app shell versus one centred column. |
| Minimal copy; no paragraph over 2 lines; no idle button | 8 | 7 | At 1024 and wider every paragraph is at most 2 lines (checked), and every button has a job. At 390 the registered title in the footer runs 3 lines (fixed wording). |
| Light and dark both designed | 8 | 8 | Cool grey and graphite, each with its own teal. |
| Contrast ≥4.5 body, ≥3 large text and chart lines | 8 | 8 | Checked in both themes, all widths. |
| Targets ≥44 px, visible focus, keyboard works | 8 | 8 | ARIA tabs with arrow keys and Home/End. The phone nav reserves scroll padding so it cannot cover a focused control. Keyboard flow checked. |
| Reduced motion respected | 5 | 5 | C does not animate; Run is a click. |
| Spacing 4–64 scale; font sizes from one scale | 6 | 6 | Checked. |
| No raw hex outside the tokens block | 4 | 4 | Checked. |
| No horizontal scroll; nothing clipped; charts readable at 390 | 8 | 7 | All pass. −1: below 900 px the settings sit under the chart, so the visitor scrolls between cause and effect. |
| Zero network requests | 4 | 4 | 0. |
| OFL/MIT fonts with licence files | 4 | 4 | Atkinson Hyperlegible Next and Mono (OFL), with licences in `fonts/`. |
| Wording R-07..R-14 | 10 | 10 | The footer holds title, subtitle and status together on every page; all other wording rules checked. |
| No console errors; detector clean | 5 | 5 | 0 errors; CLI and four rendered scans `[]`. |
| Content complete | 12 | 11 | All built. −1: "Your gains" has nothing to set (shared). |
| **Total** | **100** | **96** | |

## Side by side with two references

### C4 Plausible

[`compare/C4-plausible-demo.png`](compare/C4-plausible-demo.png), against Simulation, light, 1440.

**Taken:** one stats row glued to one main chart, where each stat is a tab.

**Matches:**
- Three score tabs sit on top of the chart, and the selected tab changes what the chart draws:
  - IAE: the shaded error area;
  - Overshoot: the peak dots;
  - Saturated steps: ticks.
- Neutral surfaces with one accent.

**Differs:**
- Plausible's stats are single trend numbers with a delta. C's tabs each hold two values (A and B), so the strip is taller and heavier.
- Plausible has no inspector. C adds a right column for run settings, which costs width at 1366.

### C1 Linear

[`compare/C1-linear.png`](compare/C1-linear.png), against Simulation, dark, 1440.

**Taken:** neutral surfaces, one accent, tight spacing.

**Matches:**
- A flat graphite dark theme.
- Quiet 1 px borders.
- One teal accent.
- The navigation as a quiet list.

**Differs:**
- Linear's marketing dark uses near-black with soft glows. C is flat, with no glow and no gradient.
- Linear is denser, with smaller type. C keeps 14 to 16 px Atkinson for legibility.
- C's teal is also series A, so the accent and the data share a colour (kept on purpose; CRITIQUE F9).

## Discrepancies

1. **Below 900 px the settings sit under the chart** (CRITIQUE F6).
2. **The frame reads as a generic SaaS dashboard.** The FusionMind-specific parts (score tabs that draw evidence, the gate pipeline) sit inside a borrowed shell (critique specificity verdict).
3. **Saturation evidence is drawn under the output y, not the command u that saturates** (F15).
4. **R-16: the registered banner (footer) is not above the fold** on the Overview at 1366×768. Open question for Elzhan.
5. **R-05: numbers are set in Atkinson Hyperlegible Mono, not JetBrains Mono.** Open question for Elzhan.
6. **"Your gains" has nothing to set** (shared).
7. **The footer status line contradicts the pickers** (F18; D-017 constant, GAP-7).
8. **At 1366 the sidebar and inspector take about 42 % of the width** (F19).
9. **Gain mismatch has no neutral mark at ×1.00** (F29).
10. **Pipeline connectors are about 1.2:1 with no direction, and the half glyph overstates "pending"** (F33, F34).
11. **The IAE areas overlap, and the legend shows line styles only** (F41, F42).
12. **The fingerprint does not say both runs share it** (F36).
13. **Against C4:** two values per tab make the strip heavier than Plausible's.

## How buildable it is in Streamlit

The closest of the four to native Streamlit:

| Part | Streamlit build |
|---|---|
| Sidebar | multipage navigation |
| Inspector | the right column of `st.columns([3, 1])`, with two `st.selectbox`, five `st.slider` and a primary `st.button` |
| Live behaviour and ghost | Streamlit's rerun-on-change; the ghost is the last result kept in `st.session_state` |
| Score tabs | `st.tabs` with the values in the labels, or a `st.segmented_control` metric picker above the chart |
| Evidence layers (shaded IAE area, peak dots, saturation ticks) | Altair layers |
| Theme switch | Streamlit's light and dark theme settings |
| Footer | one `st.markdown` block |

Effort: low. The only custom work is the CSS for the tab strip and the pipeline.
