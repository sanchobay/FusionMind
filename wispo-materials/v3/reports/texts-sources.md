# Sources of the jury answers, the Russian crib and the drill sheets (kit v3)

These texts use the facts F01 to F43 (`SOURCES.md` in the folder above the kit version), N01 to N09 (`SOURCES-v2.md`) and V01 to V08 (`SOURCES-v3.md`) unchanged.
This file adds the facts that are new in the texts (T01 ...).

How to read a line: `where: file:line` — “words copied from that line”.

Labels: `main` is the repository at `origin/main` (commit `6de9fde`, read through the worktree `C:\Projects\FusionMind-wt\feature\open-benchmark`), `package` is the science owner's package of 7 December 2026, `kit` is `C:\Projects\FusionMind-presentation`, `v3` is `C:\Projects\FusionMind-presentation\v3`.

Nothing was read from `results/tier1-v1/test` or `results/tier1-v1/tune`. No program of the project was run.

## Facts

### T01 · The one sentence that may explain the words "AI-driven optimization" of the title
Used in: jury answer 4; "Words to keep out"; mock-judge fact sheet and forbidden claims; crib (what not to say).
- `main: docs/ADR-004.md:8` — “In this project, the title's 'AI-driven optimization' refers to derivative-free optimization-based controller tuning.”
- When it may be said: `main: docs/ADR-004.md:8` — “One explanatory sentence only, and only after C is evaluated”
- `main: docs/TRD.md:396` — “only once C is implemented and evaluated; before that:”
- `main: docs/TRD.md:401` — “never "AI"”
- In the kit without a result the answer says the sentence and then marks this part of the title as "a planned step". That wording waits for the science owner's yes.

### T02 · The safeguards are a procedure with an audit trail, not a lock
Used in: jury answers 6, 10, 13 and 14; follow-ups "So it cannot be cheated?" and "Why not keep the test seeds secret?"; mock-judge fact sheet; rubric.
- `main: docs/TRD.md:371` — “These are procedural safeguards with an audit trail”
- `main: docs/TRD.md:372` — “They prevent *accidental* early access to held-out data and make repeats visible.”
- `main: docs/TRD.md:372` — “the seeds are in the repository and local files can be read”
- Why the seeds are not secret: `main: docs/ADR-007.md:44` — “Secret test seeds: they hurt reviewer reproducibility.”
- What a record cannot show: `package: 03-Team-review/G4-I-review.md:24` — “They cannot establish unrecorded activity.”
- `package: 01-Jury-materials/Jury-Q-and-A.md:18` — “Deliberate access to files and seeds remains possible.”

### T03 · The log of attempts
Used in: jury answers 7, 10 and 14; follow-up "Where is the final test data?"; mock-judge fact sheet.
- `main: docs/ADR-007.md:21` — “before any test input is generated”
- `main: docs/ADR-007.md:21` — “The file is committed with the results, even after an interruption.”
- `main: docs/ADR-007.md:21` — “Anything other than one completed attempt is disclosed”
- A second run needs a written reason: `main: docs/TRD.md:350` — “must name a RESEARCH_LOG deviation entry”
- `package: 01-Jury-materials/Jury-Q-and-A.md:12` — “An interrupted attempt remains in the journal.”
- Today the log is empty: `main: docs/RESEARCH_LOG.md:477` — “No attempts yet.”
- In a kit built with a result, "one attempt, started and completed" is a statement about the real log. The science owner confirms it before use.

### T04 · What a result covers
Used in: jury answers 1 and 2 in a kit built with a result; crib (how to read slide 9 aloud); rubric.
- Tracking error only: `main: docs/TRD.md:267` — “The Tier 1 question is about **tracking performance only**”
- One tuning run, one seed: `main: docs/ADR-006.md:82` — “The result depends on the single seed (A7).”
- `main: docs/ADR-006.md:114` — “No restarts, no runs with several seeds, no choosing between seeds.”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:35` — “leaves uncertainty about sensitivity to the training cases and seed”
- No difference in error says nothing about failures: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:32` — “Tracking equivalence does not establish equivalent failure rates.”
- No claim was made in advance: `main: docs/ADR-006.md:174` — “No superiority claim.”

### T05 · How the difference and its interval are computed
Used in: jury answer 15; follow-ups "What is a 95% interval?", "What is the margin?" and "Why the median and not the average?".
- `main: docs/ADR-008.md:11` — “Negative favours C.”
- `main: docs/ADR-008.md:60` — “the lower median of Δ over all keys in E”
- `main: docs/ADR-008.md:60` — “It is well defined with ±∞ values, because only sorting is used.”
- `main: docs/ADR-008.md:61` — “a paired percentile bootstrap”
- `main: docs/ADR-008.md:64` — “the 95% CI is the empirical 2.5% and 97.5% quantiles of the replicates”
- A failed run counts as the worst value: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:22` — “for C-only failure use +∞”
- The margin: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:16` — “Practical margin 0.5 IAE”
- The limit that is said with the interval: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:16` — “No demonstrated power or coverage for this design.”
- The margin and the 95% are said only in a kit built with a result. The margin goes through the placeholder.

### T06 · Failed runs are counted, never dropped
Used in: jury answers 15 and 16; follow-up "What is a failed run?".
- `main: docs/TRD.md:291` — “An episode that raises, or produces a non-finite output or metric, still **counts against the budget**.”
- `main: docs/ADR-008.md:40` — “**Failed episodes are never dropped.**”
- `package: 01-Jury-materials/Jury-Q-and-A.md:12` — “They consume tuning budget and remain visible in evaluation counts and paired analysis.”
- The limit on failed runs in the rule: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:24` — “name the controller(s) that exceeded the 5% cap”

### T07 · The two checks after the final test
Used in: jury answer 9 in a kit built with a result ("Who checked the result?").
- `main: docs/TRD.md:351` — “tag and commit order”
- `main: docs/TRD.md:351` — “summary = recomputation from `episodes.csv`”
- `package: 05-G2-team-only/Human-only-workflow.txt:9` — “Ancestry verifies the tag order and journal and replays tuning; summary recomputes the test summary from episodes.csv and checks payload hashes.”
- The commands exist: `main: src/fusionmind/cli.py:29` — “check payload/summary consistency”
- `main: src/fusionmind/cli.py:34` — “verify test-run tags, journal and tuning replay”
- Who is named: `v3: result-slots/RESULT.toml:20` — “the person who ran "verify --ancestry" and "verify --summary"”
- The answer names the science owner because the brief of these texts says so. The name is compared with `verified_by` before use.

### T08 · A change after the rules are fixed needs a new version and new unseen cases
Used in: jury answers 16 and 23; answer 1 for the unclear outcome.
- `main: docs/TRD.md:335` — “Any change to an immutable item requires a new protocol version”
- `main: docs/TRD.md:362` — “The cases already exposed are never reused as held-out data.”
- Work on practice cases is not evidence: `main: docs/ADR-007.md:33` — “its results are **never confirmatory evidence**”

### T09 · One main comparison is named in the rules
Used in: jury answer 17.
- `main: docs/TRD.md:276` — “**Primary comparator**”
- `main: docs/TRD.md:310` — “**Primary contrast C − B2 (decision rule)**”
- `package: 01-Jury-materials/Jury-Q-and-A.md:10` — “The equally budgeted grid is the planned primary comparator.”
- `main: docs/ADR-006.md:134` — “The only confirmatory evidence is the single held-out evaluation”
- Why not a more advanced search: `main: docs/ADR-006.md:171` — “implementation complexity, or a new dependency, for a three-gain problem”

### T10 · What the exploratory work is today (details behind V07)
Used in: jury answers 17, 19 and 20; follow-up "Is the third search machine learning?"; mock-judge fact sheet.
- A harder model exists: `v3: reports/explore.md:16` — “`SecondOrderPlant(beta)`”
- No search was run on it: `v3: reports/explore.md:162` — “The search was not run on the harder models.”
- `v3: reports/explore.md:163` — “The harder models are shown under one fixed”
- The plug-in works on practice cases only: `v3: reports/openbench.md:19` — “one shared objective over all 8 practice cases”
- `v3: reports/openbench.md:20` — “No function and no command-line option takes a split.”
- One row per search, no ranking: `v3: reports/openbench.md:22` — “one row per tuner in the order given; no”
- The name of the third search: `v3: _tools/briefs/texts.md:65` — “Bayesian-optimization tuner: a Gaussian-process model with an expected-improvement rule”
- The label: `v3: _tools/briefs/texts.md:67` — “`exploratory · dev split · not evidence`”
- The two reports are written by helper agents about code that is not committed and not reviewed by a person. The fact of record is V07.

### T11 · "Output" in place of "thrust", and the label of the Mars picture
Used in: jury answers ("Words to keep out"); crib (what not to say); mock-judge forbidden claims.
- `kit: TASK-WIS13.md:31` — “replace "thrust" with "output" everywhere on screen”
- `kit: SANZHAR-BRIEF-RU.md:125` — “Illustrative example. The mission is not simulated; only the controller's response is real.”
- `v3: _tools/briefs/jury-mode.md:38` — “Replace "thrust" with "output" EVERYWHERE a visitor can see it”
- `v3: _tools/briefs/jury-mode.md:65` — “Illustrative example. The mission is not simulated; only the controller's response is real.”
- These lines are the task and the brief of the dashboard work. The screen itself is on the branch `feature/jury-mode`, not committed. The dashboard was not run for these texts.

### T12 · An interval without a finite end
Used in: jury answer 15 for the unclear outcome; crib (how to read slide 9 aloud).
- `v3: _tools/kit.py:139` — “return "no lower end" if number < 0 else "no upper end"”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:25` — “a missing or unbounded L or U is inconclusive”

### T13 · What to show and say if the dashboard does not start
Used in: crib (section "Try to cheat"); drill for 20 minutes.
- The film: `v3: demo/README.md:14` — “This is a recording of the same check, on practice data.”
- The offline page of the package: `package: 02-Offline-demo/Open-offline-demo.html:22` — “Artifact integrity”
- `package: 02-Offline-demo/Open-offline-demo.html:27` — “Previously recorded on a disposable development copy.”
- What to say over that page: `kit: v2/video/VIDEO-NOTES.md:28` — “This is the recorded output of our file check.”
- `package: 03-Team-review/Engineering-evidence.md:16` — “Playback uses this already-recorded output.”
