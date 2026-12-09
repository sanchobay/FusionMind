# FusionMind: 3-minute speech with slides (v3)

@WORDS@

Only the quoted lines are spoken. Lines in square brackets are cues: what to show.
The same text is in the speaker notes of `slides/FusionMind-WISPO-v3.pptx`, slide by slide.
<!-- if: pending -->
State of this text: no result yet. The final comparison has not been run.
<!-- end -->
<!-- if: result -->
State of this text: the final test was run on [date of test] (run `[run id]`).
Numbers take longer to say than the count shows: allow about five seconds more.
<!-- end -->

## Slide 1 · Title

> Hello. We are team FusionMind from Kazakhstan. Our title names a long-term direction. What we built is one early step: a fair, checkable comparison of two ways to tune a controller. It is built to catch results chosen afterwards because they look good, and edited files.

## Slide 2 · The problem

> Anyone can claim that their search method wins. There are four unfair ways to win: more tries, a test seen before, the best of many runs, or an edited result file. Our test bench has an answer to each.

## Slide 3 · The question

> A controller keeps a value on target. It has three settings, and a computer can search for good ones. Which search finds better settings: a plain grid, or cross-entropy search?

## Slide 4 · The model

> The model is small on purpose. The controller compares target and measurement and sends a limited, delayed command. One equation does the rest. No plasma, reactor or engine is simulated.

## Slide 5 · Two searches, same budget

> Against more tries: the same budget. The grid tries evenly spaced settings. Cross-entropy search tries a group, keeps the best, and looks around them. Both get the same number of tries, the same inputs and the same score.

## Slide 6 · Rules before results

<!-- if: pending -->
> Against a test seen before and the best of many runs: the order. Rules are fixed before tuning. Settings are fixed before the final test. The test runs once, on cases no method has seen. A second run would show in the log.
<!-- end -->
<!-- if: result -->
> Against a test seen before and the best of many runs: the order. Rules were fixed before tuning. Settings were fixed before the final test. The test ran once, on cases no method had seen. A second run would show in the log.
<!-- end -->

## Slide 7 · Three checks already work

> Three checks work today. 331 automated tests pass. On the same computer, repeated synthetic runs give identical files. And a changed file is caught.

## Slide 8 · Try to cheat

> You can try that last check yourself. On our dashboard, change one saved number in a demo copy of a practice run. The file check rejects the copy: it no longer matches its fingerprint. It takes thirty seconds.

[If the jury agrees, do it now: see `demo/TRY-TO-CHEAT-30s.md`. Otherwise offer it after the talk.]

## Slide 9 · Where it stands

<!-- if: pending -->
> The status: the bench is built. The rules are written but not signed, so the final comparison has not been run. We did not rush it: rules chosen after a result would mean little. Today we show a method you can check, not a winner.
<!-- end -->
<!-- if: ce-better -->
> The result, on [n cases] unseen cases. Cross-entropy search gave lower tracking error than the equal-budget grid search. The median difference is [IAE diff]; the 95% interval runs from [CI low] to [CI high]. Failed runs: [failures C] for cross-entropy search, [failures B] for the grid. This is tracking error on a one-equation model, nothing more.
<!-- end -->
<!-- if: grid-better -->
> The result, on [n cases] unseen cases. The equal-budget grid search gave lower tracking error than cross-entropy search. The median difference is [IAE diff]; the 95% interval runs from [CI low] to [CI high]. Failed runs: [failures C] for cross-entropy search, [failures B] for the grid. The simpler search did better here, and we say so.
<!-- end -->
<!-- if: no-difference -->
> The result, on [n cases] unseen cases. We found no practical difference in tracking error between the two searches. The median difference is [IAE diff]; the whole 95% interval, from [CI low] to [CI high], is inside our margin. Failed runs: [failures C] for cross-entropy search, [failures B] for the grid. No difference is also a result.
<!-- end -->
<!-- if: unclear -->
> The result, on [n cases] unseen cases. It does not settle the question. [unclear reason] The median difference is [IAE diff]; the 95% interval runs from [CI low] to [CI high]. Failed runs: [failures C] for cross-entropy search, [failures B] for the grid. By rules fixed in advance, we name no winner.
<!-- end -->

## Slide 10 · What comes next

<!-- if: pending -->
> Next, we sign the rules, tune both searches once and run the final test once. We will report the outcome, whatever it is. After that the bench opens: you can plug in your own search. A third search method and a harder model are started, as exploratory work. Thank you.
<!-- end -->
<!-- if: result -->
> The comparison is done, in the order we fixed. Next, the bench opens: you can plug in your own search. A third search and a harder model are started as exploratory work, not evidence. Thank you.
<!-- end -->

## How to say the numbers

<!-- if: pending -->
There are no result numbers in this version. Say "331" as "three hundred thirty-one".
<!-- end -->
<!-- if: result -->
Say "331" as "three hundred thirty-one". Say a value below zero as "minus zero point eight three". Say "95%" as "ninety-five percent". Read the numbers slowly and stop for one breath after the outcome sentence.
<!-- end -->
<!-- if: unclear -->
If the interval has no lower or upper end, do not read it as a range. Say: "the 95% interval has no lower end" (or "no upper end").
<!-- end -->

## Things that wait for Sanzhar

<!-- if: pending -->
1. The date of the final test. Slide 10 has the slot "[date from Sanzhar]". After he gives a date that both of you approved, say it after "run the final test once": "on [date from Sanzhar]".
2. The contribution line on slide 1 and the word "fair": see `REFRAME.md`, section 5.
3. The three exploratory items on slide 10. They are on branches that are not merged yet. If the team decides not to show them, build the deck with `-NoExploratory` and stop the slide 10 text after "whatever it is. Thank you."
<!-- end -->
<!-- if: result -->
1. The numbers on slide 9 come from `result-slots/RESULT.toml`. Sanzhar checks them against the run before the talk.
2. The three exploratory items on slide 10. If the team decides not to show them, build the deck with `-NoExploratory` and say only: "The comparison is done, in the order we fixed. Thank you."
<!-- end -->

## If time is short

Two cuts that keep the meaning: the second and third sentences of slide 4 (the loop), and the last sentence of slide 8. Together they save about 10 seconds: 21 words.

## Sources

Fact numbers are from `SOURCES.md` in the folder above; N-numbers are from `SOURCES-v2.md`; V-numbers are from `SOURCES-v3.md`.
F01, F03 (title, direction), V01 (the contribution line), V02 (four unfair ways and the answer to each), F05 (no plasma, reactor or engine),
F06, F07 (question, three settings), F08, F09, F10 (the two searches, same tries, inputs and score), F12, F13 (the loop and the equation),
F14 (order of steps), V03 (a second run shows in the log), F17 (a changed file is caught), F20 (repeats on the same computer only),
F21, F22 (331 tests, the bench is built), V04 (try to cheat: a demo copy, one changed number, rejected),
<!-- if: pending -->
F24 (rules written, not signed; final comparison not run), F26 (next steps), F27 (any outcome is reported),
<!-- end -->
<!-- if: result -->
V05 (the outcome rule), V06 (the numbers of the final test: `result-slots/RESULT.toml`),
<!-- end -->
V07 (open bench, third search and harder model: exploratory, on branches), F31 (team, country).
