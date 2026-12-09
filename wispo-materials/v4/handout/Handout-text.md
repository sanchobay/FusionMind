# Handout: the text on the page

One A4 page, English. Files: `Handout-A4.pdf`, `Handout-A4.png`. Built by `_tools/make_handout_v4.py`.

No result on the page: the comparison is not run before WISPO.

Words on the page: 408 (labels and headings included; the equation, the score line and the words in the drawing are not counted).

No placeholders left.

| Block | Text | Words |
|---|---|---|
| top line | WISPO 2026 · team FusionMind · KAZ-WISPO-2026-0001 · Kazakhstan | 6 |
| title | FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration | 14 |
| subtitle | A reduced-order, fusion-propulsion-inspired control and optimization study. | 7 |
| status | status · Research prototype · No fusion or plasma simulation · Controller tuners implemented · Experiments pending | 13 |
| what we built | A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model. The title names the long-term direction. This study is one dimensionless feedback equation; it simulates no plasma, reactor or engine. Possible use, still to be evaluated: teaching fair comparisons of tuning methods. | 49 |
| the question | Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen? The planned test. The planned comparison asks whether cross-entropy search reduces tracking error enough to meet the preregistered decision rule, which also accounts for failures. The comparison is pending. | 58 |
| how it works | 1. One model, one loop. 2. Two searches, the same budget. Grid search tries settings on a fixed grid. Cross-entropy search samples settings and refits around the best ones. Both tune the same three PID settings with the same simulator-call budget, bounds, cases and score. 3. Rules before results. Freeze the rules, tune both searches, freeze the settings, then test once on unseen cases. Every attempt is recorded. 4. Paired cases, one score. Both tuned controllers run the same unseen cases. The score is the total gap between target and true state; lower means less tracking error. The report gives the median difference, its bootstrap interval and every failure, whatever the outcome. | 112 |
| equation | x[k+1] = x[k] + α(K · u_eff[k] − x[k]) + w[k] (x state, no units · u_eff limited, delayed command · w disturbance · α, K constants) |  |
| score | score: IAE = dt × sum of /r[k] − y[k]/ |  |
| drawing | target · controller · limit + delay · model · output · disturbance · noise · measurement · one equation |  |
| what the checks show | 331 automated tests passed in the 7 December engineering record. 3 synthetic run pairs matched byte for byte: the same inputs, candidate files and summaries. 1 added newline in a copy of a saved run: rejected. The unchanged copy: accepted. All exact repeats ran on 1 Mac and macOS build; other computers are not shown. | 55 |
| where it stands | Built: simulator, PID controller, both searches, paired test harness. Not yet: the rules are drafted, not frozen; the final comparison is pending. | 22 |
| limits | One state, no units · No plasma, reactor or engine · No hardware data · Exact repeats shown on one computer · Unseen cases kept apart by a procedure, not a lock | 28 |
| team | Sanzhar Kuralbay, National School of Physics and Mathematics, Almaty, scientific decisions · Turatbek Yelzhan, National School of Physics and Mathematics, Almaty, scientific decisions · Mukhametkaliev Akhmad, Innoverse, Taldykorgan, presentation, poster, pitch and exhibition materials | 32 |
| QR | https://fusionmind-wispo.vercel.app | 4 |
| footer | FusionMind · research prototype · experiments pending · fusionmind-wispo.vercel.app | 8 |

## Sources

Files of the package `sanzhar-2026-12-08b` (the canon since 8 December, 23:45): `Manuscript.html` in `big/FusionMind-Final-Team-Review/03-Manuscript/source`, `Proposed-offline-wording.md` and `Verification-report.md` in `big/FusionMind-Final-Team-Review`, `TEAM-ROSTER.md` in `small/Publication-v3`. Where package b is silent, the old package `sanzhar-2026-12-08`: `Engineering-evidence.md` in `04-Team-only/December-07-Team-review`.

| Block | File and line |
|---|---|
| Title, subtitle, status | Manuscript.html:91, Manuscript.html:92, Manuscript.html:93 |
| Team, affiliations, roles, code, country | TEAM-ROSTER.md:7, TEAM-ROSTER.md:8, TEAM-ROSTER.md:13-15, TEAM-ROSTER.md:17; TEAM.toml |
| What we built: main line and context | Manuscript.html:108 |
| Possible use | Manuscript.html:109 |
| Question, the planned test, pending | Manuscript.html:119, Proposed-offline-wording.md:19 |
| Step 1, drawing, equation, legend | Manuscript.html:124, Manuscript.html:125, Manuscript.html:157 |
| Step 2 | Manuscript.html:103, Manuscript.html:161 |
| Step 3 | Manuscript.html:171, Manuscript.html:200, Manuscript.html:253 |
| Step 4 and the score | Manuscript.html:171, Manuscript.html:203, Manuscript.html:204 |
| Checks: 331 tests | Manuscript.html:220 |
| Checks: 3 synthetic run pairs | Manuscript.html:104, Manuscript.html:235 |
| Checks: 1 added newline, unchanged copy | Manuscript.html:104, Manuscript.html:236 |
| Checks: 1 Mac and macOS build | Manuscript.html:234, Manuscript.html:241 |
| Where it stands | Manuscript.html:93, Manuscript.html:211, Manuscript.html:214, Manuscript.html:263 |
| Limits | Manuscript.html:108, Manuscript.html:252, Manuscript.html:253 |
