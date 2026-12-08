# Report: speeches, jury answers and drill sheets of kit v4 (WIS-14, items 3, 4 and part of 6)

Brief: `v4\_tools\briefs\texts.md`. Done on 8 December 2026. No git writes, no installs, nothing sent. v1 to v3 and the package were only read. No project runs.

## 1. Files written

Templates (`v4\_tools\templates\`): `Speech-3min.md`, `Speech-1min.md`, `TRY-TO-CHEAT-30s.md`, `Speech-RU-crib.md`, `Jury-QA.md` (all rewritten), `Jury-QA-RU.md` (new), `drill\DRILL-10min.md`, `drill\DRILL-20min.md`, `drill\RUBRIC.md`, `drill\MOCK-JUDGE-PROMPT.md` (all rewritten). `Paper.md` was not touched.

Rendered with `build_texts_v4.py --templates templates --out v4` (three renders in all; the last one is current): `speech\Speech-3min.md`, `speech\Speech-1min.md`, `speech\Speech-RU-crib.md`, `qa\Jury-QA.md`, `qa\Jury-QA-RU.md`, `demo\TRY-TO-CHEAT-30s.md`, `drill\DRILL-10min.md`, `drill\DRILL-20min.md`, `drill\RUBRIC.md`, `drill\MOCK-JUDGE-PROMPT.md`. Plus this report.

Scratch helpers (not in the kit): `make_bank.py` copies the 46 reference answers of `Jury-QA.md` word for word into the mock-judge template; `selfcheck.py` is the banned-word check. Both are in the session scratchpad.

## 2. Word counts and times (130 words per minute, the builder's count)

| Text | Spoken words | Time | Target |
|---|---|---|---|
| Speech-3min | 380 | 2:55 | 360 to 390 |
| Speech-1min | 127 | 0:59 | 120 to 130 |
| TRY-TO-CHEAT-30s | 60 | 0:28 | 65 at most |

The 3-minute speech was 389 words in the first render. I cut it to 380 to leave a few seconds for the three speaker handovers. Each slide gets about 35 spoken words, so the text is dense. "If time is short" names two cuts that save about 6 seconds.

## 3. What each file now holds

Tokens, in the TEAM.toml order: {{m1}} Sanzhar Kuralbay, {{m2}} Turatbek Yelzhan, {{m3}} Mukhametkaliev Akhmad. The templates write names only through tokens.

- Speeches: one `## Slide N · {{mN}} (proposal)` section per slide (1 to 11), spoken lines with `> `, cue lines start with "Cue:" (no square brackets), `@WORDS@`, and Sources with file and line. Proposed split: {{m3}} slides 1, 10 and 11; {{m1}} slides 2 to 7; {{m2}} slides 8 and 9. The 1-minute speech is proposed for {{m3}}.
- Try to cheat: Russian instructions as in v3, five English spoken lines: demo copy, change one number, run the check, rejected because the fingerprint does not match, put the sealed copy back, the real files were only read. Nothing comparative.
- Russian crib: what changed since v3, who speaks what, key phrases, 1-minute and 11-slide tables, the demo lines, the fallback, pronunciation hints, what not to say, `@COUNTS@`.
- Jury-QA (English): 46 questions in the brief's eight topic groups. All 33 of the package's questions are in it (the mapping is at the end of the file), merged with the v3 questions, traps and plain-word follow-ups. Every answer has 2 to 4 sentences and "Answers: {{mN}}". Questions 36 ("You have no result?") and 37 ("So which method is better?") have a 10-second and a 30-second version. The required hard questions: 9 (real engine) and 45 (is the AI doing the science). Sources give file:line for every answer and every number.
- Jury-QA-RU: the same 46 questions and answers in Russian, with the same numbers.
- Drills: 10 and 20 minutes with the new numbers and the 11 slides. The 20-minute drill adds a walk-through of slide 4 for the poster criterion. Result states and result slots are gone. The rubric follows the organizer's five criteria (p. 16 of the guideline): 1 to 10, times 2, out of 100. The mock-judge fact sheet holds only package facts. Team names and roles come in through tokens. The demo is described separately, from slide 9.

## 4. Where I departed from the package text, and why

| Place | Package text | Kit v4 text | Why |
|---|---|---|---|
| 3-min opening | "A search method can look better if it gets more simulation calls..." | "Four unfair ways make a tuning claim look good..." with the four answers | "better" is not allowed outside a quoted question; follows v4 slide 2 |
| 3-min and 1-min, loop | sentences about the legacy plot | dropped | there is no plot on the v4 slides; time |
| 3-min, loop | "The actuator clips the command, and the model receives it after a delay." | "the command is limited and delayed" | plain words, slide 4 label |
| 3-min, searches | "gain combinations", "refits where it samples using the top-ranked candidates" | "evenly spaced settings", "keeps its best tries and looks around them" | plain words, slide 5; the precise wording stays in Q13 |
| everywhere | "held-out", "reserved cases" | "unseen cases" | word rule of the brief |
| 3-min, checks | "three synthetic run pairs from two test fixtures, the input hashes matched..." | "Three paired synthetic runs repeated exactly." | slide 8 wording; "two test fixtures" is kept in Q29 |
| 3-min, checks | "verifier", "trusted manifest" | "file check", "fingerprint"; "trusted record" in the answers | plain words |
| 3-min close | "The next step is for the team to freeze the rules." | "Next, we follow that order once and report the outcome, whatever it shows." | slide 11 and the brief |
| 1-min | starts with the research question | starts with team, title as a direction, main line, then the question | the jury sees the big title first; same order as slide 1 |
| Q13 (package) | "What does held-out mean?" | Q18 "What are 'unseen cases'?" | word rule |
| Q16 (package) | "the lower median" | "the median" (fact sheet: "as the draft analysis defines it") | plain words; see section 6 |
| Q23 (package) | "reviewed history, replay and the people..." | "reviewed history, rerunning the frozen code, and the people..." | "replay" is banned; same meaning as Manuscript line 78 |
| Q24 (package) | "operator discipline" | "discipline and review" | plain words |
| Q26 (package) | "The held-out experiment is pending..." | merged into Q37 with the 10-second and 30-second answers | brief |
| Q27, Q31 (package) | "infrastructure-only path", "the protected period bars final experiments" | "we present the bench and its checks without the final experiment"; "our project rules also allow no final experiments in the days just before the competition" | brief: no jargon; no dates given |
| Q29 (package) | an instruction to the speaker | a real answer with role tokens | brief |
| Q30 (package) | names the tools and asks to confirm | "No. {{ai_tools}} Our project rules keep scientific decisions, the final test runs and every sign-off with the team members." | brief: the disclosure is the team's sentence |

The following v3 content was dropped because it is not in the 8 December package or is not part of this study:

- the fallback date "end of 3 December";
- "repository started 23 November";
- "the code counts every try";
- "test cases are created only after the attempt is logged";
- "four outcomes";
- the exploratory third search, harder model and plug-in bench. Q16 and Q43 now say "not part of this study".

The count of exact repeats is now given (three paired synthetic runs), as the package allows.

## 5. Questions for the team

1. Roles: fill `role` for each member in `_tools\TEAM.toml`. Q44 ("Who did what?") and slide 11 print `[role]` until then.
2. AI-tools sentence (`[disclosure] ai_tools` in TEAM.toml, one sentence, English). Suggested wording, based only on `01-Jury-materials\Manuscript.md` lines 100 to 102:
   "Claude assisted with editorial review, and Codex assisted with revising the materials and producing the PDFs; scientific decisions, final test runs and sign-offs are reserved for the team members."
   Open point: the package itself asks to confirm "any additional AI tools or assistance with code, tests, research or design". Claude agents also drafted the dashboard code and its tests and this presentation kit (slides, speeches, answers, handout), on written briefs. If the team wants the disclosure to be complete, add for example: "Claude also drafted the dashboard code, its tests and this presentation kit on our written briefs." The team decides. Q45 places the sentence right after "No.", so if the team adds the "reserved for the team members" clause, the last sentence of Q45 can go.
3. Who answers what (proposal): {{m1}} science and method, questions 1, 3 and 5 to 26; {{m2}} checks and dashboard, 27 to 35; {{m3}} opening, status, next steps, context and use, 2, 4, 36 to 43 and 45; everyone 44; anyone 46. This gives {{m1}} 24 answers. Change "Answers:" in the template if the roles end up different.
4. Who speaks which slides (proposal in the headings) and who gives the 1-minute speech ({{m3}}).

## 6. Not sure, please check

- Q38: "our project rules also allow no final experiments in the days just before the competition" is my plain wording for the package's protected period (Jury-Q-and-A line 78; the team-only amendment names 7 to 9 December). The science owner should confirm it.
- Q21 says "the median" where the package says "the lower median". If the science owner wants the exact term, put it back in Q21 and in the fact sheet.
- Q27: "331 automated tests passing" is from the 7 December engineering record (Manuscript line 68). It describes that revision, not necessarily today's code.
- The "Try to cheat" labels, the launch command and the URL are taken from v3 (`v3\demo\TRY-TO-CHEAT-30s.md`), because the dashboard brief keeps that screen unchanged. Check them against `v4\reports\dashboard.md`. The film narration in `demo\README.md` (from v3) ends with "This was a copy, and it is deleted", while the live script ends with "put the sealed copy back". Both are true to their screens, but the wording differs.
- Q12 (poster plot) assumes the v4 poster still shows the legacy disturbance plot. If it does not, the question will not come up.
- The new speech text reaches the speaker notes only when the deck is rebuilt (`build_deck_v4.py --speech ...\speech\Speech-3min.md`). I did not touch the slides.
- In the mock-judge fact sheet I wrote the model equation and the score with round brackets, x(k+1) and r(k). The package uses x[k+1], but square brackets would look like leftover placeholders to the bracket check.

## 7. Self-check of the rendered files (one run on the final render)

Searched for every banned word and code of the brief:
- "thrust", G0 to G4-I, M-codes, C-NN, [S], [F], T-XXX-NN, Tier, TRD, ADR, B2, CEM;
- held-out, "three pairs", winner, replay, "protected period";
- "both teammates", "two of us", "два участника";
- `[date`, `[IAE`, the result-slot names, "!";
- leftover tokens and markers, team names written outside tokens in the templates;
- any square bracket other than `[role]`, `[QR link]` and the AI-tools placeholder.

Result: 0 hits.

Hits that are left on purpose:
- Words from the brief's limited list ("better", "outperformed", "won") and "pre-registered" appear only inside quoted jury questions: Q26 and Q37, and the same in the drill files and the mock-judge bank. "better" also appears in two sentences that say no such claim is made: `qa\Jury-QA.md` line 3 and the mock judge's forbidden-claims list.
- The project's banned wording ("AI-powered", "machine learning" and so on) appears only in the do-not-say lists: crib line 137 and the mock judge's forbidden-claims line 91.
