# Slides v4: where every fact and number comes from

The canon since 8 December, 23:45 is the science owner's package b (`sanzhar-2026-12-08b`, read-only):
- `Manuscript.html` in `big/FusionMind-Final-Team-Review/03-Manuscript/source`;
- `Proposed-offline-wording.md`, `Verification-report.md`, `Jury-Q29-Q30-EN-RU.md` and `Live-demo-review-checklist.md` in `big/FusionMind-Final-Team-Review`;
- `TEAM-ROSTER.md` in `small/Publication-v3`.

The number 39 (local packages) from the old package is no longer used: it is not in package b. Slide 8, the handout and the poster show the same four numbers: 331, 3, 1, 1.

Each row gives the file, the line and words from that line. `_tools/check_sources_v4.py` opens the line and looks for the words.

## Numbers on the slides, the handout and the site

| Number | Where | Source | Words on that line |
|---|---|---|---|
| 331 | slide 8, handout | `Manuscript.html:220` | “331 local pytest tests passing at revision 6de9fde” |
| 7 December | slide 8, handout | `Manuscript.html:220` | “The 7 December engineering record reports all 331” |
| byte for byte | slide 8, handout | `Manuscript.html:104` | “the candidate logs and summaries were byte-identical” |
| 3 | slide 8, handout | `Manuscript.html:104` | “Across three synthetic run pairs from two test fixtures, ordered input hashes matched” |
| 42 | slide 8 | `Manuscript.html:220` | “matched all 42 legacy golden cases exactly” |
| 2 | slide 8 (test setups) | `Manuscript.html:235` | “Three synthetic run pairs from two test fixtures.” |
| 3 | slide 8, handout | `Manuscript.html:235` | “Three synthetic run pairs from two test fixtures.” |
| 1 | slide 8, handout | `Manuscript.html:104` | “after one newline was added” |
| rejected, accepted | slide 8, slide 9, handout | `Manuscript.html:236` | “Accepted unchanged. Rejected after one newline was added to the episode CSV.” |
| 1 (Mac and macOS build) | slide 8, slide 10, handout | `Manuscript.html:241` | “The exact repeats cover the exercised synthetic fixtures on the same Mac and macOS build.” |
| 3 settings | slide 4, handout | `Manuscript.html:160` | “uses current error, accumulated error and a filtered derivative of the measurement” |
| 16 tries | slide 5 | drawing only | labelled “schematic · not data”; no budget number is claimed |

Not counted as facts:
- the team code KAZ-WISPO-2026-0001 and “WISPO 2026”;
- slide numbers and the step numbers 1 to 4;
- `x[k+1]` and `r[k]` in the equations;
- “A4”;
- “Dec 10”, the day the code opens, set by Elzhan in TASK-WIS14;
- the lengths of the two films on the site, read from the files.

## Slide by slide

| Slide | Fact | Source | Words on that line |
|---|---|---|---|
| 1 | title | `Manuscript.html:91` | “AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration” |
| 1 | status line | `Manuscript.html:93` | “Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending” |
| 1 | main line | `Manuscript.html:108` | “A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.” |
| 1 | names | `TEAM-ROSTER.md:13` | “Sanzhar Kuralbay” |
| 1 | names | `TEAM-ROSTER.md:14` | “Turatbek Yelzhan” |
| 1 | names | `TEAM-ROSTER.md:15` | “Mukhametkaliev Akhmad” |
| 1 | country | `TEAM-ROSTER.md:8` | “Kazakhstan” |
| 2 | more tries; a test seen before | `Manuscript.html:109` | “when it gets more simulator calls or when the evaluation reuses tuning cases” |
| 2 | same budget; separate unseen cases | `Manuscript.html:109` | “matches the search budgets and the tuning inputs, keeps a separate set for evaluation” |
| 2 | attempts logged | `Manuscript.html:253` | “recorded attempts and teammate review” |
| 2 | files checked by fingerprint | `Manuscript.html:241` | “relative to a trusted SHA-256 manifest” |
| 3 | research question | `Manuscript.html:119` | “when both are judged on simulated cases they have not seen?” |
| 3 | the planned test | `Proposed-offline-wording.md:19` | “The planned comparison asks whether cross-entropy search reduces tracking error enough to meet the preregistered decision rule, which also accounts for failures.” |
| 3 | pending | `Proposed-offline-wording.md:19` | “The comparison is pending.” |
| 4 | the loop | `Manuscript.html:157` | “Target → PID controller → clip and delay → one-state model.” |
| 4 | disturbance, noise, measurement | `Manuscript.html:157` | “The noisy measurement returns to the PID.” |
| 4 | no plasma, reactor or engine | `Manuscript.html:108` | “It simulates no plasma, reactor or physical engine.” |
| 4 | dimensionless | `Manuscript.html:125` | “Here x is the dimensionless state” |
| 5 | grid search | `Manuscript.html:161` | “Grid search scores candidates on a fixed gain grid.” |
| 5 | cross-entropy search | `Manuscript.html:161` | “refits the sampling distribution using the top-ranked candidates” |
| 5 | same budget, bounds, cases, score | `Manuscript.html:103` | “the same gain bounds, objective, simulator-call budget and ordered tuning cases” |
| 6 | freeze, tune, freeze, test | `Manuscript.html:200` | “Freeze rules → tune → freeze gains → held-out test → verify and report.” |
| 6 | rules not yet frozen | `Manuscript.html:200` | “The protected steps are pending.” |
| 6 | report every failure | `Manuscript.html:204` | “The report will retain failures” |
| 6 | a procedure, not a lock | `Manuscript.html:253` | “Someone with the relevant files or seeds could bypass them.” |
| 7 | paired cases | `Manuscript.html:171` | “the two controllers receive the same plant parameters, disturbance and noise” |
| 7 | the score | `Manuscript.html:203` | “IAE = dt × sum of \|r[k] − y[k]\|” |
| 7 | true state, lower is less error | `Manuscript.html:203` | “Lower IAE means less total tracking error.” |
| 7 | cross-entropy minus grid, median, interval | `Manuscript.html:204` | “subtracts grid-search IAE from cross-entropy-search IAE” |
| 7 | rule fixed before the test | `Manuscript.html:204` | “will fix the decision rule before the comparison” |
| 8 | the four numbers | see the numbers table | |
| 9 | the fingerprint check and its wording | `Live-demo-review-checklist.md:9` | “This checker compares the file’s SHA-256 fingerprint with a value in a trusted manifest.” |
| 9 | Try to cheat on our dashboard | jury mode, `v4/reports/dashboard.md` and `v4/reports/live-demo-checklist.md` | a demo copy of a saved practice run; the saved files are only read |
| 10 | built | `Manuscript.html:211` | “Implemented and exercised in engineering checks” |
| 10 | rules not frozen, comparison pending | `Manuscript.html:214` | “Research protocol approval, controller-settings freeze approval and held-out comparison” |
| 10 | “pending”, not “not run”: no claim about attempts before the operator's Form 04 | `Jury-Q29-Q30-EN-RU.md:21` | “The held-out comparison is pending, and we are presenting no comparative results.” |
| 10 | no hardware data, future work | `Manuscript.html:252` | “Physical modeling and hardware evidence are future work.” |
| 10 | exact repeats on one computer | `Manuscript.html:241` | “on the same Mac and macOS build” |
| 10 | unseen cases kept apart by a procedure, not a lock | `Manuscript.html:253` | “The safeguards help prevent accidental early sampling.” |
| 11 | the steps of the comparison | `Manuscript.html:171` | “freezes the rules before tuning and freezes the gains before held-out evaluation” |
| 11 | possible use | `Manuscript.html:109` | “A possible use is teaching fair controller comparisons” |
| 11 | still to be evaluated | `Manuscript.html:109` | “Those applications remain to be evaluated.” |
| 11 | team code, country | `TEAM-ROSTER.md:7` | “KAZ-WISPO-2026-0001” |
| 11 | affiliation, members 1 and 2 | `TEAM-ROSTER.md:13` | “National School of Physics and Mathematics, Almaty, Kazakhstan” |
| 11 | affiliation, member 3 | `TEAM-ROSTER.md:15` | “Innoverse, Taldykorgan, Kazakhstan” |
| 11 | role, members 1 and 2 | `Jury-Q29-Q30-EN-RU.md:7` | “Sanzhar and Yelzhan are responsible for the scientific decisions.” |
| 11 | role, member 3 | `Jury-Q29-Q30-EN-RU.md:7` | “Akhmad helped develop the presentation, poster and pitch and prepare exhibition materials.” |
| 11 | role, member 3 | `TEAM-ROSTER.md:17` | “Akhmad contributes to the presentation, poster, pitch preparation and exhibition materials.” |
