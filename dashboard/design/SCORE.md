# A1 mockup — honest self-score

Rubric: spec §9.2 (/100) — tokens & colour 20 · spacing exactness 20 · typography 10 · layout at widths 20 · claims/badges 10 · states 10 · accessibility 5 · offline/perf 5.
Scored on the 1920×1080 and 1366×768 screenshots in `screenshots/`, plus the 1024×768 no-scroll check. Each score was checked by looking at the PNGs and by `tools/check_mockup.py` (output below).

## Scores per page

| Page (screenshot stem) | Tok 20 | Spc 20 | Typ 10 | Lay 20 | Clm 10 | Sta 10 | A11y 5 | Off 5 | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| Overview (`index`) | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Simulation | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Controller Settings | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Optimization | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Results · NO_RESULTS | 20 | 19 | 9 | 19 | 10 | 10 | 4 | 5 | **96** |
| Results · INFRA_ONLY | 20 | 19 | 9 | 19 | 10 | 10 | 4 | 5 | **96** |
| Results · EVIDENCE (synthetic) | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Results · INVALID | 20 | 19 | 9 | 19 | 10 | 10 | 4 | 5 | **96** |
| Sensitivity | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Methodology | 20 | 19 | 10 | 19 | 10 | 9 | 4 | 5 | **96** |
| Tamper check | 20 | 19 | 9 | 19 | 10 | 10 | 4 | 5 | **96** |
| Legacy | 20 | 19 | 9 | 19 | 10 | 9 | 4 | 5 | **95** |
| Mission to Mars (placeholder) | 20 | 19 | 10 | 19 | 10 | 10 | 4 | 5 | **97** |
| Engine control room (placeholder) | 20 | 19 | 10 | 19 | 10 | 10 | 4 | 5 | **97** |
| Kit states (mockup only) | 20 | 19 | 9 | 19 | 10 | 10 | 4 | 5 | **96** |

The score is not 100. The points are lost on the gaps listed below; none of them is hidden.

## Discrepancies and gaps (each with fix or reason)

| # | Where | Discrepancy | Fix / reason | Cost |
|---|---|---|---|---|
| G-1 | all pages | The spacing check covers padding, margin and gap of HTML elements. Inside SVG charts, geometry (margins, tick offsets) and em-based letter-spacing are not on the 4/8 scale. | Charts are rebuilt in Altair in A2, where the chart theme sets padding from tokens. Letter-spacing is typography tracking, not spacing. | −1 Spc |
| G-2 | all pages | Controls are static mocks (`div` with `role`), so keyboard order and screen-reader output are not tested. There is no skip link. | Real `st.*` widgets in A2; T-M6-A11Y keyboard pass in A6. Focus ring and contrast are already set. | −1 A11y |
| G-3 | pages with badges | Badges and MOCK tags are 12 px uppercase mono: fine on a laptop, small from 2 m. | They carry provenance, not the message; the message is in 16–56 px text. Could go to 14 px if Elzhan prefers (Gate A question). | −1 Typ |
| G-4 | data pages | Hover, focus, loading and error are drawn once, in `states.html`, not on every page. Tamper check (focus) and the Results/placeholder pages (empty/invalid) show their own state. | States are kit-level; A2 AppTest and Playwright assert them per page. | −1 Sta |
| G-5 | all pages @1366 | The registered title wraps to two lines, so the banner uses about 190 px of the 768 px fold. Overview and Results still show their key status above the fold (`*-fold.png`). | The title cannot be shortened (ADR-003). It could go to 16 px at < 1600 px (Gate A question). | −1 Lay |
| G-6 | @1024 (smoke only) | No horizontal page scroll, but long controller names wrap inside KPI tiles, and wide tables (Optimization selected gains) scroll inside their frame. | This is how `st.columns` behaves (no stacking above 640 px). 1024 is not a booth resolution. | (in −1 Lay) |
| G-7 | — | 1440×900 not captured. | Optional per the amendment; keeps the repository small. | 0 |
| G-8 | all | Streamlit fidelity: `st.metric`, `st.table` and Altair cannot be styled pixel-exactly like this HTML. | The A2 check compares computed styles against tokens, not pixels. Maps mark each part native / native + CSS / kit HTML. | 0 (A2 risk) |
| G-9 | Results EVIDENCE | The hatched "synthetic" background lowers table contrast a little. | Mockup-only marker; not built in the app. | 0 |
| G-10 | — | No "before" screenshot of the current V0.1 `app.py`. | Running Streamlit is outside the A1 boundary (no Streamlit code). Its known issues are listed in CONTRADICTIONS C-10. | 0 |

## Self-review iterations (what the screenshots showed and what was changed)

1. The sidebar was cut off at the viewport height in full-page captures → made it full height (it stays fixed in Streamlit anyway).
2. KPI labels collided with the swatch and the MOCK tag → new `kpi-name` layout; the "lowest" flag no longer overlaps at 1024.
3. Saturation bands appeared before the step and their labels overlapped → actuator lower limit set below zero for the toy loop; bands merged; one label only.
4. The 95 % interval KPI overflowed → `kpi-value.sm` variant.
5. Chart text rendered at 13.3 px in half and two-thirds columns at 1366, and the loop schematic at 8.8 px → viewBoxes sized to the column width at 1366 (448/608/960) and the schematic moved to full width. At ≤ 1100 px the user-unit text is raised. Measured after the fix: ≥ 14.3 px at 1366 and ≥ 13.8 px at 1024.
6. The Optimization right column had a large empty gap → "Selected gains" table added.
7. Methodology table headers were clipped (`nowrap`) → headers wrap; the claims table is full width.
8. Results EVIDENCE badge overflowed at 1024 → badges may wrap inside the header.
9. The forest-chart axis title was clipped → shortened, unit kept ("dimensionless").
10. Sensitivity curves were clipped at the y-limit → y-range doubled.
11. The automated check flagged unmarked numbers ("90 seconds" → marked as non-data), documentation tables without badges (rule refined: only tables with numbers need one), auto margins and `code` at 0.875 em (now inherits) → all fixed.

## `tools/check_mockup.py` output (last run)

```
[PASS] hex_only_in_token_files
[PASS] no_px_outside_tokens
[PASS] inline_style_only_pos
[PASS] no_external_urls_in_files
[PASS] font_files_present
[PASS] contrast_tokens
[PASS] no external requests (all pages, 3 sizes) - 0 blocked
[PASS] claims banner: exact title + subtitle + status line on every page
[PASS] no forbidden words or emoji (title exempt with banner)
[PASS] every number sits in a MOCK-marked block
[PASS] every chart/KPI/table has a badge or MOCK tag in its header
[PASS] computed spacing, font sizes and colours on the token scale
[PASS] bundled fonts loaded (Inter 400/600, JetBrains Mono)
[PASS] no horizontal scroll at 1920, 1366 and 1024
[PASS] body text >= 16 px at 1920 and >= 15 px at 1366
      contrast: text-1 on bg-0: 16.90 (min 7.0)
        text-1 on bg-1: 15.78 (min 7.0)
        text-1 on surface: 14.75 (min 7.0)
        text-1 on surface-2: 13.45 (min 7.0)
        text-2 on bg-0: 9.63 (min 7.0)
        text-2 on bg-1: 9.00 (min 7.0)
        text-2 on surface: 8.41 (min 7.0)
        text-2 on surface-2: 7.67 (min 7.0)
        text-3 on bg-1: 5.70 (min 4.5)
        text-3 on surface: 5.33 (min 4.5)
        text-3 on surface-2: 4.86 (min 4.5)
        accent on surface: 9.74 (min 4.5)
        ok on surface: 9.86 (min 4.5)
        warn on surface: 10.00 (min 4.5)
        bad on surface: 6.19 (min 4.5)
        pub on surface: 6.31 (min 4.5)
        slate on surface: 8.41 (min 4.5)
        mock on surface: 9.01 (min 4.5)
        ok on surface-2: 8.99 (min 4.5)
        warn on surface-2: 9.11 (min 4.5)
        bad on surface-2: 5.65 (min 4.5)
        pub on surface-2: 5.76 (min 4.5)
        accent on surface-2: 8.88 (min 4.5)
        ink on accent: 11.15 (min 4.5)
        text-3 on bg-0: 6.11 (min 4.5)
        mock on bg-0: 10.32 (min 4.5)
        text-1 on bg-0: 16.90 (min 4.5)
        border-strong on surface: 3.61 (min 3.0)
        border-strong on bg-1: 3.86 (min 3.0)
        border-strong on surface-2: 3.29 (min 3.0)
        accent on bg-1: 10.41 (min 3.0)
        setpoint on surface: 8.41 (min 3.0)
        you on surface: 7.63 (min 3.0)
        grid on surface: 7.45 (min 3.0)
        cem on surface: 5.02 (min 3.0)
        legacy on surface: 4.44 (min 3.0)
        b1 on surface: 5.61 (min 3.0)
        cnom on surface: 13.00 (min 3.0)
```

How to re-run (tools venv, outside the lock):

```
python dashboard/design/tools/build_mockup.py
C:/Projects/fm-tools/venv/Scripts/python.exe dashboard/design/tools/shoot.py
C:/Projects/fm-tools/venv/Scripts/python.exe dashboard/design/tools/check_mockup.py
```
