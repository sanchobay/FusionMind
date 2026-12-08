# Brief: jury answers, Russian crib, drill sheets for kit v3 (agent name: `texts`)

You write texts only. No code changes in any repository, no git writes, no runs of the project's
programs, no browser, no PowerPoint. You need no lock.

First read `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` fully (sections 2, 3, 5 and 8
of its hard rules apply to you; where it says "your worktree", read "the files listed below").

## Where you may write (nothing else)

- `C:\Projects\FusionMind-presentation\v3\_tools\templates\Jury-QA.md` (new)
- `C:\Projects\FusionMind-presentation\v3\_tools\templates\Speech-RU-crib.md` (new)
- `C:\Projects\FusionMind-presentation\v3\_tools\templates\drill\` (new folder: `DRILL-10min.md`,
  `DRILL-20min.md`, `MOCK-JUDGE-PROMPT.md`, `RUBRIC.md`)
- `C:\Projects\FusionMind-presentation\v3\reports\texts.md` (your report) and
  `C:\Projects\FusionMind-presentation\v3\reports\texts-sources.md` (your source lines)
- scratch: `C:\Projects\FusionMind-presentation\v3\_tools\build\texts\`

Everything else is read-only for you, in particular `v3\speech`, `v3\qa`, `v3\drill` (they still hold the
version 2 files; the lead's build script overwrites them from the templates), versions 1 and 2, the
package and the repositories.

## What the kit is, and what changed in version 3

FusionMind is a school research project shown at the WISPO 2026 final. Version 3 of the presentation kit
reframes the main idea. Read these first, in this order:

1. `C:\Projects\FusionMind-presentation\v3\REFRAME.md` (the new main line, the spoken one-liner, the check).
2. `C:\Projects\FusionMind-presentation\v3\_tools\templates\Speech-3min.md` and `Speech-1min.md`
   (the new speeches: they are the canonical wording; your texts must agree with them word for word where
   they say the same thing).
3. `C:\Projects\FusionMind-presentation\v3\_tools\kit.py` (top docstring: the template language; the
   placeholders; `OUTCOME_SENTENCES`; `UNCLEAR_REASONS`; `apply_rule`).
4. `C:\Projects\FusionMind-presentation\qa\Jury-QA.md` (version 1: 16 answers, English and Russian) and
   `C:\Projects\FusionMind-presentation\v3\qa\QA-additions.md` (version 2 additions). These are your base:
   merge and revise them, do not start from zero.
5. `C:\Projects\FusionMind-presentation\v3\speech\Speech-RU-crib.md` (version 2 crib: the base for the new one),
   `C:\Projects\FusionMind-presentation\v3\drill\*.md` (version 2 drill sheets: the base for the new ones).
6. `C:\Projects\FusionMind-presentation\SOURCES.md` (facts F01..F43) and
   `C:\Projects\FusionMind-presentation\v3\SOURCES-v2.md` (facts N01..N09): where every claim comes from.
7. `C:\Projects\FusionMind-presentation\SANZHAR-BRIEF-RU.md`, `C:\Projects\FusionMind-prompts\review\FIXES-FOR-SANZHAR.md`
   (section with jury questions 19 to 34), the package
   `C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07\01-Jury-materials\Jury-Q-and-A.md`
   (the science owner's own 18 answers: build on them, do not contradict them).
8. Rules of the project for public wording: `C:\Projects\FusionMind-wt\feature\open-benchmark\docs\TRD.md`
   lines 341 to 401 (workflow, its limitation, the claims table) and `docs\ADR-004.md`.

The facts that are new in version 3:

- Main line: "A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked
  results and edited files." The bench answers four unfair ways to win a tuning comparison: more tries
  (answer: the same budget, enforced by the code), a test seen before (answer: unseen cases, used once;
  a procedure with an audit trail, not a lock), the best of many runs (answer: the final test runs once;
  every attempt is logged and a second run needs a written deviation), an edited result file (answer:
  fingerprints; the file check rejects a changed file).
- The honest limits: the safeguards are procedural (`docs/TRD.md` lines 370 to 373): they prevent accidental
  early access and make repeats visible; they do not prevent deliberate manual access. Someone who changes
  a result file AND rewrites the summary and the fingerprints passes the file check; the change history of
  the repository would still show the edit. Never say "cannot be cheated", "tamper-proof", "guarantees".
- "Try to cheat": on the dashboard a visitor changes one saved number in a demo copy of a practice run and
  runs the file check; the check rejects the file. The real result files are not touched. (The dashboard
  branch is being built now; describe the flow in these words, do not describe buttons.)
- Outside the planned comparison, as exploratory work on branches that are not merged yet: a documented way
  to plug in your own search method (practice cases only), a third search method (an exploratory
  Bayesian-optimization tuner: a Gaussian-process model with an expected-improvement rule), and a harder
  model (second order plus delay). Every output of these carries the label
  `exploratory · dev split · not evidence`. No statement about which search is better may be drawn from them.
- The final comparison may be run tonight by the science owner. So every text has five states:
  `pending` (no result; the state today) and four outcomes: `ce-better`, `grid-better`, `no-difference`,
  `unclear`. The outcome rule and its numbers: `kit.py`, function `apply_rule`, and the package file
  `05-G2-team-only\Recovered-approval-and-C20-attestation.txt` lines 21 to 32 (a rule PROPOSAL of
  2 December 2026: say "our rule, fixed before the test", never "approved" or "signed" in the pending state;
  in the pending state the rules are "written, not signed").
- Planned numbers (cases in the final test, tries per search) are still NOT stated in the pending state
  (see N09 in `SOURCES-v2.md`). In a result state use the placeholders only.

## The template language (your files are templates)

Whole-line markers, HTML comments:

```
<!-- if: pending -->
text shown while there is no result
<!-- end -->
<!-- if: result -->
text shown for any of the four outcomes
<!-- end -->
<!-- if: ce-better -->          (also: grid-better, no-difference, unclear; several names in one marker are allowed)
...
<!-- end -->
```

Blocks may be nested. Inside result blocks use these placeholders exactly (they are replaced by numbers):
`[n cases]` `[IAE diff]` `[CI low]` `[CI high]` `[failures C]` `[failures B]` `[date of test]` `[run id]`
`[margin]` `[failure cap]` `[unclear reason]`. C is cross-entropy search, B is the grid search, the
difference is cross-entropy minus grid (below zero favours cross-entropy). Never put a real or invented
result number anywhere. Other slots stay as they are: `[name]`, `[school, city]`, `[date from Sanzhar]`,
`[link TBD]`.

Keep the result-dependent parts small: most of each file is the same in all states.

## Deliverable 1: `templates\Jury-QA.md`

One merged file that replaces the version 1 file plus the version 2 additions.

- Keep the structure of version 1: a short "how to use" top, Part 1 "The eight hardest", Part 2, short
  follow-ups, "Words to keep out of every answer", "Sources". Each question: the English answer to say
  (40 to 70 words, spoken style, short sentences), then the Russian meaning for the owner (2 to 3 short
  lines), then who answers (Sanzhar: science, rules, statistics; Yelzhan: dashboard, design, demo), then
  the fact numbers.
- Revise every answer to the new framing. Where version 2 changed an answer (6 and 7), use the version 2
  wording as the base.
- Add these questions (place them where they fit; renumber):
  1. "What exactly does your bench catch, and what does it not catch?"
  2. "How does it stop cherry-picking?" (the four unfair ways and the answer to each)
  3. "What if I change the number and the fingerprint as well?" (the honest limit)
  4. "Can I test my own search method on your bench?" (the plug-in, practice cases only, exploratory)
  5. "Why only two search methods? Why not a modern one?" (the comparison is fixed to two on purpose;
     a third, exploratory search exists outside it; no claim from it)
  6. "Your model is very simple. Did you try a harder one?" (exploratory second-order model, illustration only)
  7. "Which search is better?" (five states)
  8. "How big is the difference, and how sure are you?" (result states: the median difference, the 95%
     interval, the margin, failed runs; pending: nothing to report yet)
  9. For `grid-better`: "The simple grid won. Is the project a failure?"
     For `no-difference`: "No difference. So what did you achieve?"
     For `unclear`: "Why can you not name a winner?"
     For `ce-better`: "Does this mean cross-entropy search is better in general?" (no: one model, one
     score, one budget)
  10. "Was the test really run only once? How do we know?" (the attempts log; pending: it has not been run)
  11. "Who checked the result?" (result states only; say that the science owner ran the project's checks;
      do not invent names or approvals: use "our science owner, Sanzhar")
- "Where is the AI?": the only allowed sentence is "In this project, the title's 'AI-driven optimization'
  refers to derivative-free optimization-based controller tuning." In the pending state add that the tuning
  is implemented and its evaluation on unseen cases has not been run; in a result state add that it was
  evaluated once, on unseen cases. Never call anything "AI" elsewhere. The exploratory Bayesian tuner is not
  called "AI" or "machine learning".
- No internal codes anywhere (see AGENT-RULES section 5). No "three pairs" and no count of matched pairs
  (not confirmed: N05). No date for the final test in the pending state (N04).
- "Words to keep out": update the list (add: "tamper-proof", "cannot be cheated", "guarantee", "winner" in
  the pending state, "AI" outside the one sentence, "thrust" and "Mars" as claims: the dashboard now says
  "output", and the Mars picture is labelled "Illustrative example. The mission is not simulated; only the
  controller's response is real.").

## Deliverable 2: `templates\Speech-RU-crib.md`

The crib for Yelzhan, in short plain Russian (he reads it himself; jury-facing phrases stay in English).
Base: the version 2 crib. It must follow the NEW speeches slide by slide (10 slides; slide 2 is now "the
problem: four unfair ways to win", slide 8 is "Try to cheat", slide 9 is status or result, slide 10 has the
three exploratory items). Keep: the phrases that must not be skipped, the per-part table for the 1-minute
speech, the per-slide table for the 3-minute speech, hard words with pronunciation, what not to say, what to
do when lost. Replace the old live-illustration section by a short section on "Try to cheat" (what to say,
what to do if the dashboard does not start: the film `video\Fallback-dashboard-tamper-only.mp4`, or the
offline page of the package, screen "Artifact integrity", which shows a recorded check). Result states: a
short table "how to read slide 9 aloud" for each outcome, and how to say a number below zero.
Do not state word counts or times: write the marker line `@COUNTS@` once where the crib talks about tempo
(the lead's script replaces it).

## Deliverable 3: `templates\drill\` (four files)

Update the version 2 drill sheets to the new framing: the fact sheet inside `MOCK-JUDGE-PROMPT.md` (it must
state the state of the result: use the template markers), the question lists of the two drills (add the new
hard questions), the rubric (add: says the limit of the file check honestly; names no winner without a
result; in a result state reads the numbers correctly and stays inside "tracking error only"). Keep them
short. Same language as the version 2 files.

## Sources

Every number and every factual claim must trace to a file and a line. Reuse the fact numbers F.., N.. where
the fact is unchanged. For every NEW fact write a line in `reports\texts-sources.md` in exactly this form,
so that the lead's script can check it:

```
### T01 · short name of the fact
Used in: where
- `main: docs/TRD.md:372` — “words copied from that line”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:23` — “words copied from that line”
```

Labels: `main` = the repository at `origin/main` (read it through the worktree
`C:\Projects\FusionMind-wt\feature\open-benchmark`, which is at that commit), `package` = the package folder,
`kit` = `C:\Projects\FusionMind-presentation` (version 1), `v3` = `C:\Projects\FusionMind-presentation\v3`.
The quoted words must be an exact substring of the cited line (use “ ” quotes around them). The lead already
has these facts (cite them by number, do not redefine): V01 the contribution line (`v3: REFRAME.md`),
V02 four unfair ways and the answer to each, V03 a second run shows in the log, V04 try to cheat,
V05 the outcome rule, V06 the numbers of the final test (`result-slots/RESULT.toml`), V07 open bench, third
search and harder model are exploratory and on branches.

## Style

English for everything the jury hears: plain, adult, calm, short sentences, no filler, no emoji, no
exclamation marks, no rhetorical flourishes. A non-specialist must follow every answer. Russian for the
owner: short and plain, no bureaucratic words, no English terms where a Russian word exists.

## Check before you finish

- Render check by eye: every `<!-- if: ... -->` has its `<!-- end -->`; block names are only `pending`,
  `result`, `ce-better`, `grid-better`, `no-difference`, `unclear`.
- You can run the renderer on your files (it only reads them):
  `C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B -c "import sys; sys.path.insert(0, r'C:\Projects\FusionMind-presentation\v3\_tools'); import kit, pathlib; t = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'); [print(s, len(kit.render(t, kit.preview_state(s)))) for s in kit.STATES]" <file>`
  (set `PYTHONDONTWRITEBYTECODE=1`; write longer scripts to your scratch folder with the Write tool).
- Grep your files for banned words and internal codes (AGENT-RULES section 5) and for digits that are not
  sourced.
- The pending state must contain no placeholder from the list above and no statement about which search is
  better.

## Report

`reports\texts.md`: what you wrote, what you changed against versions 1 and 2 (short list), open questions
for the science owner, anything you could not source. End with "Human decisions: unchanged, pending human
sign-off".
