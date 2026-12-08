# FusionMind: 3-minute speech with slides (v4)

**Words: 380 · Time at 130 words per minute: 2:55**

Only the lines that start with `>` are spoken. "Cue" lines say what to point at. The slide builder copies each section into the speaker notes of its slide.
Who speaks which slides is a proposal in each heading; the team decides. State of this text: the final comparison has not been run, and the speech says so.

## Slide 1 · Mukhametkaliev Akhmad (proposal)

> Hello. We are team FusionMind, from Kazakhstan. Our title names a long-term direction. This is one early step: a fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.

Cue: the panel "what we built", then the status line under it. Pause after "long-term direction".

## Slide 2 · Sanzhar Kuralbay (proposal)

> Four unfair ways make a tuning claim look good: more tries, a test seen before, the best of many runs, an edited file. Our answers: the same budget, separate unseen cases, one logged run each, and file fingerprints.

Cue: the left column, then the right column, row by row.

## Slide 3 · Sanzhar Kuralbay (proposal)

> Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen? Our hypothesis: a practically important reduction. It is untested, and the final comparison can reject it.

Cue: question, hypothesis, status, from top to bottom. Pause after the question.

## Slide 4 · Sanzhar Kuralbay (proposal)

> A PID controller with three settings adjusts its command from the measurement; the command is limited and delayed. A disturbance changes the state, and noise affects the measurement. No plasma, reactor or engine is simulated.

Cue: trace the loop with a finger: target, controller, limit and delay, model, output, and back through measurement.

## Slide 5 · Sanzhar Kuralbay (proposal)

> Grid search tries evenly spaced settings. Cross-entropy search keeps its best tries and looks around them. Both get the same budget, bounds, cases and score.

Cue: left panel, right panel, then the four "same" labels and the budget line under them. The dots are a sketch, not data.

## Slide 6 · Sanzhar Kuralbay (proposal)

> The order: freeze the rules, tune both searches, freeze the settings, then test once on unseen cases. Every attempt is recorded. Today the rules are drafted, not yet frozen.

Cue: the four steps from left to right, then the label "today: rules drafted, not yet frozen".

## Slide 7 · Sanzhar Kuralbay (proposal)

> Both tuned controllers face the same unseen cases. The score: the total gap between target and true state over the run. We report the median difference, its interval and every failure.

Cue: Pair, Score, Compare in turn. Do not read the formula aloud.

## Slide 8 · Turatbek Yelzhan (proposal)

> From 39 local packages, the Python environment was rebuilt offline; its record matched byte for byte. Three paired synthetic runs repeated exactly. The file check rejected a copy of a saved run with one added newline. All on one Mac.

Cue: the numbers 39, 3 and 1 in turn.

## Slide 9 · Turatbek Yelzhan (proposal)

> You can try it yourself: change one saved number in a demo copy of a practice run. The file check rejects it: the fingerprint no longer matches. The real files are only read.

Cue: if the jury agrees, show it now with `demo/TRY-TO-CHEAT-30s.md`. Otherwise offer it after the talk.

## Slide 10 · Mukhametkaliev Akhmad (proposal)

> Everything is built; the final comparison has not been run. Limits: one state, no units, no hardware data; unseen cases are kept apart by a procedure, not a lock.

Cue: the status list, then the limits.

## Slide 11 · Mukhametkaliev Akhmad (proposal)

> Next, we follow that order once and report the outcome, whatever it shows. A possible use: teaching fair comparison, still to be evaluated. Would you like to see how we pair cases, or why one added line changes the fingerprint?

Cue: stop after the question and wait for the answer.

## If time is short

Two cuts that keep the meaning, because both facts stay on the slides: the second sentence of slide 4 (disturbance and noise, 10 words) and "Every attempt is recorded." on slide 6 (4 words). Together about 6 seconds.

## Sources

Package of 8 December, folder `WISPO-December-08-baseline\`. Slide wording: kit v4, `_tools\build\text\slide-text.md`.

- Slide 1: the title names a direction; the main line: `01-Jury-materials\Manuscript.md` line 19.
- Slide 2: more calls and seen cases make a search look stronger: Manuscript.md line 21; attempts recorded: `01-Jury-materials\Jury-Q-and-A.md` line 61; files checked by fingerprint: Jury-Q-and-A.md line 59.
- Slide 3: question and hypothesis: Manuscript.md lines 25 and 27.
- Slide 4: the loop: `01-Jury-materials\Speaker-notes.md` line 33 and Manuscript.md line 35; three settings: Jury-Q-and-A.md line 31; nothing physical simulated: Manuscript.md line 19.
- Slide 5: the two searches and what they share: Jury-Q-and-A.md lines 25 and 27, Speaker-notes.md line 37.
- Slide 6: the order, and the rules still a draft: Manuscript.md lines 47 and 51, Speaker-notes.md line 37.
- Slide 7: paired cases, the score, what is reported: Jury-Q-and-A.md lines 37 to 43, Manuscript.md lines 53 and 55.
- Slide 8: 39 packages, byte-identical record, one Mac: `04-Team-only\December-07-Team-review\Engineering-evidence.md` line 5; three paired synthetic runs: same file, line 7; one added newline rejected: same file, lines 11 to 14.
- Slide 9: the demo steps: kit v4, slide 9; the recorded file check behind it: Engineering-evidence.md lines 11 to 16.
- Slide 10: what is built: Manuscript.md line 61; comparison not run: `01-Jury-materials\Abstract.md` line 15; limits: Manuscript.md lines 86 and 88, Jury-Q-and-A.md lines 55 and 61.
- Slide 11: next steps: Jury-Q-and-A.md line 71; possible use and the question to the judge: Speaker-notes.md line 45, Jury-Q-and-A.md line 17.
