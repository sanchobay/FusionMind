# FusionMind: 3-minute speech with slides (v4)

**Words: 347 · Time at 130 words per minute: 2:40**

Only the lines that start with `>` are spoken. "Cue" lines say what to point at. The slide builder copies each section into the speaker notes of its slide.
Who speaks which slides is a proposal in each heading; the team decides. State of this text: the final comparison is pending, and the speech says so.

## Slide 1 · Mukhametkaliev Akhmad (proposal)

> Hello. We are team FusionMind, from Kazakhstan. If someone says their tuning method beats yours, how would you check? We built a fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model. Our title names the long-term direction; this is one early step.

Cue: pause after the question, then the panel "what we built" and the status line under it.

## Slide 2 · Sanzhar Kuralbay (proposal)

> Four shortcuts make a tuning claim look good. Our answers: the same budget, separate unseen cases, every attempt logged, and file fingerprints.

Cue: the left column while you say the first sentence, then the right column, row by row.

## Slide 3 · Sanzhar Kuralbay (proposal)

> Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen? The decision rule is fixed before tuning. The comparison is pending.

Cue: pause after the question. The sentence on the planned test stays on the slide word for word; do not read it aloud.

## Slide 4 · Sanzhar Kuralbay (proposal)

> A PID controller with three settings adjusts its command from the measurement; the command is limited and delayed. No plasma, reactor or engine is simulated.

Cue: trace the loop with a finger: target, controller, limit and delay, model, output, and back through measurement.

## Slide 5 · Sanzhar Kuralbay (proposal)

> Grid search tries evenly spaced settings. Cross-entropy search keeps its best tries and looks around them. Both get the same budget, bounds, cases and score.

Cue: left panel, right panel, then the four "same" labels and the budget line under them. The dots are a sketch, not data.

## Slide 6 · Sanzhar Kuralbay (proposal)

> The order: freeze the rules, tune both searches, freeze the settings, then test once on unseen cases. Today the rules are drafted, not yet frozen.

Cue: the four steps from left to right, then the label "today: rules drafted, not yet frozen".

## Slide 7 · Sanzhar Kuralbay (proposal)

> Both tuned controllers face the same unseen cases. The score: the total gap between target and true state over the run. We report the median difference, its interval and every failure.

Cue: Pair, Score, Compare in turn. Do not read the formula aloud.

## Slide 8 · Turatbek Yelzhan (proposal)

> 331 automated tests passed. 3 test runs, each repeated, matched to the byte. The file check rejected a copy of a saved run with one added newline. All on one Mac.

Cue: the numbers 331, 3, 1 and 1 in turn.

## Slide 9 · Turatbek Yelzhan (proposal)

> On a demo copy of a practice run, the unchanged file matches. Add one newline, and the file check rejects it: the fingerprint no longer matches. The real files are only read.

Cue: if the jury agrees, show it now with `demo/TRY-TO-CHEAT-30s.md`. Otherwise offer it after the talk.

## Slide 10 · Mukhametkaliev Akhmad (proposal)

> Everything is built; the final comparison is pending. Limits: one state, no units, no hardware data; unseen cases are kept apart by a procedure, not a lock.

Cue: the status list, then the limits.

## Slide 11 · Mukhametkaliev Akhmad (proposal)

> Next, we follow that order once and report the outcome, whatever it shows. A possible use: teaching fair comparison, still to be evaluated. Would you like to see how we pair cases, or why one added line changes the fingerprint?

Cue: stop after the question and wait for the answer.

## If time is short

The text is already cut to leave a margin at a calm pace (about 120 words a minute). If it still runs long: on slide 11, drop "A possible use: teaching fair comparison, still to be evaluated." (10 words); it stays on the slide. Time the talk with a stopwatch and write the real time here.

## Sources

Sanzhar's package of 8 December, version b, folder `sanzhar-2026-12-08b\big\FusionMind-Final-Team-Review\`: Manuscript.html (`03-Manuscript\source\`), Abstract.md (`04-Abstract-250-words\source\`), Proposed-offline-wording.md, Verification-report.md. "Old package": the earlier package of 8 December, folder `WISPO-December-08-baseline\`. Slide wording: kit v4, `_tools\build\text\slide-text.md`.

- Slide 1: the title names a direction; the main line: Manuscript.html line 108; Abstract.md line 14.
- Slide 2: more calls and reused cases make a search look stronger: Manuscript.html line 109; attempts recorded: Manuscript.html line 253; files checked by fingerprint: Manuscript.html line 241.
- Slide 3: the question: Manuscript.html line 119; what the planned comparison asks, word for word: Proposed-offline-wording.md line 19 (the manuscript's own wording: Manuscript.html line 120).
- Slide 4: the loop: Manuscript.html lines 125 and 157; three settings: old package, `01-Jury-materials\Jury-Q-and-A.md` line 31; nothing physical simulated: Manuscript.html line 108.
- Slide 5: the two searches and what they share: Manuscript.html line 161; Abstract.md line 14.
- Slide 6: the order: Manuscript.html lines 171 and 200; the rules still a draft: Manuscript.html line 214.
- Slide 7: paired cases, the score, what is reported: Manuscript.html lines 171, 203 and 204.
- Slide 8: 331 tests: Manuscript.html line 220; one Mac and macOS build: Manuscript.html lines 234 and 241; 3 synthetic run pairs: Manuscript.html lines 104 and 235; one added newline rejected: Manuscript.html line 236.
- Slide 9: the demo steps: kit v4, slide 9; the recorded file check behind it: Manuscript.html line 236; old package, Engineering-evidence.md lines 11 to 16.
- Slide 10: what is built: Manuscript.html line 263; comparison pending: Manuscript.html line 104, Abstract.md line 18; limits: Manuscript.html lines 252 and 253.
- Slide 11: next steps: Manuscript.html line 200; possible use: Manuscript.html line 109; the question to the judge: old package, `01-Jury-materials\Speaker-notes.md` line 45.
