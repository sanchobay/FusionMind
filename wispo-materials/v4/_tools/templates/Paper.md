# FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration

<!-- sources: P01 P02 -->
<!-- class: subtitle -->
A reduced-order, fusion-propulsion-inspired control and optimization study.

<!-- class: contribution -->
A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked results and edited files.

<!-- if: pending -->
<!-- class: status -->
Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending
<!-- end -->
<!-- if: result -->
<!-- class: status -->
Research prototype · no fusion or plasma simulation · controller tuners implemented and evaluated on unseen cases
<!-- end -->

<!-- class: authors -->
Sanzhar Kuralbay, Yelzhan Turatbek, [name], [name]

<!-- class: affiliation -->
[school, city], Kazakhstan
WISPO 2026 · team KAZ-WISPO-2026-0001

## Abstract

<!-- sources: P04 P05 P11 P12 P16 P18 P19 P20 P28 P29 P30 P31 P32 -->
<!-- class: abstract -->
The registered title names a long-term direction. This paper covers an early step: a fair, checkable comparison of two ways to tune a controller. In our test bench, a plain grid search and cross-entropy search tune the same proportional–integral–derivative (PID) controller on a one-equation, dimensionless model. No plasma, reactor, nozzle or engine is simulated. The bench answers four unfair ways to win such a comparison: more tries (an equal budget, enforced in code); a test seen before (separate unseen cases, used once); the best of many runs (one registered final run, every attempt logged); an edited result file (fingerprints and a recomputation check). Apart from the budget, the safeguards are procedural and do not prevent deliberate manual access.
<!-- if: pending -->
The final comparison has not been run, and the test rules are written, not signed. The paper therefore reports no comparison and names no winner. What exists today is the model, the controller, both searches, 331 passing automated tests, a file check that rejected an edited copy, and exact repeats of synthetic runs on one computer.
<!-- end -->
<!-- if: result -->
The final test was run once, on [date of test], on [n cases] unseen cases.
<!-- if: ce-better -->
Cross-entropy search gave lower tracking error than the equal-budget grid search.
<!-- end -->
<!-- if: grid-better -->
The equal-budget grid search gave lower tracking error than cross-entropy search.
<!-- end -->
<!-- if: no-difference -->
No practical difference in tracking error between the two searches.
<!-- end -->
<!-- if: unclear -->
The test does not settle the question. [unclear reason]
<!-- end -->
The median paired difference in tracking error, cross-entropy minus grid, was [IAE diff], with a 95% interval from [CI low] to [CI high]. This holds for one dimensionless model and one set of rules, not for any device.
<!-- end -->

## 1 Introduction

<!-- sources: P01 P03 P04 P05 P11 P12 P16 P18 P19 P20 P28 P31 P36 -->
The registered title names a long-term direction, the control of fusion propulsion systems. This paper covers an early step only, and it simulates no plasma, reactor, nozzle or engine. It asks a narrower question that any such control study meets early: how can two ways of tuning a controller be compared without fooling ourselves?

A controller is a rule that reads a measurement and sets a command so that an output follows a target. Tuning means choosing the controller's settings. We compare two ways to tune the same controller. A grid search tries settings on a regular grid. Cross-entropy search draws settings at random and shifts its draws towards the settings that scored well. In this project, the title's 'AI-driven optimization' refers to derivative-free optimization-based controller tuning.
<!-- if: pending -->
Its evaluation is planned and has not been run.
<!-- end -->
<!-- if: result -->
It was evaluated once, in the run [run id].
<!-- end -->
Derivative-free means that the search uses only the score of each try, not a slope.

A tuning method can look good for the wrong reasons. We name four unfair ways to win a tuning comparison: **more tries** (one method runs the model more often than the other), **a test seen before** (a method is judged on cases already used to tune it), **the best of many runs** (the comparison is repeated and only the most favourable run is reported) and **an edited result file** (a number is changed after the run). The test bench has an answer to each (Table 1): an equal budget, enforced in code; separate unseen cases, used once; one registered final run, with every attempt logged; and fingerprints of the result files with a recomputation check.

The contribution is this bench and its procedure, not a claim about a method or a device. The model has one equation and no units and stands for no device. Apart from the budget, the safeguards are procedural: they leave an audit trail and do not prevent deliberate manual access. Exact repeats of runs have been shown on one computer only.
<!-- if: pending -->
The comparison itself has not been run. The rules are written, not signed, and this paper names no winner.
<!-- end -->
<!-- if: result -->
The comparison was run once, and Section 5 reports it with its limits.
<!-- end -->
Section 7 is kept apart from the rest: it describes exploratory extensions that are not evidence.

## 2 Related work

<!-- sources: P11 P14 P15 P16 P33 P35 -->
**PID tuning rules.** Rules for choosing the settings of a PID controller go back to Ziegler and Nichols [1]. Later rules derive the settings from a simple model of the process, for example the internal model control rule of Rivera, Morari and Skogestad [2]. The bench keeps this rule as a supporting reference that needs no search.

**The cross-entropy method.** Rubinstein presented the method for combinatorial and continuous problems [3]. It draws candidates from a probability distribution, keeps those with the lowest scores (the elite) and refits the distribution to them; we follow the tutorial of de Boer and co-authors [4]. The tutorial reports that the method can get trapped in a local minimum and that its convergence results hold only in the limit. We make no claim that cross-entropy search will give a lower error than the grid search: an equal or opposite result is a valid outcome.

**Equal budgets.** Studies of learning algorithms report that a reported gain can come from a larger computational budget rather than from the method [5], that a comparison should count the cost of tuning each method's settings [6], and that the tuning protocol, above all the search space, can be the most important factor in which method ranks higher ([7], a preprint). None of these studies concerns PID tuning, and we did not survey the control literature for the same question. We take one rule from them: the same number of tries, the same search space and the same scoring function for both searches.

**Fixing the analysis in advance.** Freedom in how data are collected, analysed and reported raises the rate of false-positive findings [8]. Fixing the questions and the analysis plan before seeing the outcomes keeps the test of a prediction apart from an explanation made afterwards [9]. Over-fitting while settings are chosen biases the estimate of performance, and this bias can be as large as the differences between the methods compared [10]. This is the reason to judge on cases never used for tuning.

**Intervals and background.** The bootstrap is a method for assessing the accuracy of an estimate [11, 12]. Bayesian optimization, used here only in the exploratory Section 7, is reviewed in [13]; Gaussian-process models are treated in the textbook [14].

## 3 Method

### 3.1 The model

<!-- sources: P04 P06 P07 P16 -->
The model is one equation in one dimensionless state $x$:

$$ x[k+1] = x[k] + \alpha\,(K\,u_{\mathrm{eff}}[k] - x[k]) + w[k] $$ (1)

Here $k$ counts time steps, $u_{\mathrm{eff}}$ is the command that reaches the model, $\alpha$ (with $0 < \alpha \le 1$) sets how fast the state follows the command, $K > 0$ is the gain and $w$ is a disturbance. The command passes through a limit and a delay of $d \ge 0$ whole steps:

$$ u_{\mathrm{app}}[k] = \mathrm{clip}(u_{\mathrm{cmd}}[k],\ u_{\min},\ u_{\max}), \qquad u_{\mathrm{eff}}[k] = u_{\mathrm{app}}[k-d] $$ (2)

The controller does not see $x$ itself, only the measurement $y[k] = x[k] + v[k]$, where $v$ is noise. Each case fixes $\alpha$, $K$, $d$, the target $r$, the disturbance and the noise before the run starts; the controller plays no part in drawing them. The model stands for no device.

### 3.2 The controller

<!-- sources: P08 -->
Both searches tune the same PID controller (Figure 1). At each step it forms the error $e[k] = r[k] - y[k]$ and the command

$$ u_{\mathrm{cmd}}[k] = K_p\,e[k] + I[k] + D[k] $$ (3)

The three settings are the gains $K_p$, $K_i$ and $K_d$; one try is one triple of gains. The term $I$ adds up $K_i\,e$ over time. The term $D$ is $K_d$ times a filtered rate of change of the measurement, with a minus sign. When the limit clips the command, a correction pulls $I$ back so that it does not keep growing. The filter and the correction follow fixed rules and are never tuned.

![**Figure 1.** The feedback loop. The controller compares the target with the measured state and sets a command, which is limited and delayed before it reaches the model. A disturbance acts on the model and noise on the measurement.](figures/fig1-loop.svg)

### 3.3 The score

<!-- sources: P09 P22 -->
The proposed primary score of a run is the integrated absolute error (IAE) between the target and the state:

$$ \mathrm{IAE} = dt \cdot \sum_{k=0}^{N-1} |\,r[k] - x[k]\,| $$ (4)

with $N$ steps in a run and a time step $dt = 1$. It is computed on the true state $x$, never on the noisy measurement, and over the whole run; lower means closer tracking. A run fails if it raises an error or produces a value that is not finite. A failed run is never dropped.

### 3.4 The two searches

<!-- sources: P10 P11 P13 P14 P15 -->
Each search proposes tries and gets one number back for each: $J$, the mean IAE of that try over an ordered list of tuning cases, or $J = +\infty$ if a run failed. Both searches return the try with the lowest $J$ among the tries they actually scored.

**Grid search.** Each gain range is covered by equally spaced values that include both ends. The product of the three counts equals the budget $M$ exactly. There is no random element.

**Cross-entropy search.** The gain ranges are mapped to a unit cube. The search keeps a mean and a spread for each gain and starts from the centre of the cube. In each iteration it draws $P$ tries from independent normal distributions, clips them to the cube, scores them, keeps the $E$ tries with the lowest $J$ (the elite), and sets the mean and the spread to those of the elite. The spread is not allowed below a floor. The search runs exactly $M/P$ iterations from one fixed seed, with no early stop and no restart. The general scheme follows the tutorial [4]; the normal distributions with clipping, the spread floor and the budget are our choices.

### 3.5 Equal budget

<!-- sources: P10 P11 P12 -->
The unit of the budget is the try, and one try costs one run of the model on every tuning case. Both searches get the same $M$, the same gain bounds, the same tuning cases in the same order and the same scoring function (Figure 2). This is enforced in code: a budget object counts the tries, refuses one try more than $M$, refuses to finish with fewer, and picks the returned try itself. A failed try still counts. Nothing is scored outside the budget.

![**Figure 2.** The two searches spend the same budget in different ways. Left: the grid search tries a fixed grid of settings. Right: cross-entropy search draws groups of settings and moves towards the lowest scores. Two of the three gains are drawn. Schematic, not data.](figures/fig2-searches.svg)

### 3.6 The order of work

<!-- sources: P16 P17 P18 P19 -->
The work follows five steps in a fixed order (Figure 3). The rules freeze records the test rules, the configuration and the version of the code, signed by the team. After tuning, the settings freeze records the gains found. The final test then runs the frozen controllers once on the unseen cases, and the results commit checks and stores the result files. One team member runs the tuning and the final test, and another reviews each step.

The cases form three sets that do not overlap: practice cases for development, tuning cases for the searches and unseen cases for the final test. Every attempt at the final test is written to a journal before any test input is generated. A repeat must name a recorded deviation, and exposed cases are never used again as unseen cases. These safeguards are procedural. They stop accidental early access and make repeats visible, but they do not prevent deliberate manual access: the seeds are in the repository, and local files can be read.

![**Figure 3.** The order of work, with the four unfair ways to win and the step that answers each.](figures/fig3-order.svg)

### 3.7 The file check

<!-- sources: P11 P12 P16 P18 P19 P20 P21 -->
Every practice or test run writes a per-case file, a summary and a manifest with a SHA-256 fingerprint [15] of each result file. One command recomputes the fingerprints and the summary from the per-case file, and fails if either differs. A fingerprint lets a reader detect that a file changed after it was written. It does not stop a person from rewriting a file together with its summary and its manifest; against that, the project relies on the reviewed history of the repository. Table 1 sums up the four answers and their limits.

**Table 1.** Four unfair ways to win a tuning comparison, the answer of the bench, and what each answer does not do.

<!-- cols: 17 47 36 -->
| Unfair way | Answer of the bench | What the answer does not do |
|---|---|---|
| More tries | Equal budget: the same number of tries, gain bounds, tuning cases and scoring function. A budget object in the code refuses any other count. | It does not show that the budget is enough for either search to converge. |
| A test seen before | Separate unseen cases, used once, after the settings are frozen. | It is a procedure with an audit trail, not a lock. |
| The best of many runs | One registered final run. Every attempt is written to a journal before any test input is generated. | It depends on the journal and the repository history being kept. |
| An edited result file | Fingerprints of the result files, and a check that recomputes the summary. | It detects a change against a trusted record, not a consistent rewrite of all files. |

## 4 Experimental setup

### 4.1 Cases and design values

<!-- sources: P16 P24 P26 P27 P28 -->
A case is one draw of the model parameters, a target, a disturbance and a noise sequence. Cases come in families. The draft has two: a step of the target, and a disturbance pulse. The test rules name the families on which the outcome is decided; the draft marks the step family for that, as an illustration. Both controllers meet exactly the same unseen cases, so each case gives one paired difference.
<!-- if: pending -->

Table 2 lists the planned design values from the rule proposal of 2 December 2026. The proposal is written, not signed, so every value in Table 2 is planned and may change before the rules are signed. The proposal itself notes that the statistical power of this design has not been shown.

**Table 2.** Planned design values (rule proposal of 2 December 2026; written, not signed).
<!-- end -->
<!-- if: result -->

Table 2 lists the design values as they stand in the rule proposal of 2 December 2026. The signed test rules are the authority, and the authors check Table 2 against them before submission. The proposal itself notes that the statistical power of this design has not been shown.

**Table 2.** Design values as written in the rule proposal of 2 December 2026. The signed test rules are the authority.
<!-- end -->

<!-- cols: 24 76 -->
| Item | Value |
|---|---|
| Budget | 1,000 tries for each search |
| Grid search | 10 × 10 × 10 settings |
| Cross-entropy search | 20 iterations of 50 tries, 5 elite; starting spread 0.25 and spread floor 0.02 of each gain range |
| Tuning cases | 32 per try, so 32,000 runs of the model for each search |
| Gain bounds | $K_p$ from 0.05 to 2.5; $K_i$ from 0 to 0.6; $K_d$ from 0 to 2.0 |
| Unseen cases | 400 per family |
| Bootstrap | 9,999 replicates; 95% percentile interval |
| Margin and failure cap | 0.5; 5% of the cases for each search |

### 4.2 Statistics

<!-- sources: P22 P23 -->
For each unseen case $i$, the paired difference is $\Delta_i = \mathrm{IAE}_i(\mathrm{ce}) - \mathrm{IAE}_i(\mathrm{grid})$: the score of the controller from cross-entropy search minus that of the controller from the grid search. Below zero favours cross-entropy search. If only the controller from cross-entropy search fails on a case, $\Delta_i = +\infty$; if only the controller from the grid search fails, $\Delta_i = -\infty$; if both fail, $\Delta_i = 0$, and the case counts as a failure for both. The summary is the lower median of the differences: with the $n$ values sorted, the value in position $\lceil n/2 \rceil$. It uses only the order of the values, so no arithmetic is done on infinite values.

The uncertainty is a paired percentile bootstrap. The cases are drawn again with replacement, within each family used for the outcome, from a recorded seed, and each draw gives one lower median. The 95% interval runs from the 2.5% to the 97.5% quantile of these medians, without interpolation. An infinite end of the interval is reported as unbounded. The failure counts are always reported next to the interval.

### 4.3 The outcome rule

<!-- sources: P24 P25 P26 P32 -->
The outcome is read from the interval by a rule fixed in advance (Table 3, Figure 4). Let $L$ and $U$ be the lower and the upper end of the 95% interval, and let $m$ be the margin: a difference smaller than $m$ is treated as too small to matter. The steps are tested in order, and the earliest step that applies decides.
<!-- if: pending -->
The planned values are $m = 0.5$ and a failure cap of 5% of the cases, which is 20 of 400. The margin is a project-specific choice: with $dt = 1$ it has the scale of half an error unit held for one step, and the proposal asks the team to record why it is appropriate.
<!-- end -->
<!-- if: result -->
The values used are $m$ = [margin] and a failure cap of [failure cap] of [n cases] cases. The margin is a project-specific choice.
<!-- end -->

**Table 3.** The outcome rule (proposal of 2 December 2026). A search "failed alone" on a case if its controller failed there and the other did not.

<!-- cols: 7 58 35 -->
| Step | Condition | Outcome |
|---|---|---|
| 1 | For either search, the number of failed cases is above the failure cap | Unclear |
| 2 | An end of the interval is missing or unbounded | Unclear |
| 3 | $U < -m$, and cross-entropy search did not fail alone more often than the grid search | Lower tracking error with cross-entropy search |
| 4 | $L > +m$, and the grid search did not fail alone more often than cross-entropy search | Lower tracking error with the grid search |
| 5 | $L > -m$ and $U < +m$ | No practical difference |
| 6 | Anything else, including an end exactly on the margin | Unclear |

![**Figure 4.** How the outcome rule reads the 95% interval of the median paired difference against the margin. Each bar is an example interval. Schematic, not data.](figures/fig4-rule.svg)

## 5 Results

### 5.1 The comparison

<!-- sources: P04 P18 P22 P23 P24 P25 P28 P32 P33 -->
<!-- if: pending -->
The final test has not been run. The test rules are written, not signed, and no attempt at the final test is recorded. Table 4 therefore shows the planned design and the words "not run". This paper reports no comparison and names no winner.

**Table 4.** The result table before the final test. Planned values are those of Table 2.

<!-- cols: 44 40 16 -->
| Quantity | Planned design | Result |
|---|---|---|
| Unseen cases in the comparison | 400 (planned) | not run |
| Median paired difference in tracking error, cross-entropy minus grid | lower median of the paired differences | not run |
| 95% interval of that median | percentile bootstrap, 9,999 replicates (planned) | not run |
| Failed cases for each search | counted; cap of 5% for each (planned) | not run |
| Outcome under the rule of Table 3 | one of four outcomes | not run |
| Date of the test and run identifier | not set | not run |
<!-- end -->
<!-- if: result -->
The final test was run once, on [date of test]. Table 4 gives the numbers. Below zero favours cross-entropy search.

**Table 4.** The result of the one final test, on unseen cases. Tracking error only.

<!-- cols: 60 40 -->
| Quantity | Value |
|---|---|
| Unseen cases in the comparison | [n cases] |
| Median paired difference in tracking error, cross-entropy minus grid | [IAE diff] |
| 95% interval of that median | [CI low] to [CI high] |
| Margin for a practical difference | [margin] |
| Failed cases, cross-entropy search and grid search | [failures C] and [failures B] (cap: [failure cap] for each) |
| Failed alone: cross-entropy search, grid search; failed for both | [only C failed], [only B failed]; [both failed] |
| Date of the test and run identifier | [date of test]; [run id] |
<!-- if: ce-better -->
| Outcome under the rule of Table 3 | Lower tracking error with cross-entropy search (step 3) |

Cross-entropy search gave lower tracking error than the equal-budget grid search. The whole 95% interval lies below the margin on the side of cross-entropy search, and cross-entropy search did not fail alone more often than the grid search ([only C failed] against [only B failed] cases). This is a statement about one dimensionless model, one budget, one set of gain bounds and one seed. It says nothing about other models or about any device.
<!-- end -->
<!-- if: grid-better -->
| Outcome under the rule of Table 3 | Lower tracking error with the grid search (step 4) |

The equal-budget grid search gave lower tracking error than cross-entropy search. The whole 95% interval lies above the margin on the side of the grid search, and the grid search did not fail alone more often than cross-entropy search ([only B failed] against [only C failed] cases). This is a statement about one dimensionless model, one budget, one set of gain bounds and one seed. It says nothing about other models or about any device. The plan counted this outcome as a valid result in advance.
<!-- end -->
<!-- if: no-difference -->
| Outcome under the rule of Table 3 | No practical difference (step 5) |

No practical difference in tracking error between the two searches. The whole 95% interval lies inside the margin, between −[margin] and +[margin]. This is a statement about one dimensionless model, one budget, one set of gain bounds and one seed. It says nothing about other models or about any device. The plan counted this outcome as a valid result in advance.
<!-- end -->
<!-- if: unclear -->
| Outcome under the rule of Table 3 | Unclear |

The test does not settle the question. [unclear reason] Under the rule, this is reported as it is. The unseen cases are now used. A repeat would need a recorded deviation and new unseen cases, so the test is not run again to get a clearer answer.
<!-- end -->
<!-- end -->

### 5.2 What works today

<!-- sources: P29 P30 P31 -->
Three engineering checks are on record. They concern the software, not the comparison.

- **Automated tests.** A delivery report of 7 December 2026 records 331 passing automated tests on the main branch.
- **The file check.** On a disposable copy of a run on practice cases, the check accepted the unchanged copy. After one newline was added to its per-case file, the check rejected the copy and named the changed file.
- **The repeat check.** A Python environment rebuilt from stored copies of the interpreter and the packages gave a record identical, byte for byte, to the original. Repeated synthetic runs gave identical lists of tries and identical summary files. Both checks were done on one computer with one system build.

### 5.3 Reproducibility

<!-- sources: P20 P34 P36 P42 -->
The file check is the command `python -m fusionmind.cli verify --summary <run folder>`. The engineering checks used CPython 3.11.18, NumPy 2.4.6 and pandas 3.1.1 on one macOS computer. The pictures of Section 7 come from `python -m fusionmind_exploratory --out <folder>`, in code that is not yet committed. Repository: [link]. Table 5 lists where each named method lives.

**Table 5.** Terms and where they point.

<!-- cols: 23 31 31 15 -->
| Term in this paper | Module | Test file | Run |
|---|---|---|---|
<!-- if: pending -->
| Cross-entropy search | `src/fusionmind/tuning/cem.py` | `tests/test_m4_source_tuners.py` | planned |
| Grid search | `src/fusionmind/tuning/grid.py` | `tests/test_preliminary_tuning.py` | planned |
<!-- end -->
<!-- if: result -->
| Cross-entropy search | `src/fusionmind/tuning/cem.py` | `tests/test_m4_source_tuners.py` | [run id] |
| Grid search | `src/fusionmind/tuning/grid.py` | `tests/test_preliminary_tuning.py` | [run id] |
<!-- end -->
| Exploratory Bayesian search | `src/fusionmind_exploratory/bayes.py` | `tests/test_exploratory_bayes.py` | exploratory |

## 6 Limitations

<!-- sources: P04 P14 P15 P17 P19 P21 P24 P26 P27 P28 P31 P35 -->
- **The model.** It has one equation and no units. No plasma, reactor, nozzle or engine is simulated, so nothing here is a statement about a device. The parameter ranges are illustrative assumptions.
- **The comparison.** It covers one controller, two searches, one budget, one set of gain bounds and one seed for cross-entropy search. It says nothing about the two methods in general.
<!-- if: pending -->
- **The state today.** The comparison itself has not been run, so nothing in this paper says which search gives the lower tracking error.
<!-- end -->
<!-- if: result -->
- **One test.** The result in Section 5 comes from one final test on one model under one set of rules. It was not repeated.
<!-- end -->
- **The safeguards.** They are procedural, with one operator and one reviewer. The seeds are in the repository and local files can be read, so deliberate manual access is not prevented. There is no technical control against two people working at once.
- **The file check and the repeats.** The check detects a change against a trusted record. A consistent rewrite of a result file, its summary and its manifest would pass the check alone. Exact repeats are shown on one computer with one system build only.
- **The statistics.** The power of the design and the coverage of its interval have not been shown. The margin is a choice of the team.
- **The sources.** The published evidence for the unfair ways comes from other fields. References marked † still await confirmation by the authors.

## 7 Exploratory extensions

<!-- sources: P36 P37 P38 P39 P40 -->
<!-- class: note -->
> **Read this section apart from the rest.** Everything in it is exploratory. It uses practice cases only, it is not evidence, and it is not part of the comparison of Sections 3 to 5. The code is on two branches and is not yet committed, merged or reviewed by a human. Nothing here says which search gives a lower error. Label of every picture and number: `exploratory · dev split · not evidence`.

**A plug-in interface.** A search method of another author can be plugged into the bench. It needs a name and one function that receives the scoring function, the gain bounds, the budget and a seed. The bench gives every plugged-in method the same practice cases in the same order, the same bounds, the same number of tries and the same seed. After the run it checks what the method did: exactly the budget, every try through the budget object and inside the bounds, no use of global random state. The report has one row per method, in the order asked for, and no ranking.

**A third search.** The exploratory third search is a Bayesian optimization search written with NumPy only. It fits a Gaussian-process model to the scores seen so far, picks the next try by an expected-improvement rule, and spends its budget through the same budget object as the two main searches. Figure 5 shows one run of this method alone. It is not compared with the grid search or with cross-entropy search, and no such comparison should be read into it.

**A harder model.** The exploratory harder model puts a second lag behind the model of Section 3 and keeps the delay:

$$ x_1[k+1] = x_1[k] + \alpha\,(K\,u_{\mathrm{eff}}[k] - x_1[k]) + w[k], \qquad x_2[k+1] = x_2[k] + \beta\,(x_1[k] - x_2[k]) $$ (5)

The output is $x_2$, and $\beta = 0.3$ is an illustrative choice. The model is still simplified and dimensionless and describes no device. Figure 6 shows it next to the one-equation model for the same practice inputs under one fixed, hand-set controller; it illustrates the models, not a search. To become evidence, these parts would have to be reviewed and merged, written into the test rules before any tuning, and tested on unseen cases of their own.

![**Figure 5.** Trace of one run of the exploratory search: 48 tries on 8 practice cases, seed 1. Each dot is the score of one try (mean IAE over the practice cases). The line is the lowest score so far. One method only. `exploratory · dev split · not evidence`](figures/fig5-trace.svg)

![**Figure 6.** The one-equation model and the exploratory second-order model for the same practice inputs under one fixed, hand-set controller. Left: a step of the target. Right: a disturbance pulse. `exploratory · dev split · not evidence`](figures/fig6-models.svg)

## 8 Conclusion

<!-- sources: P04 P05 P12 P17 P19 P28 P32 P33 -->
We built a test bench and a procedure for comparing two ways to tune one PID controller on a one-equation, dimensionless model. The bench has an answer to each of four unfair ways to win: an equal budget, unseen cases used once, one registered final run, and a check of the result files. The budget is enforced in code; the other answers are procedural and leave an audit trail.
<!-- if: pending -->
The comparison has not been run, and the rules are written, not signed. Until the one final test is run under signed rules, this paper makes no statement about which search gives the lower tracking error. The next steps are fixed: sign the rules, tune, freeze the settings, run the final test once, and report the outcome whatever it is.
<!-- end -->
<!-- if: ce-better -->
Cross-entropy search gave lower tracking error than the equal-budget grid search. On [n cases] unseen cases the median paired difference was [IAE diff], with a 95% interval from [CI low] to [CI high]. The statement holds for this model, this budget and these rules, and for nothing beyond them.
<!-- end -->
<!-- if: grid-better -->
The equal-budget grid search gave lower tracking error than cross-entropy search. On [n cases] unseen cases the median paired difference was [IAE diff], with a 95% interval from [CI low] to [CI high]. The statement holds for this model, this budget and these rules, and for nothing beyond them.
<!-- end -->
<!-- if: no-difference -->
No practical difference in tracking error between the two searches. On [n cases] unseen cases the median paired difference was [IAE diff], with a 95% interval from [CI low] to [CI high]. The statement holds for this model, this budget and these rules, and for nothing beyond them.
<!-- end -->
<!-- if: unclear -->
The test does not settle the question. [unclear reason] On [n cases] unseen cases the median paired difference was [IAE diff], with a 95% interval from [CI low] to [CI high]. We report this as it is and do not repeat the test to get a clearer answer.
<!-- end -->
No plasma, reactor, nozzle or engine was simulated, and no claim about any device is made.

## Author contributions

<!-- sources: P02 -->
Sanzhar Kuralbay: model, searches, test rules. Yelzhan Turatbek: dashboard, visual design. [name]: [role]. [name]: [role]. This list is to be completed and confirmed by the team.

## Use of AI tools

<!-- sources: P35 P41 -->
This statement is a draft for the team to confirm. Here the words "AI tools" mean software assistants used by the authors, not the method studied. AI coding assistants were used under human direction for code, review, documentation and these materials, including the drafting of this paper and its figures. The repository holds written rules for such assistants; their status is "proposed". Under these rules, people own every scientific decision, approval and sign-off, and the protected runs are human-only: one designated team member runs the tuning and the final test by hand. References located by an assistant are marked † until an author has checked them. [The team lists the tools used and confirms or corrects each sentence.]

## References

<!-- class: refs -->
1. † J. G. Ziegler, N. B. Nichols (1942). Optimum Settings for Automatic Controllers. Transactions of the ASME 64(8), 759-765. DOI 10.1115/1.4019264.
2. Daniel E. Rivera, Manfred Morari, Sigurd Skogestad (1986). Internal Model Control. 4. PID Controller Design. Industrial & Engineering Chemistry Process Design and Development 25(1), 252-265. DOI 10.1021/i200032a041.
3. † Reuven Rubinstein (1999). The Cross-Entropy Method for Combinatorial and Continuous Optimization. Methodology and Computing in Applied Probability 1(2), 127-190. DOI 10.1023/A:1010091220143.
4. Pieter-Tjerk de Boer, Dirk P. Kroese, Shie Mannor, Reuven Y. Rubinstein (2005). A Tutorial on the Cross-Entropy Method. Annals of Operations Research 134(1), 19-67. DOI 10.1007/s10479-005-5724-z.
5. † Mario Lucic, Karol Kurach, Marcin Michalski, Sylvain Gelly, Olivier Bousquet (2018). Are GANs Created Equal? A Large-Scale Study. Advances in Neural Information Processing Systems 31 (NeurIPS 2018). arXiv:1711.10337.
6. † Prabhu Teja Sivaprasad, Florian Mai, Thijs Vogels, Martin Jaggi, François Fleuret (2020). Optimizer Benchmarking Needs to Account for Hyperparameter Tuning. Proceedings of the 37th International Conference on Machine Learning, PMLR 119:9036-9045. arXiv:1910.11758.
7. † Dami Choi, Christopher J. Shallue, Zachary Nado, Jaehoon Lee, Chris J. Maddison, George E. Dahl (2019). On Empirical Comparisons of Optimizers for Deep Learning. arXiv preprint arXiv:1910.05446.
8. † Joseph P. Simmons, Leif D. Nelson, Uri Simonsohn (2011). False-Positive Psychology: Undisclosed Flexibility in Data Collection and Analysis Allows Presenting Anything as Significant. Psychological Science 22(11), 1359-1366. DOI 10.1177/0956797611417632.
9. † Brian A. Nosek, Charles R. Ebersole, Alexander C. DeHaven, David T. Mellor (2018). The preregistration revolution. Proceedings of the National Academy of Sciences 115(11), 2600-2606. DOI 10.1073/pnas.1708274114.
10. † Gavin C. Cawley, Nicola L. C. Talbot (2010). On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. Journal of Machine Learning Research 11(70), 2079-2107. https://jmlr.org/papers/v11/cawley10a.html
11. † B. Efron (1979). Bootstrap Methods: Another Look at the Jackknife. The Annals of Statistics 7(1), 1-26. DOI 10.1214/aos/1176344552.
12. Bradley Efron, Robert Tibshirani (1985). The Bootstrap Method for Assessing Statistical Accuracy. Behaviormetrika 12(17), 1-35. DOI 10.2333/bhmk.12.17_1.
13. † Bobak Shahriari, Kevin Swersky, Ziyu Wang, Ryan P. Adams, Nando de Freitas (2016). Taking the Human Out of the Loop: A Review of Bayesian Optimization. Proceedings of the IEEE 104(1), 148-175. DOI 10.1109/JPROC.2015.2494218.
14. † Carl Edward Rasmussen, Christopher K. I. Williams (2006). Gaussian Processes for Machine Learning. The MIT Press. ISBN 0-262-18253-X. DOI 10.7551/mitpress/3206.001.0001.
15. † National Institute of Standards and Technology (2015). Secure Hash Standard (SHS). Federal Information Processing Standards (FIPS) 180-4, August 2015. DOI 10.6028/NIST.FIPS.180-4.

<!-- class: refnote -->
References marked † were located and checked online by an AI assistant; the authors confirm each before submission.
