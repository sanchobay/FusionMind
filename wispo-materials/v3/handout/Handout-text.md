# Handout: the text on the page

One A4 page, English. Files: `Handout-A4.pdf`, `Handout-A4.png`. Built by `_tools/make_handout_v3.py`.

State of the page: No result yet.

Words on the page: 304 (labels and headings included; the formula, its legend and the words in the drawing are not counted).

Slots to fill: `[school, city]`, `[date from Sanzhar]`, `[name]`, `[role]`, `[link]`.

| Block | Text | Words |
|---|---|---|
| top line | WISPO 2026 · team KAZ-WISPO-2026-0001 · Kazakhstan · [school, city] | 5 |
| title | FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration | 14 |
| subtitle | A reduced-order, fusion-propulsion-inspired control and optimization study. | 7 |
| status | status · Research prototype · No fusion or plasma simulation · Controller tuners implemented · Experiments pending | 13 |
| what it is | The title names a long-term direction. This study is one early step: a test bench where two searches tune the same controller under the same rules. No plasma, reactor or engine is simulated. | 33 |
| our contribution | A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked results and edited files. Four unfair ways to win: more tries · a test seen before · the best of many runs · an edited result file. | 39 |
| how it works | 1. One small model. One value is held at a target. One equation, no units. 2. Two searches, the same budget. Grid search makes evenly spaced tries. Cross-entropy search keeps the best tries and looks around them. Both tune the same three settings: same tries, inputs and score. 3. Rules before results. Fix the rules. Tune both searches. Fix the settings. Test once, on cases neither search has seen. 4. A file check. Every result file has a fingerprint. Change one saved number, and the check rejects the file. | 89 |
| formula | x[k+1] = x[k] + α·(K·u_eff[k] − x[k]) + w[k] (x value · w disturbance · u_eff limited, delayed command · α, K constants) |  |
| drawing | target · controller · limit + delay · model · output · disturbance · noise · measurement · one equation |  |
| done | Test bench built · 331 automated tests pass · File check: one added blank line is caught · Repeat check: exact repeats, on one computer | 22 |
| planned | Rules written, not signed. Final comparison not run. 1. Sign the rules. 2. Tune both searches, once. 3. Run the final test, once. 4. Report the outcome, whatever it is. [date from Sanzhar] | 30 |
| limits | One equation, no units · No plasma, nozzle, heat · Unseen cases: procedure, not a lock | 14 |
| started | Outside the comparison: a plug-in for your own search, a third search method, a harder model. exploratory · dev split · not evidence | 21 |
| team | Sanzhar Kuralbay: model, searches, test rules · Yelzhan Turatbek: dashboard, visual design · [name]: [role] · [name]: [role] | 11 |
| QR slot | QR: [link] | 1 |
| footer | FusionMind · research prototype · experiments pending | 5 |

## Sources

F numbers: `SOURCES.md` in the folder above. N numbers: `SOURCES-v2.md`. V numbers: `SOURCES-v3.md`.

| Block | Facts |
|---|---|
| Title, subtitle, status | F01, F02, F04, N06 |
| Team code, country | F31 |
| What it is | F03, F05, F10, F22 |
| Our contribution | V01, V02 |
| Step 1 and the drawing | F07, F12, F13, N08 |
| Step 2 | F07, F08, F09, F10, F11 |
| Step 3 | F14 |
| Step 4 | F17, V04 |
| Done | F22, F21, F17, F20 |
| Planned (no result yet) | F24, F26, F27, N04 |
| Result (after the final test) | V05, V06 |
| Started, outside the comparison | V07 |
| Limits | F12, F41, F15 |
| Team | F30 |
