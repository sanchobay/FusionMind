# M6 dashboard — UI rules

These rules apply to the mockup now and to the Streamlit kit later. Rules marked ⚙ are checked by `tools/check_mockup.py` today; the A2 kit tests (T-M6-KIT, T-M6-CLAIMS) will re-check them in the app.

## Tokens and styling
- **R-01 ⚙ Colour values live only in token files.** Hex and `rgb()`/`hsl()` colours appear only in `tokens.json` and the generated `tokens.css`; in the app, only in `dashboard/kit/tokens.py`. Pages and components use `var(--…)`.
- **R-02 ⚙ No raw px outside tokens.** Px values appear only in `tokens.css`. The single exception is `@media` conditions, which cannot use variables.
- **R-03 ⚙ Spacing comes only from the scale:** 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64. Line widths come from their own scale (1 · 2 · 3 · 4). Computed padding, margin and gap must be on the scale. The one exception is `auto` margins (centring).
- **R-04 ⚙ Font sizes come only from:** 12 · 14 · 16 · 18 · 20 · 24 · 28 · 40 · 56.
  - Body text is ≥ 16 px at 1920 and ≥ 15 px at 1366 (this mockup: 18 and 16).
  - 12 px is used only for uppercase micro-labels (badges, MOCK tags, section captions).
- **R-05 Numbers.** All numbers use JetBrains Mono with tabular numerals (`.num`, KPI values, numeric table cells, chart ticks). The minus sign is U+2212.
- **R-06 ⚙ Inline styles.** The only allowed inline style is the `--pos` custom property of a slider mock.

## Claims and honesty
- **R-07 ⚙ Banner on every page.** The registered title, the subtitle and the status line appear together on every page. The status line comes from one constant (D-007, D-017).
- **R-08 ⚙ Forbidden wording.** These never appear outside the registered title: "AI" (the word on its own), AI-powered, AI controller, fusion engine simulator, validated, machine learning, neural, breakthrough, "first" as a claim, learns, realistic, flight-ready, rocket, spacecraft, satellite, thrust, Isp.
- **R-09 ⚙ No imagery.** No emoji or pictographs, and no vehicle, reactor, flame, planet or agency imagery. The page glyph is the abstract ◈ only.
- **R-10 ⚙ Every number has a source label.** In the mockup, every number sits in a `data-mock` block with a visible MOCK tag. In the app, every number sits in a card or KPI row whose header carries exactly one source badge (EVIDENCE / DEV / TEXTBOOK / PUBLISHED / WHAT-IF / LEGACY / VERIFIER).
- **R-11 Controller names.**
  - Before G2b, only "Legacy FFP", "Your gains", "Grid search (dev, in-sample)" and "CEM (dev, in-sample)" appear.
  - Protocol names (C, B2, B1, C_nom, legacy_ffp) appear only in EVIDENCE results and the Methodology protocol table.
  - `pid_fixed` never appears.
- **R-12 Results are shown only when verified.** Results numbers appear only in the EVIDENCE state. NO_RESULTS, INFRA_ONLY and INVALID show no comparative numbers and no zeros.
- **R-13 Hash claims.** Never claim that a live hash equals a committed hash. "Identical inputs" refers only to two live runs.
- **R-14 Axes.** Every chart axis has a unit or says "dimensionless". Time is in "step". Final-step error is never a headline metric.

## Layout and states
- **R-15 ⚙ Width.** No horizontal scroll at 1920, 1366 or 1024. The content column is at most 1280 px.
- **R-16 Above the fold.** At 1366×768, the banner and the key status of Overview and Results are visible without scrolling.
- **R-17 States.** Each data view has defined states: empty (dashed panel, "nothing is shown" wording), loading (spinner text plus static skeleton, no heavy animation), error (red callout; failed runs are counted, not hidden), hover, focus (2 px accent outline with 2 px offset) and disabled.
- **R-18 Colour never carries meaning alone.** Badges, callouts and statuses always have text. Chart series differ by dash pattern as well as colour.
- **R-19 Streamlit only.** Build only from `st.*` widgets plus the kit CSS layer, or kit HTML parts via `st.markdown` inside `dashboard/kit/`. A missing part is a **kit gap**: add it to the kit with a test, never patch a page locally.
- **R-20 ⚙ Offline.** No external request, no CDN, fonts bundled.
