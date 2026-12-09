# FusionMind: answers to the jury (v4)

State of this file: the final comparison is pending, and we present no comparative results. No answer says which search does better.

## How to use

- Say the answer, then stop. Every answer is two to four sentences, 30 seconds at most. Questions 36 and 37 have a 10-second and a 30-second version.
- "Answers:" is a proposal by topic; the team decides. Science and method: Sanzhar Kuralbay. Engineering checks and the dashboard: Turatbek Yelzhan. Opening, status, next steps, context and possible use: Mukhametkaliev Akhmad. If the named person is busy, anyone answers with the same words.
- If you do not know: "We have not tested that. What we can show today is the method and its checks."
- Plain terms used in every answer: "practice runs" use our practice data (the screens call it "dev split"); "unseen cases" are the cases of the final test, kept out of tuning; the "budget" is the number of simulator calls each search may use.
- The approvals, in Sanzhar's plain terms: research protocol approval (it freezes the rules), controller-settings freeze approval (it freezes the settings) and infrastructure exhibition acceptance. All three are pending.
- Answers 44 and 45 are Sanzhar's answers word for word, and so is the answer to 25, except that it names the cases in our plain words, "unseen cases". Do not reword them.
- "Also asked as" gives other wordings of the same question.
- The six hardest: 36 (no result), 37 (which method), 9 (a real engine), 45 (AI tools), 4 (the title), 33 (rewriting the fingerprints).
- Part 9 (47 to 49) uses practice (dev) data. Start with the label, and never compare the two searches there.
- The same questions in Russian, with the same numbers: `qa/Jury-QA-RU.md`.

## Part 1. The problem and the question

### 1. What is your research question?

> Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen? The comparison that answers it is pending.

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

Also asked as: "What is your hypothesis?"

> The planned comparison asks whether cross-entropy search reduces tracking error enough to meet the preregistered decision rule, which also accounts for failures. The comparison is pending.

Say it as written: it is the question the comparison will test, not a forecast.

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

> Nothing yet: the test is pending. For each unseen case we will subtract the grid controller's error from the cross-entropy controller's error, summarize those differences with the median, and give a bootstrap interval for the uncertainty. The median is not pulled by a few extreme cases, such as a failure. Failure counts are reported next to it, and the rule for reading the outcome is fixed before the test.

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

### 25. Has anyone already run the final test?

Also asked as: "Was the test really run only once? How would we know?"

> The final comparison on unseen cases is pending, and we are presenting no comparative results. Our operator is confirming the attempt history separately.

Only after the operator confirms it in Form 04, with the confirmed date and time, this sentence takes the place of the second one: "As of", then the confirmed date and time, then "our operator confirms that no evaluation attempt on unseen cases had started." If an attempt did occur, use the operator's recorded facts and the disclosure our project rules require.

Answers: Sanzhar Kuralbay

### 26. Your benchmark is pre-registered, right?

> Not yet. The rules are drafted; research protocol approval, which freezes them before tuning, is pending. When we speak of the preregistered decision rule, we mean the rule as it will be frozen then.

Answers: Sanzhar Kuralbay

## Part 6. Engineering checks and the dashboard

### 27. How do you know the simulator and the controller work correctly?

> Our engineering record reports all 331 automated tests passing. An earlier compatibility check matched all 42 reference cases of the project's earlier version exactly. The tests cover delay, clipping, update order, the start-up state and controller reset.

Answers: Turatbek Yelzhan

### 28. What did the offline rebuild show?

> On the same Mac and macOS build, a fresh Python environment was rebuilt offline from the retained interpreter and wheels. Its environment record matched the original. Other computers are not shown.

Answers: Turatbek Yelzhan

### 29. What repeated exactly? How many runs matched?

> There were three synthetic run pairs from two test fixtures, on the same Mac. Within each pair, the ordered inputs, the logs of tried settings and the summaries matched byte for byte. Two of the pairs came from the same fixture.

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

> No. You changed a demo copy of a saved practice run; the real files are only read. Afterwards we restore the copy from the original, and it matches again.

Answers: Turatbek Yelzhan

### 35. What does "dev split · illustrative · not evidence" on your screen mean?

> "Dev split" is our practice data: a few cases for building and showing the tools. Anything made from it is an illustration, not evidence about the two searches. The unseen cases of the final test are kept separate.

Answers: Turatbek Yelzhan

## Part 7. Status, limits and next steps

### 36. You have no result?

Also asked as: "Why are there no comparative results today?", "Why should we believe your result?", "Then why present a project without a result?"

10 seconds:

> Not yet, and on purpose. The rules are fixed before the test, so the answer is not chosen after seeing it.

30 seconds:

> Not yet, and that is the point. The rules and the settings are frozen before the test, so we cannot quietly choose the answer afterwards: the rules are fixed before tuning and every attempt is recorded. The bench is built and its engineering checks are recorded; research protocol approval, controller-settings freeze approval and infrastructure exhibition acceptance are pending. The test will report the median difference, its interval and every failure, whatever it shows.

Answers: Mukhametkaliev Akhmad

### 37. So which method is better?

Also asked as: "Has cross-entropy search outperformed grid search?", "Which one won on your practice data?"

10 seconds:

> We do not know yet. That is the point: the rules are fixed before the test, so the answer is not chosen after seeing it.

30 seconds:

> We do not know yet. That is the point: the rules are fixed before the test, so the answer is not chosen after seeing it. Today the bench is built and its checks are recorded; practice runs only exercise the tools and are not evidence. The test will report the median difference, its interval and every failure, whatever it shows.

Answers: Mukhametkaliev Akhmad

### 38. Why wait to run the final test? The test is quick; why not run it now?

> Because the order matters: the rules and then the settings are frozen before the test, or seeing results could influence the rules. Research protocol approval and controller-settings freeze approval are pending. Our project rules also allow no comparative evaluation before this competition, so here we present the bench and its checks.

Answers: Mukhametkaliev Akhmad

### 39. When exactly will you run the final test?

> After research protocol approval and then controller-settings freeze approval. We do not give a date today.

Answers: Mukhametkaliev Akhmad

### 40. What are the limits of your work?

> One dimensionless state, no plasma, reactor or engine, and no hardware data. Exact repeats are shown on one computer only, and the unseen cases are kept apart by a procedure with review, not a lock. The checks we show do not establish which search gives lower tracking error.

Answers: Mukhametkaliev Akhmad

### 41. What happens next? What would you do with more time?

> Next come research protocol approval, tuning both searches under the same budget, controller-settings freeze approval, the test on unseen cases, and a report of the outcome with every recorded attempt. Physical modeling and hardware data are future work, and repeats on other computers are not shown yet.

Answers: Mukhametkaliev Akhmad

### 42. Where might this be useful? Could it be used in the real world?

> A possible use is teaching fair controller comparisons; another is screening tuning methods on simplified feedback models. Both uses remain to be evaluated. A claim about a physical system would need a model and evidence for that system.

Answers: Mukhametkaliev Akhmad

### 43. Can I test my own search method on your bench?

> Not today. This study is built for one comparison: cross-entropy search against a grid search with the same budget. Other methods are not part of it.

Answers: Mukhametkaliev Akhmad

## Part 8. The team

### 44. Who did what?

> Our team is Sanzhar Kuralbay, Turatbek Yelzhan and Mukhametkaliev Akhmad. Sanzhar and Yelzhan are responsible for the scientific decisions. Akhmad helped develop the presentation, poster and pitch and prepare exhibition materials.

Optional personal sentence, only after confirmation: each speaker may add "I worked on", naming a confirmed task, then "One example is", naming a specific artifact or decision he can explain. Sanzhar and Yelzhan should each supply their own example. Say "Yelzhan worked on the dashboard with help from Claude Code" only after Yelzhan confirms that description.

If asked about a supervisor: "We have no supervisor."

Answers: Sanzhar Kuralbay (proposal); any of the three can say it

### 45. How were drafting tools used?

Also asked as: "Is the AI doing the science? Did you use AI tools?"

> Yes, we used AI assistants. We discussed and recorded project decisions in ChatGPT. ChatGPT Work helped check research sources and find a candidate reference. Claude and Codex helped with editing and layout. Codex and Claude Code also assisted with repository work and review. The two scientific teammates are responsible for scientific decisions and sign-off, and the designated human operator is responsible for protected runs.

If the question is "Is the AI doing the science?", begin with the last sentence, then say the rest.

Answers: Mukhametkaliev Akhmad

### 46. What did you learn?

This one is personal: change the words until they are true for you.

> That a fair comparison takes more work than the searches themselves: most of the effort goes into rules, tests and checks. And that "not yet" is an honest answer while the test is pending.

Answers: anyone

## Part 9. Practice (dev) data: the seed, the margin, the tuning cases

These three answers use numbers from practice data only (WIS-19, 9 December). Always start with the label. They are not the test and say nothing about which search does better: do not compare the two searches here.

### 47. Cross-entropy search is random. How do you know the outcome is not the luck of one seed?

Also asked as: "Did you try other seeds?", "How much does the seed change things?"

> Practice (dev) data, preliminary, not the preregistered test. We ran cross-entropy search with 20 different seeds on practice data. Its median error on the practice evaluation cases stayed between 4.97 and 4.99: a spread of about 0.02, far below the 0.5 margin of the draft rule. Grid search has no seed: on the same cases it always gives the same settings.

Not to say yet: what we will fix before the test (one seed or several). Sanzhar decides; see `STATUS.md`.

Answers: Sanzhar Kuralbay

### 48. Why a margin of 0.5?

Also asked as: "Where does the threshold come from?", "Is 0.5 a big difference?"

> Practice (dev) data, preliminary, not the preregistered test. The 0.5 is in the draft decision rule, which is not frozen yet. On practice data the typical error of a run is about 5.02, so 0.5 is about a tenth of it. There were no failures in the practice runs, so practice data cannot tell us whether the failure limit is right.

Answers: Sanzhar Kuralbay

### 49. What if the tuning cases were different?

Also asked as: "What if the batch is different?", "Does the choice of tuning cases matter?"

> Practice (dev) data, preliminary, not the preregistered test. It matters more than the seed. On practice data, tuning the same search on a different set of 32 cases moved the error by up to 0.58, about the size of the margin. We report this as it is.

Not to say yet: what we will fix before the test (which tuning cases, how many). Sanzhar decides.

Answers: Sanzhar Kuralbay

## Sources

Sanzhar's package of 8 December, version b, folder `sanzhar-2026-12-08b\`. In `big\FusionMind-Final-Team-Review\`: Manuscript.html (`03-Manuscript\source\`), Abstract.md (`04-Abstract-250-words\source\`), Jury-Q29-Q30-EN-RU.md, Proposed-offline-wording.md, Verification-report.md, AI-use-disclosure.md. In `small\Publication-v3\`: TEAM-ROSTER.md. Where version b says nothing, the source is the earlier package of 8 December, folder `WISPO-December-08-baseline\`, marked "old package": Jury-Q-and-A.md and Speaker-notes.md in `01-Jury-materials\`, Engineering-evidence.md in `04-Team-only\December-07-Team-review\`, Integration.md in `04-Team-only\Dashboard-handoff\`. Kit = slide wording of kit v4, `_tools\build\text\slide-text.md`.

- 1: Manuscript.html lines 119 and 120; Abstract.md lines 14 and 18.
- 2: Manuscript.html lines 108, 241 and 263; Abstract.md line 16.
- 3: Manuscript.html lines 108 and 109; old package, Jury-Q-and-A.md line 11.
- 4: Manuscript.html lines 91, 93 and 108; Abstract.md line 5.
- 5: Manuscript.html lines 161 and 263; Abstract.md line 14; old package, Jury-Q-and-A.md line 80.
- 6: Proposed-offline-wording.md line 19; Manuscript.html line 120; Verification-report.md line 14.
- 7: Manuscript.html lines 109, 241 and 253; Kit slide 2; old package, Jury-Q-and-A.md lines 59 and 61.
- 8: Manuscript.html line 108; Abstract.md line 14; old package, Jury-Q-and-A.md line 15.
- 9: Manuscript.html line 252; old package, Jury-Q-and-A.md lines 15 and 17.
- 10: Manuscript.html line 160; Abstract.md line 14; three settings: old package, Jury-Q-and-A.md line 31.
- 11: Manuscript.html line 125; Abstract.md line 14.
- 12: Manuscript.html lines 245 and 247; old package, Jury-Q-and-A.md line 63.
- 13: Manuscript.html lines 161 and 275; Abstract.md line 14.
- 14: Manuscript.html lines 103 and 161; Abstract.md line 14; Kit slide 5.
- 15: old package, Jury-Q-and-A.md line 31.
- 16: Manuscript.html line 119; old package, Jury-Q-and-A.md line 11.
- 17: Manuscript.html lines 160 and 274; old package, Jury-Q-and-A.md line 33.
- 18: Manuscript.html lines 103 and 171.
- 19: Manuscript.html lines 171 and 204.
- 20: Manuscript.html line 203.
- 21: Manuscript.html line 204; Abstract.md line 18.
- 22: Manuscript.html lines 161 and 204.
- 23: Manuscript.html line 204; old package, Jury-Q-and-A.md line 45.
- 24: Manuscript.html line 253.
- 25: Jury-Q29-Q30-EN-RU.md lines 21 and 23.
- 26: Manuscript.html lines 204 and 214; Proposed-offline-wording.md line 19.
- 27: Manuscript.html line 220.
- 28: Manuscript.html lines 104 and 234; Abstract.md line 16.
- 29: Manuscript.html lines 104, 235 and 241; Abstract.md line 16; Verification-report.md line 22; two pairs from one fixture: old package, Engineering-evidence.md line 7.
- 30: Manuscript.html lines 241 and 252; Abstract.md line 18.
- 31: Manuscript.html line 236; Abstract.md line 16; exit codes 0 and 2: old package, Engineering-evidence.md lines 11 to 16.
- 32: Manuscript.html line 241; Proposed-offline-wording.md line 9.
- 33: Manuscript.html lines 241 and 253; old package, Speaker-notes.md line 41.
- 34: Kit slide 9.
- 35: Manuscript.html line 171; Proposed-offline-wording.md line 8; the screen label: old package, Integration.md line 7.
- 36: Manuscript.html lines 104, 204, 213, 214 and 263; Abstract.md line 18; Proposed-offline-wording.md line 11.
- 37: Manuscript.html lines 171, 204 and 253; the screen label: old package, Integration.md line 7.
- 38: Manuscript.html lines 171 and 200; Proposed-offline-wording.md lines 11 and 19; Verification-report.md line 30.
- 39: Manuscript.html lines 200 and 214; Proposed-offline-wording.md line 19.
- 40: Manuscript.html lines 252 and 253.
- 41: Manuscript.html lines 200 and 252; Proposed-offline-wording.md line 19.
- 42: Manuscript.html line 109; Abstract.md line 18; old package, Jury-Q-and-A.md line 17.
- 43: Manuscript.html line 119.
- 44: Jury-Q29-Q30-EN-RU.md lines 7 and 11 (Russian: line 9); TEAM-ROSTER.md lines 9 and 13 to 17; Manuscript.html lines 96 to 98.
- 45: Jury-Q29-Q30-EN-RU.md line 15 (Russian: line 17); AI-use-disclosure.md lines 12 and 16.
- 46: personal, no facts.
- 47 to 49: kit v4, `reports\dev-analysis.md` (WIS-19, dev split, 9 December): typical error 5.021, line 16; 0.5 is 9.96% of it, line 17; no failures, line 18; seed spread 4.9747 to 4.9940 over 20 seeds, line 20; grid search has no seed, line 21; tuning batch shift +0.5835, line 22; the 0.5 margin and 32-case batches, lines 8 and 9 (draft rule from Sanzhar's proposal, not frozen).

Numbers: three settings (old package, Jury-Q-and-A.md line 31); 331 tests (Manuscript.html line 220); the matching environment record on one Mac (Manuscript.html lines 104 and 234); three synthetic run pairs from two test fixtures (Manuscript.html lines 104 and 235); one added newline (Manuscript.html line 236); exit codes 0 and 2 (old package, Engineering-evidence.md lines 11 to 14); 331 tests and 42 reference cases (Manuscript.html line 220); 2005 (Manuscript.html line 275); 1986 (Manuscript.html line 274).

Where the old package's 33 questions are in this file (its number, then ours): 1 to 1, 2 to 2, 3 to 3, 4 to 4, 5 to 8, 6 to 42, 7 to 10, 8 to 11, 9 to 14, 10 to 13, 11 to 15, 12 to 17, 13 to 18, 14 to 19, 15 to 20, 16 to 21, 17 to 22, 18 to 23, 19 to 28, 20 to 29, 21 to 30, 22 to 31, 23 to 32, 24 to 24, 25 to 12, 26 to 37, 27 to 38, 28 to 41, 29 to 44, 30 to 45, 31 to 36, 32 to 5, 33 to 6. Version b replaces the answers to its 29 and 30 with Jury-Q29-Q30-EN-RU.md (here 44 and 45, word for word) and adds the safe wording on attempts (here 25). The questions of kit v3 are merged in; its answers about exploratory work are replaced by question 43 and the end of question 16, because that work is not part of this study.
