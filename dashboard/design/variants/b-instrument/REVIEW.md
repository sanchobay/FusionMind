# Review: B. Bench instrument (`b-instrument`)

> Round 1 record. Round 2 reviewed this direction again and fixed it: see [`REVIEW-R2.md`](REVIEW-R2.md). Where the two differ, `REVIEW-R2.md` is current.

One lab instrument on a bench: a device body, a scope screen with a graticule, two channel pickers, a bank of five vertical faders and one orange run key. The faders only arm the instrument; a run acquires.

Files:
- [`index.html`](index.html);
- [`MOODBOARD.md`](MOODBOARD.md) and [`moodboard.png`](moodboard.png);
- [`CRITIQUE.md`](CRITIQUE.md) (38 findings, with the fix-round outcome of each);
- [`AUDIT.md`](AUDIT.md) (18/20);
- [`shots/`](shots/);
- [`compare/`](compare/);
- [`checks.json`](checks.json).

## Self-score: 97/100 against the acceptance list

Measured against the brief's acceptance list only. The critique (24/40 before the fix round) and the audit (18/20) are separate; their open items are in the discrepancy list.

| Acceptance item | Weight | Score | Evidence |
|---|---|---|---|
| Thumbnails tell the directions apart in 2 s | 10 | 10 | `COMPARISON.png`: the only direction drawn as one object, an aluminium or graphite body with a framed green or black screen. |
| Minimal copy; no paragraph over 2 lines; no idle button | 8 | 7 | At 1024 and wider every paragraph is at most 2 lines (checked), and every key has a job: run, reset, theme, navigation. At 390 the screen's foot line runs 3 lines: the identical-inputs sentence plus the inputs fingerprint. |
| Light and dark both designed | 8 | 8 | Light is aluminium with an LCD-green screen; dark is graphite with a black scope screen. The dark bezel is now a visible grey. |
| Contrast ≥4.5 body, ≥3 large text and chart lines | 8 | 8 | Checked in both themes, all widths. The dim LCD legend is 4.95:1. |
| Targets ≥44 px, visible focus, keyboard works | 8 | 8 | Faders are native range inputs, so arrow keys work. 3 px focus ring. Keyboard flow checked. |
| Reduced motion respected | 5 | 5 | No acquisition sweep; Run is a click (checked). |
| Spacing 4–64 scale; font sizes from one scale | 6 | 6 | Checked. |
| No raw hex outside the tokens block | 4 | 4 | Checked. |
| No horizontal scroll; nothing clipped; charts readable at 390 | 8 | 7 | All pass, and the Simulation now fits 1366×768 without scrolling. −1: at 390 the faders sit about 500 px below the screen, and the readouts show only A/B chips (the names stay for screen readers). |
| Zero network requests | 4 | 4 | 0. |
| OFL/MIT fonts with licence files | 4 | 4 | Barlow and Martian Mono (OFL), with licences in `fonts/`. |
| Wording R-07..R-14 | 10 | 10 | The nameplate holds title, subtitle and status together on every page; all other wording rules checked. |
| No console errors; detector clean | 5 | 5 | 0 errors; CLI and four rendered scans `[]`. |
| Content complete | 12 | 11 | All built. −1: "Your gains" has nothing to set (shared). |
| **Total** | **100** | **97** | |

## Side by side with two references

### B3 Teenage Engineering

[`compare/B3-teenage-engineering.png`](compare/B3-teenage-engineering.png), against Simulation, light, 1440.

**Taken:** industrial precision, few colours, lowercase legends, exact alignment.

**Matches:**
- Lowercase key legends.
- One saturated accent (orange) reserved for the run key.
- A flat aluminium body with hairline seams.
- Everything aligned to the body's edges.

**Differs:**
- The reference is a photographed object with real depth: caps, shadows and a speaker grille. B stays flat, with no bevels or shadows.
- The reference is almost wordless and uses icons. B uses words on keys, because there is no icon font and the copy must be readable.

### B7 Open MCT

[`compare/B7-openmct-ui.png`](compare/B7-openmct-ui.png), against Simulation, dark, 1440.

**Taken:** time on x, and telemetry readouts next to the plot.

**Matches:**
- A fixed-scale plot with time on x and a per-division scale legend.
- Mono readouts directly under the plot.
- Channel colours carried from the plot into the readouts.

**Differs:**
- Open MCT is a dense multi-panel console with many plots, gauges and imagery. B is one screen, on purpose.
- B's readouts are episode scores, not live telemetry, so they have no timestamps.

## Discrepancies

1. **At 390 the faders sit about 500 px below the screen** (CRITIQUE F15).
2. **IAE is never explained on the screen** (F16). This needs a copy-deck line.
3. **The nameplate status line contradicts the pickers.** "optimization-based tuning: not yet implemented" sits next to Grid search and CEM (F17): a D-017 constant (GAP-7), question for Elzhan and Sanzhar.
4. **R-16: the registered banner (the nameplate) is not above the fold** on the Overview at 1366×768. Open question for Elzhan.
5. **R-05: numbers are set in Martian Mono, not JetBrains Mono.** Open question for Elzhan.
6. **"Your gains" has nothing to set** (shared).
7. **Five faders in one row, not grouped by the loop block they act on** (F19).
8. **The Overview screen measures nothing, and its right half is empty** (F30).
9. **At 390 the Overview CTA is below the first phone screen** (F33).
10. **"Core: merged" is git jargon** (F22). The brief fixes this wording.
11. **Readouts at 20 px are small at 1–2 m** (F35).
12. **At 1366 the episode tag wraps under the legend** (AUDIT, P3).
13. **Against B3:** flat keys without physical depth; words instead of icons.

## How buildable it is in Streamlit

The staged behaviour maps exactly to `st.form`: the faders and pickers sit in a form, and `st.form_submit_button("run new episode")` is the run key. Nothing reruns until the submit, which is B's single-shot model.

Two things do not port natively:
- **The "armed" tag.** A form gives no callback until submit, so the key cannot show "armed" live. A static hint is the honest substitute.
- **Vertical faders.** `st.slider` is horizontal only. Vertical faders need a custom component, which D-027 restricts, or a fragile CSS rotation. The safe build is five horizontal sliders in `st.columns(5)` with lowercase legends.

What does port:
- **The graticule screen:** a Plotly chart with a fixed scale and a grid every division.
- **The readout table:** a styled HTML block.
- **The device body, bezel and nameplate:** CSS on containers.

The CSS overrides Streamlit's own DOM, so it needs re-checking on each Streamlit upgrade. The acquisition sweep can be a pure CSS animation that plays on re-render.

Effort: medium. The look carries over; the fader bank is approximated.
