# Report of helper `texts` (task WIS-13, brief `_tools/briefs/texts.md`), 2026-12-08

Stopped by the lead at 17:21 (model budget), before the work was complete. State at 17:13:
the jury answers and the sources file are complete and checked; the Russian crib is a complete draft,
checked by script but not read by eye in rendered form. Added at 17:16: a draft of the rubric.
**The other three drill sheets (`MOCK-JUDGE-PROMPT.md`, `DRILL-10min.md`, `DRILL-20min.md`) are not written.**

## 1. Files written

| File | State |
|---|---|
| `v3\_tools\templates\Jury-QA.md` | complete, checked (section 2) |
| `v3\reports\texts-sources.md` | complete: facts T01 to T13, 67 references, every quote found by the lead's checker |
| `v3\_tools\templates\Speech-RU-crib.md` | complete draft; first line says "DRAFT, not checked": remove it after reading the rendered text |
| `v3\_tools\templates\drill\RUBRIC.md` | draft; first line says "DRAFT, not checked"; the v2 rubric with criterion 2 rewritten per state, the "(about 100 words)" note dropped; not read by eye after writing |
| `v3\_tools\templates\drill\MOCK-JUDGE-PROMPT.md`, `DRILL-10min.md`, `DRILL-20min.md` | NOT written (section 4 says how I planned them) |
| `v3\_tools\build\texts\check_texts.py` | scratch checker (read-only on its inputs) |
| `v3\_tools\build\texts\render\Jury-QA.<state>.md` | scratch: the answers rendered for the five states |

Nothing else was written. No git command that writes was run. No program of the project was run.
Nothing under `results/` was opened.

## 2. Checks I ran, with the results I saw

Interpreter: `C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B`, `PYTHONDONTWRITEBYTECODE=1`.

1. `check_texts.py Jury-QA.md` (my scratch script; renders with `kit.render(kit.preview_state(s))`):
   `markers: 45 if, 45 end`; block names only `pending`, `result` and the four outcomes; questions 1..23
   in every state; words per spoken answer between 42 and 68 in every state (limit 40 to 70; a placeholder
   counted as one word, `[unclear reason]` as its longest sentence); no placeholder in the pending state;
   no banned word or internal code in any spoken line or "Say" cell; `problems: 0`.
2. `check_texts.py Speech-RU-crib.md`: `markers: 36 if, 36 end`; five states render; no placeholder in
   the pending state; `problems: 0`. The script does not judge the Russian text.
3. The lead's `check_sources_v3.py` (read-only): `reports/texts-sources.md: facts 13, references 67,
   with a quote 67`, no MISSING FILE, NO SUCH LINE or NOT FOUND line for my file. (The run printed
   `problems: 42`; all 42 were `CITED BUT NOT DEFINED P..` from `paper/FusionMind-paper.md`, another
   helper's file.)
4. Read by eye: the rendered pending answers (top, headings); the list of words "AI", "best", "better",
   "optimization", "simulate", "win" in spoken text. Each use is intended: "AI" only in the one allowed
   sentence (answer 4) and in "AI assistants" (answer 8, see section 5, point 3).

5. `check_texts.py drill/RUBRIC.md` (17:16): `markers: 2 if, 2 end; block names: ['pending', 'result']`;
   five states render (pending 4401 characters, each result state 4570); `problems: 0`. The script finds
   no spoken lines in a rubric, so this run shows only that the markers balance and no fact number is undefined.

Not checked: the rendered rubric by eye; the rendered crib by eye; the Russian lines against the English ones sentence by sentence;
the "Say" cells of the short tables for length.

## 3. What changed against versions 1 and 2

- One file replaces `qa/Jury-QA.md` (v1) and `QA-additions.md` (v2). 23 questions (v1: 16), numbered the
  same in every state. Order per question, as the brief says: English answer, Russian line, who answers,
  fact numbers.
- Questions 1 and 9 change with the state. 1: "Why is there no final result?" (pending) or the outcome
  question (four variants). 9: "Then why present a project without a result?" (pending) or "Who checked
  the result?" (result). Their headings sit inside the blocks, directly under the Part headings, so that
  `kit.slot_regions` labels them "Part 1 ..." and "Part 2 ...".
- New questions from the brief: 1 (outcomes), 2, 6, 7, 9 (result), 12, 14, 15, 17, 19, 20. Version 1
  answers kept and revised: 3, 4, 5, 8, 10, 11, 13, 16, 18, 21, 22, 23.
- Answer 4 ("Where is the AI?") now starts with the one allowed sentence, word for word.
- Answer 1 (pending) lost "Building and checking the test bench took the time we had": it was never
  confirmed by the science owner (v1 check list, point 10).
- Short follow-ups: two tables ("Traps", "Plain words"), 15 + 15 rows in the pending state. New rows:
  "dev split" (plain words, as the lead asked), "exploratory", "cherry-picked", fingerprint, failed run,
  median, "cannot be cheated", "Did I just change your real results?", the third search, test seeds.
- "Words to keep out": the additions the brief lists.
- A new section "Check with Sanzhar before use", different for pending and for a result.
- Crib: follows the 10 slides of the trimmed speeches (read again at 16:55); "Try to cheat" replaces the
  live illustration (lines copied from `TRY-TO-CHEAT-30s.md` and `video/VIDEO-NOTES.md`); a table "how to
  read slide 9 aloud" per outcome; no word counts or times, one `@COUNTS@` line.

## 4. What is left, in this order

1. Read the rendered crib (pending and one result state), fix what reads badly, remove its first line.
2. Read the draft `templates\drill\RUBRIC.md` against `v3\drill\RUBRIC.md` and the brief, then remove its
   first line. What the draft changes: criterion 2 has a pending block ("names no winner", "says the limit
   of the file check honestly") and a result block ("reads the result as it is written", "stays inside
   'tracking error only'"), each with its own cap line. Criteria 1, 3, 4, 5 and the total table are the v2
   text. To decide: whether "under 45 seconds" in criterion 3 should stay.
3. Write `templates\drill\MOCK-JUDGE-PROMPT.md` from the v2 file: fact sheet with state markers (pending:
   no result; result: outcome sentence and placeholders), reference answers copied word for word from the
   new `Jury-QA.md` (a script should compare them in every state), forbidden claims and trap list updated
   from "Words to keep out" and the "Traps" table, the "live illustration" step replaced by a walk through
   "Try to cheat" with the interruption "So it cannot be cheated?". Do not state the speech length as a
   number that can go stale.
4. Write `DRILL-10min.md` and `DRILL-20min.md` from the v2 files: new question numbers (must-ask: 1, 2,
   4, 6, 7, 10; Sanzhar: 4, 5, 11, 12, 14 to 19 and the result variants of 1, 2, 9; Yelzhan: 3, 6, 7, 10,
   13, 20; any teammate: 9 pending, 21, 22, 23; everyone: 8), good-round criteria from the rubric,
   pointers to `qa/Jury-QA.md`, no dates in file-name examples.
5. Run `check_texts.py` on the four files; run the lead's `check_sources_v3.py` again.

## 5. Open questions for the science owner

1. Answer 4 in the pending state. `docs/ADR-004.md:8` and `docs/TRD.md:396` allow the sentence about the
   title "only after C is evaluated". The brief asks for it in the pending state too. The answer says the
   sentence and then "today this part of the title is a planned step". His yes is needed.
2. A result this week. The team's plan has no test runs in the protected days
   (`docs/IMPLEMENTATION_PLAN.md:32`, `:68`, `:185`). If the test is run now, the jury may ask "why now,
   was it rushed?". The answers have no sourced reply; the result version lists it as point 8 to agree.
3. Answer 8 keeps "We used AI assistants" (v1 wording, an honest disclosure about tools). It is the only
   use of "AI" outside the allowed sentence. Accept or reword.
4. Result states assume facts only he can confirm: one attempt in the log, rules signed before tuning,
   who ran the two checks, a teammate's review of each step, tuning run once with one seed, "our own
   record, not an outside registry". They are listed at the end of the answers.
5. Why this margin and this limit on failed runs (the package asks humans to record the reason,
   `Recovered-approval-and-C20-attestation.txt:35`): no answer in the file.
6. Answer 15 with a result ends "How exact this interval is for our design has not been shown" (from
   "No demonstrated power or coverage for this design", same file, line 16). Keep or drop.
7. Still open from version 1: "The bench is built"; the rules for AI assistants are marked "proposed";
   repeating the runs on a second computer as a plan; the count of matched pairs (N05); "Kazakhstan";
   names, roles, school.

## 6. Not sourced, or sourced weakly

- T10 (exploratory work) and T11 ("output", the Mars label) cite helper reports, briefs and the task
  file, not committed code. I did not run the dashboard. The fact of record for the exploratory work is V07.
- T10, T11, T12 and T13 cite files inside `v3` whose line numbers can still move (`reports/explore.md`,
  `reports/openbench.md`, `_tools/kit.py:139`, `video/VIDEO-NOTES.md`, the briefs). Run the checker again
  after any edit of those files.
- Answer 17: "a more advanced method would add complexity" is the project's reason for one named method
  (`docs/ADR-006.md:171`), generalised in plain words.
- The follow-up "What does 'cherry-picked' mean?" and answer 22 ("What did you learn?") are wording, not
  facts with a line.
- The fallback film in `v3\video` is the version 2 recording of the old screen (old labels on screen).

## 7. Human decisions

Human decisions: unchanged, pending human sign-off

## texts-2

Helper `texts-2` (brief `_tools/briefs/texts-2.md`), 2026-12-08, 17:18 to 17:30. Sections 1 to 7 above are by `texts`
and unchanged. Section 4 ("What is left") is now done, except the build of the kit, which is the lead's job.

### Files

| File | What happened |
|---|---|
| `v3\_tools\templates\Speech-RU-crib.md` | M: line "DRAFT, not checked" removed; 5 fixes (below) |
| `v3\_tools\templates\drill\RUBRIC.md` | M: line "DRAFT, not checked" removed; 3 fixes (below) |
| `v3\_tools\templates\drill\MOCK-JUDGE-PROMPT.md` | A: new, generated (below) |
| `v3\_tools\templates\drill\DRILL-10min.md` | A: new, from the v2 file |
| `v3\_tools\templates\drill\DRILL-20min.md` | A: new, from the v2 file |
| `v3\reports\texts.md` | M: this section appended |
| `v3\_tools\build\texts2\` | scratch: `render_all_states.py` (calls the lead's `build_texts.render_all` for the five states into `kit-<state>\`), `make_mock_judge.py`, `mock-judge-src.md`, `*.out.txt` (check outputs) |

`Jury-QA.md` is not changed: no check showed an error in it. Nothing else was written. No git command, no
`make_kit.ps1`, no install, no network. Nothing under `results/` was opened.

### What I changed and why

Crib (rendered and read for pending and `unclear`; cues checked against the slide texts in `build\lead\text-pending`,
`text-no-difference` and the pictures of slides 2, 3, 5):

1. 1-minute table, part 6, result: the `unclear` speech has no median and no interval (`Speech-1min.md` line 43), so the
   old meaning "Дальше итог, медиана разницы и интервал" was wrong there. Split into a row for three outcomes and a
   row for `unclear`.
2. Part 3 meaning: added "на модели из одного уравнения" (the speech says "on a one-equation model").
3. The cue after the 1-minute speech now says what `Speech-1min.md` line 46 says ("If the jury has time after this").
4. Change list: "вместо слова «thrust»" reworded (a banned word outside a list of words not to say).
5. Pronunciation of "interval": "Интервл".
6. The DRAFT line.

Kept after checking: same 10 slides, same order, every key phrase word for word in the speeches (all five states);
slide cues match the slides (digits 1 to 4 on slide 2, sliders P, I, D on slide 3, the "=" sign on slide 5, the margin
printed on slide 9 for `no-difference`). The fallback film's first sentence in the crib ("This is a recording of the
same check, on practice data.") is the sourced one (T13, `video/VIDEO-NOTES.md:22`); `TRY-TO-CHEAT-30s.md` line 37
has a shorter form. Both are true; I did not edit that template (not mine).

Rubric (rendered and read for pending and `grid-better`):

1. DRAFT line removed. Criterion 2 per state is as `texts` wrote it and matches the brief.
2. "under 45 seconds" in criterion 3 stays: `Jury-QA.md` "How to use" says "One answer takes no more than 45 seconds",
   and both drills give 45 seconds per answer.
3. Criterion 4: "the log of attempts" added to the mechanisms (V03).
4. Two uses of "first" (a banned word, inherited from v2) reworded: criterion 3 score 3, and the "below 2.5" row.

`MOCK-JUDGE-PROMPT.md`: the question bank (23 questions), the short questions ("Plain words" table) and the trap list
("Traps" table) are generated by `make_mock_judge.py` from `Jury-QA.md` rendered in each state; variants that are the
same in several states are written once, in one block. The rest is hand-written in `build\texts2\mock-judge-src.md`
(fact sheet with state blocks, forbidden claims per state, rubric per state, plans). The live illustration is replaced
by a walk through "Try to cheat" with the interruption "So it cannot be cheated?". No speech length. Plan for 10
minutes: question 3 or 11, question 1 or 10 (v2: 1 or 7, 4 or 6). Plan for 20 minutes: 1, 2, 4, 6, 7, 10. A Russian
source line (F, N, V, T numbers) sits above the paste line, so the juror does not see it.
**If `Jury-QA.md` changes, run `make_mock_judge.py build` again** (it rewrites the template from `mock-judge-src.md`
and compares every reference with the answers); a hand edit of the template is lost on the next run.

Drills: new question numbers, "Try to cheat" in place of the live illustration (with the fallbacks of the crib), the
speech target is "not longer than the time at the top of `speech/Speech-1min.md`" (no stale numbers), file-name
examples without dates (`drill/round1.md`), `qa/QA-additions.md` dropped, good-round criteria per state from the rubric.
One deviation from section 4, point 4: the "who answers" table follows the `Answers:` lines of `Jury-QA.md`, which
differ from the list there in three places: question 1 pending is Yelzhan (`Jury-QA.md` line 44), question 2 pending
is anyone (line 90), question 10 with a result is Sanzhar while Yelzhan shows the file check (line 219).

### Checks, with the output I saw

Interpreter `scratch\venv\Scripts\python.exe -B`, `PYTHONDONTWRITEBYTECODE=1`. Final runs, after the last edit:

1. `make_mock_judge.py build` (word-for-word compare, every state):
   `-- pending: questions 23 of 23 equal: 23; rows 27 of 27; missing 0; extra 0`; the same line for `ce-better`,
   `grid-better`, `no-difference`, `unclear` with `rows 28 of 28`; `word-for-word problems: 0`.
2. `build\texts\check_texts.py` on the crib and the four drill files: `markers: 38 if, 38 end` (crib),
   `2 if, 2 end` (RUBRIC), `59 if, 59 end` (MOCK-JUDGE-PROMPT), `8 if, 8 end` (DRILL-10min), `6 if, 6 end` (DRILL-20min);
   all five states render for each file; `problems: 0` for each; `==== total problems: 0`.
3. `check_sources_v3.py` (read-only): `SOURCES-v3.md: facts 8, references 44, with a quote 43`;
   `reports/texts-sources.md: facts 13, references 67, with a quote 67`; `(no file yet: reports/paper-sources.md)`;
   42 lines `CITED BUT NOT DEFINED  P01` to `P42 in ['paper/FusionMind-paper.md']` (paper helper); notes
   `T04 is cited in no deliverable yet`, `T07 ...`, `T12 ...`; `problems: 42`. No other problem. The checker skips
   `_tools/`, so it reads the kit folders, which still hold version 2 texts; the templates cite T04, T07 and T12. After a
   pending build the crib cites T04 and T12; T07 is cited only in result-state text, so that note may stay.
4. `scan_words.py` on the five files: `hits: 23` (group 1), `hits: 14` (group 2), `banned hits to look at: 37`. Every hit
   read: group 1 is the list of banned words in the crib (line 227) and in "Forbidden claims" (MOCK line 141), plus two
   juror trap questions (MOCK 353, 357). Group 2: lists of words not to say (crib 225, 229; MOCK 143, 160), trap
   questions (MOCK 47, 359, 361; DRILL-20min 30, the juror's interruption), overclaim examples in the rubric's score-2
   rows (RUBRIC 29, 42), and `MOCK / wording pending` twice (DRILL-10min 5, DRILL-20min 5): the rule matches the file
   name `MOCK-JUDGE-PROMPT.md`, which `build_texts.py` sets. Not wording; left as is. Fixed from the scan: "thrust" in
   the crib's change list. Group 3 (to read) read for the crib and the hand-written parts: every "better", "winner",
   "best" is a negation, a method description, or inside the `grid-better` block.

### Not done, limits

- The kit is not built (the lead's job). My renders are in `build\texts2\kit-<state>\`, made with the lead's
  `build_texts.render_all`, so `@COUNTS@` is filled as in the kit.
- The checkers do not judge Russian. I read by eye: the crib (pending, `unclear`), the rubric (pending, `grid-better`),
  the mock prompt (pending, `unclear`), DRILL-20min (pending), DRILL-10min (`no-difference`).

### Open questions

1. The two scan hits on the file name `MOCK-JUDGE-PROMPT.md`: keep, or rename the file in `build_texts.py` (lead's file).
2. Align the fallback sentence of `TRY-TO-CHEAT-30s.md` line 37 with the crib, if wanted.
3. The result-state fact sheet of the mock prompt repeats claims of `Jury-QA.md` that wait for the science owner
   ("Check with Sanzhar before use", points 1 to 4: one attempt in the log, rules signed before tuning, who ran the two
   checks, a teammate's review). The open questions of section 5 above apply to it unchanged.

Human decisions: unchanged, pending human sign-off
