# FusionMind: 3-minute speech with slides (v3)

**Words: 383 · Time at 130 words per minute: 2:57**

Only the quoted lines are spoken. Lines in square brackets are cues: what to show.
The same text is in the speaker notes of `slides/FusionMind-WISPO-v3.pptx`, slide by slide.
State of this text: no result yet. The final comparison has not been run.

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

> Against a test seen before and the best of many runs: the order. Rules are fixed before tuning. Settings are fixed before the final test. The test runs once, on cases no method has seen. A second run would show in the log.

## Slide 7 · Three checks already work

> Three checks work today. 331 automated tests pass. On the same computer, repeated synthetic runs give identical files. And a changed file is caught.

## Slide 8 · Try to cheat

> You can try that last check yourself. On our dashboard, change one saved number in a demo copy of a practice run. The file check rejects the copy: it no longer matches its fingerprint. It takes thirty seconds.

[If the jury agrees, do it now: see `demo/TRY-TO-CHEAT-30s.md`. Otherwise offer it after the talk.]

## Slide 9 · Where it stands

> The status: the bench is built. The rules are written but not signed, so the final comparison has not been run. We did not rush it: rules chosen after a result would mean little. Today we show a method you can check, not a winner.

## Slide 10 · What comes next

> Next, we sign the rules, tune both searches once and run the final test once. We will report the outcome, whatever it is. After that the bench opens: you can plug in your own search. A third search method and a harder model are started, as exploratory work. Thank you.

## How to say the numbers

There are no result numbers in this version. Say "331" as "three hundred thirty-one".

## Things that wait for Sanzhar

1. The date of the final test. Slide 10 has the slot "[date from Sanzhar]". After he gives a date that both of you approved, say it after "run the final test once": "on [date from Sanzhar]".
2. The contribution line on slide 1 and the word "fair": see `REFRAME.md`, section 5.
3. The three exploratory items on slide 10. They are on branches that are not merged yet. If the team decides not to show them, build the deck with `-NoExploratory` and stop the slide 10 text after "whatever it is. Thank you."

## If time is short

Two cuts that keep the meaning: the second and third sentences of slide 4 (the loop), and the last sentence of slide 8. Together they save about 10 seconds: 21 words.

## Sources

Fact numbers are from `SOURCES.md` in the folder above; N-numbers are from `SOURCES-v2.md`; V-numbers are from `SOURCES-v3.md`.
F01, F03 (title, direction), V01 (the contribution line), V02 (four unfair ways and the answer to each), F05 (no plasma, reactor or engine),
F06, F07 (question, three settings), F08, F09, F10 (the two searches, same tries, inputs and score), F12, F13 (the loop and the equation),
F14 (order of steps), V03 (a second run shows in the log), F17 (a changed file is caught), F20 (repeats on the same computer only),
F21, F22 (331 tests, the bench is built), V04 (try to cheat: a demo copy, one changed number, rejected),
F24 (rules written, not signed; final comparison not run), F26 (next steps), F27 (any outcome is reported),
V07 (open bench, third search and harder model: exploratory, on branches), F31 (team, country).
