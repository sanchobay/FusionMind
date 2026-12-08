# FusionMind: answers to the jury (v4)

State of this file: the final comparison has not been run. No answer says which search does better, because nobody knows yet.

## How to use

- Say the answer, then stop. Every answer is two to four sentences, 30 seconds at most. Questions 36 and 37 have a 10-second and a 30-second version.
- "Answers:" is a proposal by topic; the team decides. Science and method: Sanzhar Kuralbay. Engineering checks and the dashboard: Turatbek Yelzhan. Opening, status, next steps, context and possible use: Mukhametkaliev Akhmad. If the named person is busy, anyone answers with the same words.
- If you do not know: "We have not tested that. What we can show today is the method and its checks."
- Plain terms used in every answer: "practice runs" use our practice data (the screens call it "dev split"); "unseen cases" are the cases of the final test, kept out of tuning; the "budget" is the number of simulator calls each search may use.
- "Also asked as" gives other wordings of the same question.
- The six hardest: 36 (no result), 37 (which method), 9 (a real engine), 45 (AI and the science), 4 (the title), 33 (rewriting the fingerprints).
- The same questions in Russian, with the same numbers: `qa/Jury-QA-RU.md`.

## Part 1. The problem and the question

### 1. What is your research question?

> Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen? The comparison that answers it has not been run yet.

Answers: Sanzhar Kuralbay

### 2. What did you build?

> A simulator of one dimensionless equation, a shared PID controller, two searches that tune its three settings, a paired test harness, and tools that check the saved files. In one line: a fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.

Answers: Mukhametkaliev Akhmad

### 3. What is original here? PID control and grid search are decades old.

Also asked as: "What is your contribution?"

> The methods are established, and we say so: PID, grid search and cross-entropy search are not ours. Our contribution is the comparison: a fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model. It matches the budgets and the tuning inputs, keeps separate cases for the test, and records the inputs and outputs so that they can be checked.

Answers: Sanzhar Kuralbay

### 4. Your title promises AI and fusion propulsion. Are you overpromising?

Also asked as: "What does your registered title describe?"

> The registered title names the long-term research direction, not what we have done. This study covers one dimensionless feedback equation, and no plasma, reactor or physical engine is simulated. The status line under the title says it: research prototype, no fusion or plasma simulation, controller tuners implemented, experiments pending.

Answers: Mukhametkaliev Akhmad

### 5. Where is the AI? What is automatic in your prototype?

Also asked as: "Is cross-entropy search really AI?"

> The automatic step is cross-entropy search over the three PID settings: it proposes settings, scores them in the simulator, and uses the best ones to choose where to sample next. The controller itself is a standard PID controller, and the search is an established method. The search is implemented; its test on unseen cases is pending.

Answers: Sanzhar Kuralbay

### 6. What are you predicting?

> Our hypothesis is that cross-entropy search will reduce tracking error by a practically important amount, while meeting the failure conditions in the decision rule. It is untested, and the final comparison can reject it.

Answers: Sanzhar Kuralbay

### 7. Why does a tuning comparison need special rules? What does "cherry-picked" mean?

> A search can appear stronger when it gets more simulator calls, when it is judged on cases it has already seen, when only its best run is shown, or when a result file is edited. Cherry-picking means choosing a result afterwards because it looks good. Our answers: the same budget, separate unseen cases, every attempt recorded, and files checked by fingerprint.

Answers: Sanzhar Kuralbay

## Part 2. The model

### 8. Is this a fusion or propulsion simulation?

Also asked as: "So this is a fusion engine model?"

> No. No plasma, reactor or physical engine is simulated. Fusion propulsion motivates the research direction; the model isolates a few control problems in one dimensionless state.

Answers: Sanzhar Kuralbay

### 9. Why not a real engine, or a harder model?

> Our question is how to compare two tuning methods fairly, not how a device behaves. The model isolates a few control problems in one dimensionless state. A claim about a physical system would need a model and evidence for that system; physical modeling and hardware data are future work.

Answers: Sanzhar Kuralbay

### 10. What does PID mean?

> Proportional, integral and derivative. The controller combines a correction for the current error, one for the error accumulated over time, and one tied to the trend of the measurement. Their three weights are the settings the searches tune.

Answers: Sanzhar Kuralbay

### 11. Why do you model clipping and delay?

> Clipping limits the command the actuator can apply. The delay postpones when that command reaches the model. A disturbance changes the state, and measurement noise changes what the controller sees.

Answers: Sanzhar Kuralbay

### 12. What does the plot on the poster show?

> It is an illustration from the project's earlier demo, not evidence. The solid line is the dimensionless response, the dashed line is the target, and the shaded interval is a disturbance in the model. It contains no comparison between the two searches.

Answers: Sanzhar Kuralbay

## Part 3. The two searches and the budget

### 13. How does each search work?

Also asked as: "Where does cross-entropy search come from?"

> Grid search scores combinations of settings on a fixed grid. Cross-entropy search scores a batch of sampled combinations and uses the best-ranked ones to update where it samples the next batch. It follows a published 2005 tutorial on the cross-entropy method.

Answers: Sanzhar Kuralbay

### 14. What changes between the two methods? What is the budget?

> Only the way each search chooses which settings to try. The PID structure, the bounds on the settings, the tuning cases in the same order, the score and the budget are shared. The budget is the number of simulator calls; a failed trial still uses it up.

Answers: Sanzhar Kuralbay

### 15. Why is a plain grid the comparator? Is that not too weak?

> We search only three settings, so a fixed grid is a straightforward comparator for a problem of this size. With the same number of simulator calls, the comparison is between search strategies, not between amounts of computing. If the more complex search shows no practical gain over a plain grid, that is worth reporting too.

Answers: Sanzhar Kuralbay

### 16. Why only two methods? Why not a more modern one?

> The research question names one comparison: cross-entropy search against a grid search with the same budget. Both are established methods; what we add is the fair, checkable comparison. Other methods are not part of this study.

Answers: Sanzhar Kuralbay

### 17. Where does the nominal PID fit?

> It is a supporting reference. Its settings come from a standard design rule for the nominal model, internal model control, published in 1986. The main comparison is cross-entropy search against the grid with the same budget.

Answers: Sanzhar Kuralbay

## Part 4. The test and the score

### 18. What are "unseen cases"?

> Simulated cases kept out of tuning. We freeze the settings, and only then run both tuned controllers on the same unseen cases.

Answers: Sanzhar Kuralbay

### 19. Why pair the cases?

> Within each pair, both controllers face the same model parameters, disturbance and measurement noise. We compute the difference within each case before summarizing across cases.

Answers: Sanzhar Kuralbay

### 20. How do you score tracking?

> At each step, take the gap between the target and the true state before the update. Add those gaps over the whole run and multiply by the time step: this is the integrated absolute error. Lower means less accumulated tracking error.

Answers: Sanzhar Kuralbay

### 21. What difference will you report, and how sure will you be?

Also asked as: "How big is the difference?", "Why the median?"

> Nothing yet: the test has not been run. For each unseen case we will subtract the grid controller's error from the cross-entropy controller's error, summarize those differences with the median, and give a paired interval for the uncertainty. Failure counts are reported next to it, and the rule for reading the outcome is fixed before the test.

Answers: Sanzhar Kuralbay

### 22. What happens to failures?

> They are never dropped. In tuning, a failed trial uses up budget and gets the worst possible score. In the test, failures stay in the paired analysis, and the failure counts are reported next to the interval.

Answers: Sanzhar Kuralbay

### 23. What if neither search shows a convincing advantage?

Also asked as: "What if they come out the same?"

> Then that is what we report, with the uncertainty and every failure. We apply the rule fixed before the test; an inconclusive result leaves the comparison unresolved, and we say so.

Answers: Sanzhar Kuralbay

## Part 5. Fairness and safeguards

### 24. Can someone look at the unseen cases early?

Also asked as: "How is the hidden test set protected?"

> Software guards and teammate review help prevent an accidental early look. Someone with the relevant files or seeds could bypass the procedure, and we say so openly. We record attempts and rely on discipline and review: it is a procedure, not a lock.

Answers: Sanzhar Kuralbay

### 25. Was the test really run only once? How would we know?

> It has not been run at all yet. When it is, the outcome is reported together with every recorded attempt, and teammates review the record. It is a procedure with review, not a lock.

Answers: Sanzhar Kuralbay

### 26. Your benchmark is pre-registered, right?

> Not yet. The rules are drafted; they will be reviewed and frozen before tuning. Until then we do not use that word.

Answers: Sanzhar Kuralbay

## Part 6. Engineering checks and the dashboard

### 27. How do you know the simulator and the controller work correctly?

> Our engineering record reports all 331 automated tests passing. An earlier compatibility check matched all 42 reference cases of the project's earlier version exactly. The tests cover delay, clipping, update order, the start-up state and controller reset.

Answers: Turatbek Yelzhan

### 28. What did the offline rebuild show?

> On the same Mac and macOS build, a fresh Python environment was built offline from 39 local packages. Its environment record was byte-identical to the original. Other computers are not shown.

Answers: Turatbek Yelzhan

### 29. What repeated exactly? How many runs matched?

> There were three paired synthetic runs, from two test fixtures, on the same Mac. Within each pair, the ordered inputs, the logs of tried settings and the summaries matched byte for byte. Two of the pairs came from the same fixture.

Answers: Turatbek Yelzhan

### 30. Would you get the same result on another computer?

> We have not shown that. The exact repeats cover one Mac and one macOS build. Full operating-system restoration and repeats on other platforms remain undemonstrated.

Answers: Turatbek Yelzhan

### 31. How did you check that a changed file is caught?

> We used a disposable copy of a saved practice run. The file check accepted the unchanged copy with exit code 0, and rejected it with exit code 2 after one newline was added to its episode file. The original files were untouched.

Answers: Turatbek Yelzhan

### 32. What is a fingerprint? What does SHA-256 establish?

> A fingerprint, here SHA-256, is a short code computed from a file's bytes; change the file and the code changes. The check compares each file's fingerprint with the value in a trusted record, which catches the change we demonstrated. Where a file came from also depends on the reviewed history, on rerunning the frozen code, and on the people running the experiment.

Answers: Turatbek Yelzhan

### 33. What if I change the number and the fingerprint as well? So it cannot be cheated?

> Then you would pass this file check, and we say so: it is only as good as the trusted record of fingerprints. That is why it is one safeguard among several, together with the reviewed history, rerunning the frozen code and teammate review. It catches a changed file; it is not a lock.

Answers: Turatbek Yelzhan

### 34. Did I just change your real results?

> No. You changed a demo copy of a saved practice run; the real files are only read. Afterwards we put the sealed copy back.

Answers: Turatbek Yelzhan

### 35. What does "dev split · illustrative · not evidence" on your screen mean?

> "Dev split" is our practice data: a few cases for building and showing the tools. Anything made from it is an illustration, not evidence about the two searches. The unseen cases of the final test are kept separate.

Answers: Turatbek Yelzhan

## Part 7. Status, limits and next steps

### 36. You have no result?

Also asked as: "Why are there no comparative results today?", "Why should we believe your result?", "Then why present a project without a result?"

10 seconds:

> Not yet, and on purpose. The rules are fixed before the test, so the answer cannot be chosen afterwards.

30 seconds:

> Not yet, and that is the point. The rules and the settings are frozen before the test, so nobody, including us, can choose the answer afterwards. Today the simulator, the controller, both searches and the paired test harness are built, and the engineering checks are recorded. The test will report the median difference, its interval and every failure, whatever it shows.

Answers: Mukhametkaliev Akhmad

### 37. So which method is better?

Also asked as: "Has cross-entropy search outperformed grid search?", "Which one won on your practice data?"

10 seconds:

> We do not know yet. That is the point: the rules are fixed before the test, so the answer cannot be chosen afterwards.

30 seconds:

> We do not know yet. That is the point: the rules are fixed before the test, so the answer cannot be chosen afterwards. Today the bench is built and its checks are recorded; practice runs only exercise the tools and are not evidence. The test will report the median difference, its interval and every failure, whatever it shows.

Answers: Mukhametkaliev Akhmad

### 38. Why wait to run the final test? The test is quick; why not run it now?

> Because the order matters: the rules and the settings are frozen before the test, or seeing the results could influence the rules. For this competition we present the bench and its checks without the final experiment. Our project rules also allow no final experiments in the days just before the competition.

Answers: Mukhametkaliev Akhmad

### 39. When exactly will you run the final test?

> After the rules and then the settings are frozen. We do not give a date today.

Answers: Mukhametkaliev Akhmad

### 40. What are the limits of your work?

> One dimensionless state, no plasma, reactor or engine, and no hardware data. Exact repeats are shown on one computer only, and the unseen cases are kept apart by a procedure with review, not a lock. The checks we show do not establish which search gives lower tracking error.

Answers: Mukhametkaliev Akhmad

### 41. What happens next? What would you do with more time?

> The team reviews and freezes the rules, tunes both searches under the same budget, freezes the settings, runs the test on unseen cases, and reports the outcome and every recorded attempt. Physical modeling and hardware data are future work, and repeats on other computers are not shown yet.

Answers: Mukhametkaliev Akhmad

### 42. Where might this be useful? Could it be used in the real world?

> A possible use is teaching fair controller comparisons; another is screening tuning methods on simplified feedback models. Both uses remain to be evaluated. A claim about a physical system would need a model and evidence for that system.

Answers: Mukhametkaliev Akhmad

### 43. Can I test my own search method on your bench?

> Not today. This study is built for one comparison: cross-entropy search against a grid search with the same budget. Other methods are not part of it.

Answers: Mukhametkaliev Akhmad

## Part 8. The team

### 44. Who did what?

> Each of us can explain our own part. Sanzhar Kuralbay: [role]. Turatbek Yelzhan: [role]. Mukhametkaliev Akhmad: [role].

Then each person adds one concrete contribution in their own words, one they can explain if the juror asks more.

Answers: everyone, one line each; Mukhametkaliev Akhmad starts (proposal)

### 45. Is the AI doing the science? Did you use AI tools?

Also asked as: "How were drafting tools used?"

> No. [AI tools: the team writes this sentence in TEAM.toml] Our project rules keep scientific decisions, the final test runs and every sign-off with the team members.

Answers: Mukhametkaliev Akhmad

### 46. What did you learn?

This one is personal: change the words until they are true for you.

> That a fair comparison takes more work than the searches themselves: most of the effort goes into rules, tests and checks. And that "not yet" is an honest answer when the test has not been run.

Answers: anyone

## Sources

Package of 8 December, folder `WISPO-December-08-baseline\`. Short names: JQA = `01-Jury-materials\Jury-Q-and-A.md`; MS = `01-Jury-materials\Manuscript.md`; SN = `01-Jury-materials\Speaker-notes.md`; AB = `01-Jury-materials\Abstract.md`; PT = `01-Jury-materials\Poster-text.md`; EE = `04-Team-only\December-07-Team-review\Engineering-evidence.md`; INT = `04-Team-only\Dashboard-handoff\Integration.md`; SH = `START-HERE.md`. Kit = slide wording of kit v4, `_tools\build\text\slide-text.md`. Format: file:line.

- 1: MS:25, AB:15. 2: JQA:9, MS:19. 3: JQA:11, MS:19, MS:21. 4: JQA:13, MS:5, MS:19. 5: JQA:13, JQA:80, JQA:11. 6: MS:27, JQA:83. 7: MS:21, JQA:59, JQA:61, Kit slide 2.
- 8: JQA:15. 9: JQA:15, JQA:17, MS:86. 10: JQA:21, JQA:31. 11: JQA:23. 12: JQA:63, MS:80, PT:35 to 37.
- 13: JQA:27, MS:43, MS:108. 14: JQA:25, JQA:43, Kit slide 5. 15: JQA:31. 16: MS:25, JQA:11. 17: JQA:33, MS:41, MS:106.
- 18: JQA:35. 19: JQA:37. 20: JQA:39, MS:53. 21: JQA:41, JQA:43, MS:55. 22: JQA:43, MS:43. 23: JQA:45.
- 24: JQA:61. 25: JQA:71, JQA:61. 26: MS:47, MS:55, SH:3.
- 27: MS:68, MS:69. 28: EE:5, EE:7. 29: EE:7, JQA:51, MS:75. 30: JQA:55. 31: EE:11 to 16, JQA:57. 32: JQA:59, MS:78, EE:16. 33: JQA:59, MS:78, SN:41. 34: Kit slide 9. 35: INT:7, JQA:35.
- 36: MS:47, MS:55, MS:61, JQA:43, JQA:69. 37: JQA:67, MS:47, MS:88, INT:7, MS:55. 38: JQA:69, JQA:78. 39: JQA:71. 40: MS:86, MS:88, JQA:55, JQA:61. 41: JQA:71, MS:86, JQA:55. 42: JQA:17. 43: MS:25.
- 44: JQA:73; names and roles from the kit's team file. 45: MS:100 to 102, JQA:75; the sentence about tools is the team's own. 46: personal, no facts.

Numbers: three settings (JQA:31); 39 local packages and the byte-identical record (EE:5); three paired synthetic runs from two test fixtures (EE:7, JQA:51); one added newline, exit codes 0 and 2 (EE:11 to 14); 331 tests and 42 reference cases (MS:68); 2005 (MS:108); 1986 (MS:106).

Where the package's 33 questions are in this file (package number, then ours): 1 to 1, 2 to 2, 3 to 3, 4 to 4, 5 to 8, 6 to 42, 7 to 10, 8 to 11, 9 to 14, 10 to 13, 11 to 15, 12 to 17, 13 to 18, 14 to 19, 15 to 20, 16 to 21, 17 to 22, 18 to 23, 19 to 28, 20 to 29, 21 to 30, 22 to 31, 23 to 32, 24 to 24, 25 to 12, 26 to 37, 27 to 38, 28 to 41, 29 to 44, 30 to 45, 31 to 36, 32 to 5, 33 to 6. The questions of kit v3 are merged in; its answers about exploratory work are replaced by question 43 and the end of question 16, because that work is not part of this study.
