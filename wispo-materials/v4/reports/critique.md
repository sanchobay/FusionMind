# Jury critique of kit v4, round 1 (WIS-14, item 7)

Reviewer: independent, acting as a strict WISPO 2026 juror. Date: 9 December 2026.
Scope of this round: slides 1 to 11 (PNG and `slides\slide-text.md`), `handout\Handout-A4.png` (and its text file), `speech\Speech-3min.md`, `qa\Jury-QA.md`. Not judged: `speech\Speech-1min.md`, `demo\TRY-TO-CHEAT-30s.md`.
Slides 1, 8, 9 and 11 are being re-laid out by the lead right now, so for those four I judge the content only.
Canon used for fact checks: `sanzhar-2026-12-08b\big\FusionMind-Final-Team-Review\03-Manuscript\source\Manuscript.html` (cited below as "paper, line N") and `Proposed-offline-wording.md`.

## 1. Scores

| Criterion | Score | One-line reason |
|---|---|---|
| Scientific Originality | 6 | The methods are standard, and the team says so. The contribution is a fairness protocol, and the kit never shows that unfair tuning comparisons are a real, documented problem, or what this bench does that existing benchmarking practice does not. |
| Scientific Methodology | 7 | Variable control is strong: same budget, bounds, cases and score, paired cases, failures kept, rules frozen before the test. But the kit gives no stated hypothesis, no sizes (budget, grid, number of unseen cases), no decision threshold, and no answer to seed variance in a random search. |
| Research Impact and Relevance | 5 | The only use offered is "teaching, still to be evaluated". Nothing links the one-equation bench back to the fusion-propulsion title, or says who would use the bench and why. |
| Poster Design and Visual Communication | 8 | Clean, consistent and readable at distance, with good loop and order diagrams. Weak points: the wrong junction symbol on the loop diagram, giant weak numbers on slide 8, slides 6 and 11 repeating each other, and status hedges on every footer. |
| Clarity and Interaction with Judges | 7 | The answers file is thorough, honest and short per answer, with owners named. But the speech has no time margin and opens on a defence, jargon is left unexplained ("synthetic run pairs", "local packages", "operator"), several hard questions have no prepared answer, and one claim ("nobody can choose the answer") contradicts the team's own "not a lock". |
| **Total** | **66 / 100** | (6 + 7 + 5 + 8 + 7) × 2 |

## 2. The 12 most important remarks (most important first)

**R1. Must fix. Random search, one run, no seed answer.**
- Where: slide 2, column 3 ("One run each, attempts logged"); slide 11 ("Tune both searches once, same budget"); `qa\Jury-QA.md`, which has no question on seeds.
- What is wrong: cross-entropy search is random. One tuning run of it is one draw. A win or a loss could come from the seed, not from the method. I also cannot find "one run each" in the paper: it speaks of recorded attempts (line 253), not of one tuning run.
- Why a juror cares: this is the first thing a methods juror asks about a stochastic optimizer. Without an answer, "fair" looks naive.
- Fix: the science owner states what the draft protocol does: one seed fixed in advance, or several seeds with all of them reported. Add Q47: "Cross-entropy search is random. How do you know the outcome is not luck of the seed?" Answer, if the draft fixes one seed: "The seed is fixed in the rules before tuning and recorded, so we cannot pick a lucky one afterwards. One seed shows one tuning outcome, not the spread across seeds; we will say so in the report." If "one run each" is not in the draft protocol, change slide 2, column 3 to "Every attempt logged, none dropped".

**R2. Must fix (team decision: Sanzhar's wording). "Preregistered" against "not yet frozen".**
- Where: slide 3 and the handout ("...meet the preregistered decision rule..."), next to slide 6 ("today: rules drafted, not yet frozen") and Q26 ("Not yet").
- What is wrong: on the screen, "preregistered" reads as already done. Two slides later, the kit says it is not done. A juror sees a contradiction within a minute and only hears the fix if he asks Q26.
- Fix, suggested to the team: "...enough to meet the decision rule that will be preregistered before tuning, which also accounts for failures. The comparison is pending." This is four extra words and changes no claim. If Sanzhar keeps his sentence, have the speaker add aloud on slide 3: "Preregistered means: frozen before tuning. Today it is drafted."

**R3. Must fix. The speech has zero time margin.**
- Where: `speech\Speech-3min.md`, line 3 (387 words, 2:59 at 130 words per minute).
- What is wrong: 130 words per minute is fast for non-native speakers presenting to non-native listeners. The cues also ask for pauses (slides 1 and 3) and for tracing the loop. A realistic pace is 115 to 120 words per minute, which gives 3:15 to 3:22. The closing question, the best moment of the talk, is what gets cut off.
- Fix: cut to 330 to 340 words.
  1. Slide 3: speak the question only, then "The comparison is pending." The planned-test sentence stays on screen word for word. Saves about 30 words.
  2. Slide 2: "Four unfair ways make a tuning claim look good" becomes "Four shortcuts make a tuning claim look good". Then speak only the four answers, not both columns. Saves about 15 words.
  3. Take the two cuts the file already offers (slide 4, second sentence; slide 6, "Every attempt is recorded."). Saves 14 words.
  4. Rehearse with a stopwatch and record the real time in the file header.

**R4. Should fix. The strongest correctness evidence is missing from the slides and the handout.**
- Where: slide 8 and the handout's "what the checks show" (39 packages, 3 run pairs, 1 newline).
- What is wrong: three giant numbers, 39, 3 and 1, are small numbers shown as headlines. A scientist reads "1" and "3" as thin evidence. A judge does not care about "39 local packages". The evidence a juror needs first is that the simulator and controller are right: 331 tests passing and 42 legacy reference cases matched exactly (paper, line 220). Today that appears only in Q27. Also, "39" is not in the current paper; it comes from the old package. A juror who reads the manuscript will not find it.
- Fix (the lead is already editing slide 8; this concerns content): make the first block "331 automated tests pass · 42 reference cases matched exactly: delay, clipping, update order, start-up, reset." Keep "3 run pairs repeated exactly" and "1 added newline: rejected". Move the offline rebuild to one smaller line: "Python environment rebuilt offline; record matched byte for byte." Make the same change on the handout.

**R5. Should fix. The methodology has no numbers.**
- Where: slides 5 and 7, the handout's "how it works", Q14 and Q21.
- What is wrong: the kit never says how large the budget is, how fine the grid is, how many unseen cases there are, what interval level is used, or what difference would count. "Same budget" without a number is hard to judge. The paper is silent too (line 161 calls them "project choices").
- Why a juror cares: Methodology is scored on control of variables and data analysis. Without sizes, the juror cannot judge statistical power or fairness.
- Fix: if the draft protocol has values, add one line to slide 7 and the handout, labelled as draft: "Draft values, frozen with the rules: budget N simulator calls · grid a × b × c · M unseen cases · 95% bootstrap interval." If it has none, add Q48, "How big is the budget, and how many test cases?": "The draft sets them; they are fixed when the rules are frozen, before tuning. We do not change them after seeing any result." Also use the paper's word "bootstrap interval" (paper, line 204) on slide 7 and in Q21 instead of "its interval" and "paired interval".

**R6. Should fix. Cross-entropy search has settings of its own: who tuned them?**
- Where: `qa\Jury-QA.md` has no answer. Slide 5 ("Same budget, bounds, cases, score").
- What is wrong: cross-entropy search has its own knobs: batch size, number of best candidates kept, spread floor (paper, line 161: "project choices"). If those were tried out on practice data, the search used extra, unbudgeted tuning. A sharp juror asks this as a fairness question.
- Fix: add Q49, "Cross-entropy search has its own settings. Were they tuned, and does that count against the budget?". Answer, to be confirmed by Sanzhar: "Its own settings are project choices fixed in the rules before tuning, like the grid's spacing. Practice runs only exercise the tools; they are not used to choose those settings." Use only what is true.

**R7. Should fix. The kit states no hypothesis.**
- Where: slide 3, the handout's "the question", Q6 ("not a forecast").
- What is wrong: the organizer's Methodology criterion names "hypothesis" explicitly. The kit carefully avoids a forecast, which is honest, but a testable hypothesis is not a forecast.
- Fix, suggested to the team and not to the canon sentence: add to Q6, after Sanzhar's sentence: "In test terms: the null hypothesis is no difference in paired tracking error; the alternative is that cross-entropy search gives lower error. The frozen rule decides between them, failures included." Optionally add one small line on slide 7: "Tested: no difference vs. cross-entropy lower."

**R8. Should fix. Impact is one hedged line, and the title is left hanging.**
- Where: slide 11, "possible use"; the handout, "what we built"; Q42; speech, slide 11.
- What is wrong: the Impact criterion gets "Teaching how to compare tuning methods fairly. Still to be evaluated." Nothing explains why this matters for the direction the title names. Any later controller for a real thruster would be tuned by some search, and somebody would have to show that the search beats a simpler one fairly. That is exactly what this bench rehearses.
- Fix: on slide 11 and the handout, replace the possible-use text with: "Why it matters: any future controller, also for propulsion, will be tuned by some search. A claim that one search beats another needs equal budgets and unseen cases. This bench shows how, on the simplest model first. Uses still to be evaluated." Have the science owner approve it, because it goes beyond paper line 109. Also find one published source showing that tuning and optimizer comparisons often lack equal budgets or held-out tests. Candidates for the team to check before use: Henderson et al., "Deep Reinforcement Learning that Matters" (AAAI 2018); Bartz-Beielstein et al., "Benchmarking in Optimization: Best Practice and Open Issues" (arXiv, 2020). Cite one on slide 2 as "a known problem [source]". This also raises Originality.

**R9. Should fix. The speech opens on a defence.**
- Where: `speech\Speech-3min.md`, slide 1: "Our title names a long-term direction. This is one early step..."
- What is wrong: the first idea the jury hears is an apology for the title. The hook is missing.
- Fix: "Hello, we are team FusionMind from Kazakhstan. If someone says 'my tuning method beats yours', how would you check? We built a fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model. Our title names the long-term direction; this is the first step." This is about the same length, and the honesty stays.

**R10. Should fix. Three answers say the outcome cannot be chosen, which contradicts "not a lock".**
- Where: Q36 30 s ("so nobody, including us, can choose the answer afterwards"); Q36 10 s and Q37 ("the answer cannot be chosen afterwards").
- What is wrong: Q24, slide 6 and slide 10 say openly that someone with the files or seeds could bypass the procedure. "Nobody can" is an overclaim that a juror can catch against your own slide.
- Fix: in Q36 30 s, write "so we cannot quietly choose the answer afterwards: the rules are fixed first and every attempt is recorded." In Q36 10 s and Q37, write "so the answer is not chosen after seeing it."

**R11. Should fix. The loop diagram uses the wrong junction symbol, and the equation is missing from slide 4.**
- Where: slide 4 and the handout drawing.
- What is wrong: both junctions use ⊗, which in block diagrams means multiplication or a mixer. At the noise junction it says the noise is multiplicative. A control engineer on the jury will notice. A summing junction is drawn as a circle with "+" and "−" signs, or as Σ. Slide 4 is also titled "one equation" but does not show it, while the handout does.
- Fix: replace both ⊗ with a plain circle carrying "+" on the target input and "−" on the feedback (and "+", "+" at the noise junction). Add the equation under the slide 4 diagram in the same mono style as the handout: x[k+1] = x[k] + α(K · u_eff[k] − x[k]) + w[k]. The speech does not need to read it.

**R12. Nice to have. Slide 11 repeats slide 6; use it for "what each outcome would mean".**
- Where: slide 11, "the comparison" list (the same 4 steps as slide 6, plus "report").
- What is wrong: the jury sees the same list twice in 3 minutes. The closing slide is the most remembered one and carries no new idea.
- Fix: replace the list with three short outcomes. "Cross-entropy lower by the frozen rule: we report it, with the interval and failures. No clear difference: we report that too; a plain grid is enough here. Grid lower: we report it." Keep a single line "Next: freeze the rules, tune once, test once." This also shows that the team will report a negative outcome.

Smaller points that did not make the twelve:
- Slide 5 draws a 4 × 4 grid for 3 settings; 16 is not a full grid in 3 dimensions. Add "2 of the 3 settings shown" to the "schematic · not data" label.
- Slide 4 says "output", slide 7 says "true state", and the handout says "x state". Use "output (true state)" on slide 4. Add on slide 7: "scored on the true state, not the noisy measurement". That is a good methodological detail, and it is currently hidden.
- "Fingerprint" is used on slide 2 before it is explained. Add "(SHA-256)" once, on slide 8 or 9.
- "Experiments pending" appears on every footer, plus slide 1, slide 3, slide 10 and slide 11. Honest, but about 14 hedges in 11 slides start to read as "nothing done". Consider footers with "FusionMind · KAZ-WISPO-2026-0001" only, and keep the status on slides 1, 3 and 10.
- Handout: 403 words is dense for A4. Add the two references in one small line (Rivera, Morari and Skogestad 1986; de Boer et al. 2005). Jurors look for references on a handout.
- Q21 is also asked as "Why the median?", but the answer never says why. Add: "The median is not pulled by a few extreme cases, such as a failure."
- Speech, slide 8: "synthetic run pairs" and "local packages" are unexplained to a non-specialist. Say "3 test runs repeated twice each, identical to the byte".

## 3. Factual and logical problems

1. **"Preregistered" now against "not frozen"**: slide 3 and the handout against slide 6, slide 10 and Q26. This reads as a claim that is not true yet (R2).
2. **"Nobody, including us, can choose the answer"** (Q36) contradicts "a procedure, not a lock" (slide 6, slide 10, Q24) and the paper, line 253 (R10).
3. **"One run each" and "Tune both searches once"** (slides 2 and 11): no support found in the paper, which speaks of recorded attempts (line 253). Confirm the claim against the draft protocol (R1).
4. **"39 local packages"** (slide 8, handout, speech, Q28) is not in the current paper. It comes from the old package's Engineering-evidence.md. It is not false, but a juror checking the manuscript will not find it (R4).
5. **Q38, last sentence**: "Our project rules also allow no comparative evaluation before this competition". It is sourced only to Verification-report.md, not to the paper. Said aloud, it sounds like a rule made to avoid showing a result. Either drop it, or give the reason: "so that nothing we see before the rules are frozen can shape them."
6. **Q25**: "Our operator is confirming the attempt history separately." The juror hears that the history is not confirmed, and "operator" is never explained. With the final on 10 December, get Form 04 confirmed now, so that the confirmed sentence can be used. If it cannot be confirmed in time, add "operator: the one teammate allowed to run the protected steps" to the How-to-use terms so the speaker can explain it.
7. **Q29 against slide 8**: the slide says "3 synthetic run pairs matched exactly" with no qualifier. Q29 discloses that two of the pairs came from the same fixture. That is acceptable, but adding "from two test setups" on slide 8 would close the gap before a juror finds it.
8. **Q44 personal sentences** depend on confirmation that has not happened. If no teammate can name what he personally built, the juror's natural follow-up, "who wrote the code?", meets Q45's list of AI tools for repository work. That combination reads badly. Confirm each person's sentence before the final (suggestion to the team; Q44 and Q45 themselves stay word for word).
9. Nothing in the kit reads as a comparative result. No answer says which search does better. The practice data is labelled "illustrative · not evidence" everywhere it appears. This part is clean.

## 4. The three questions I would ask first

1. **"Cross-entropy search is random. You tune it once. How do you know the result is not the luck of one seed?"**
   Handled: no. No question in the file covers seeds or repeats of the stochastic search (R1).
2. **"What exactly is your decision rule? How large is the budget, how many unseen cases, and what difference counts as 'enough'?"**
   Handled: partly. Q21 and Q26 explain the median, the interval and that the rule is not frozen. Nothing gives a size or a threshold, and the speaker has nothing concrete to say (R5).
3. **"Cross-entropy search has its own settings. Who chose them, and on what data? Is that not extra tuning the grid did not get?"**
   Handled: no. Q14 and Q15 cover the shared budget, but not the optimizer's own settings (R6).

## 5. What stands between this kit and 9 to 10

- **Originality (6)**: show with one cited source that unfair tuning comparisons are a real problem. Name what is new in one sentence: budget-matched, paired, preregistered and tamper-checked, all in one bench a student can run. Show the try-to-cheat demo as the distinctive element.
- **Methodology (7)**: state the hypothesis in test terms. Give the draft sizes (budget, grid, cases, interval level). Answer the questions on seeds and on cross-entropy's own settings. Fix the "preregistered" contradiction. Put 331 tests and 42 reference cases on screen.
- **Impact (5)**: one concrete "why it matters" line linking the bench to how any future propulsion controller would be tuned and judged, plus a closing slide that says what each possible outcome would mean.
- **Design (8)**: fix the junction symbols and add the equation on slide 4. Replace the weak giant numbers on slide 8. Turn slide 11 from a repeat into the outcomes slide. Cut the footer hedges. Add references to the handout.
- **Clarity (7)**: cut the speech to about 335 words and time it. Open with a hook instead of a defence. Add Q47 to Q49. Remove "nobody can". Explain "operator", "synthetic run pairs" and "local packages" in plain words. Confirm Form 04 and the Q44 personal sentences before the final.
