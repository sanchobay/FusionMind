# FusionMind: 1-minute speech (v3)

@WORDS@

Say it calmly. Stop for one breath between the paragraphs. Only the quoted lines are spoken.
<!-- if: pending -->
State of this text: no result yet. The final comparison has not been run.
<!-- end -->
<!-- if: result -->
State of this text: the final test was run on [date of test] (run `[run id]`).
Numbers take longer to say than the count shows: allow about five seconds more.
<!-- end -->

> Hello. We are FusionMind, from Kazakhstan.

> Our title names a long-term direction. This is one early step: we simulate no plasma and no engine.

> Anyone can claim their search method wins. We built a fair, checkable way to test such a claim, on a one-equation model.

<!-- if: pending -->
> A controller has three settings. One search is a plain grid; the other, cross-entropy search, keeps its best tries and looks around them.

> Fair means the same budget and rules fixed before the test. Checkable means: change one number in a saved file, and our check catches it.

> The bench is built, and 331 automated tests pass. The final comparison is not run yet: the rules are not signed. Today we show a method you can check, not a winner.
<!-- end -->
<!-- if: result -->
> We compared two searches for a controller's settings: a plain grid and cross-entropy search.

> Fair means the same budget and rules fixed before the test. Checkable means a changed file is caught.

<!-- end -->
<!-- if: ce-better -->
> One final test, on [n cases] unseen cases. Cross-entropy search gave lower tracking error than the equal-budget grid search: a median difference of [IAE diff], with a 95% interval from [CI low] to [CI high]. Tracking error only, nothing more.
<!-- end -->
<!-- if: grid-better -->
> One final test, on [n cases] unseen cases. The equal-budget grid search gave lower tracking error than cross-entropy search: a median difference of [IAE diff], with a 95% interval from [CI low] to [CI high]. The simpler search did better, and we say so.
<!-- end -->
<!-- if: no-difference -->
> One final test, on [n cases] unseen cases. We found no practical difference in tracking error between the two searches: a median difference of [IAE diff], with a 95% interval from [CI low] to [CI high], inside our margin. No difference is also a result.
<!-- end -->
<!-- if: unclear -->
> One final test, on [n cases] unseen cases. It does not settle the question. [unclear reason] By rules fixed in advance, we name no winner, and we say so.
<!-- end -->

If the jury has time after this, ask: "Would you like to try to cheat our file check? It takes thirty seconds."

## Sources

Fact numbers are from `SOURCES.md` in the folder above; N-numbers are from `SOURCES-v2.md`; V-numbers are from `SOURCES-v3.md`.
F01, F03, F05 (title, no plasma or engine), V01 (the contribution line), F07, F08, F09 (three settings, the two searches),
F10 (same budget), F14 (rules before the test), V04 (one changed number is caught),
<!-- if: pending -->
F21, F22 (331 tests, the bench is built), F24 (final comparison not run, rules not signed), F31 (team, country).
<!-- end -->
<!-- if: result -->
V05 (the outcome rule), V06 (the numbers of the final test: `result-slots/RESULT.toml`), F31 (team, country).
<!-- end -->
