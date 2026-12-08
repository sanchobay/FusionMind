# Sources for version 3

Version 3 uses the facts F01 to F43 of `SOURCES.md` in the folder above and N01 to N09 of `SOURCES-v2.md` in this folder, unchanged.
This file adds the facts that are new in version 3 (V01 ...). The facts of the jury answers are in `reports/texts-sources.md` (T01 ...), the facts of the paper in `reports/paper-sources.md` (P01 ...).

How to read a line: `where: file:line` — “words copied from that line”.
The quotes are checked by a script: `_tools/check_sources_v3.py` opens each file, reads the line and looks for the quoted words.

Where the files are:

| Label | Place |
|---|---|
| `main` | branch `origin/main` of `C:\Projects\FusionMind`, read with `git show` |
| `package` | `C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07\` |
| `repo` | working tree of `C:\Projects\FusionMind`, branch `feature/m6-dashboard` |
| `kit` | the folder above this one (version 1) |
| `v3` | this folder |
| `jury` | working tree `C:\Projects\FusionMind-wt\feature\jury-mode` (not committed) |
| `openbench` | working tree `C:\Projects\FusionMind-wt\feature\open-benchmark` (not committed) |
| `explore` | working tree `C:\Projects\FusionMind-wt\feature\exploratory-tuners` (not committed) |

Nothing was read from `results/tier1-v1/test` or `results/tier1-v1/tune`. No tuning run and no test run was started.
The three working trees hold new code that is not committed and not reviewed by a person. Their line numbers can move until the owner commits them.

## Facts

### V01 · The contribution line
Used in: slide 1; both speeches; handout; paper (abstract); jury answers.
- `v3: REFRAME.md:7` — “A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked results and edited files.”
- Said aloud: `v3: REFRAME.md:18` — “FusionMind is a test bench that keeps a tuning claim honest”
- “Cherry-picked” is explained the first time it is said: `v3: REFRAME.md:24` — “chosen afterwards because they look good”
- The check against the table of banned words (`main: docs/TRD.md:394-401`) is written out in `REFRAME.md`, section 3.
- Status: proposed. The science owner's yes to the line and to the word “fair” is still awaited.

### V02 · Four unfair ways to win, and what the bench does about each
Used in: slide 2; 3-minute speech (slides 2, 5, 6, 7, 8); handout; paper (introduction); jury answers.
- More tries. Answer: the same budget. `main: docs/TRD.md:287` — “The budget is **M candidate evaluations**”; `main: docs/TRD.md:291` — “The same rule applies to both tuners”; `main: docs/TRD.md:292` — “**No re-evaluation outside the budget.**”
- A test seen before. Answer: unseen cases, generated only for the one authorized attempt. `main: docs/TRD.md:350` — “the sampler can generate only the registered test keys for that attempt”
- The best of many runs. Answer: one final run, and every attempt is logged. `main: docs/TRD.md:350` — “`--rerun --deviation <id>` must name a RESEARCH_LOG deviation entry”; `main: docs/TRD.md:357` — “`ATTEMPTS.jsonl` is committed with the results, **including** when a run was interrupted or failed.”
- An edited result file. Answer: the file check. `main: docs/TRD.md:351` — “`cli verify --summary` (summary = recomputation from `episodes.csv`)”; the command exists: `main: src/fusionmind/cli.py:23` — “verify = sub.add_parser("verify")” and `main: src/fusionmind/cli.py:27` — “"--summary",”
- The limit that is always said with it: `main: docs/TRD.md:372` — “They do **not** prevent deliberate manual access”. So the kit says “a procedure, not a lock” and never “cannot be cheated”.

### V03 · A second run would show in the log
Used in: 3-minute speech (slide 6); jury answers.
- `main: docs/TRD.md:350` — “If `results/tier1-v1/test/ATTEMPTS.jsonl` contains an earlier entry”
- `main: docs/TRD.md:372` — “make repeats visible”

### V04 · Try to cheat: one changed number in a copy is rejected
Used in: slide 8; 3-minute speech (slide 8); `demo/TRY-TO-CHEAT-30s.md`; handout (step 4); jury answers.
- The answer of the file check: `jury: dashboard/views/tamper_check.py:178` — “The file check rejected the copy.”
- The saved files are not touched: `jury: dashboard/views/tamper_check.py:190` — “Only read, and unchanged. The copy was deleted.”
- The label on the practice data: `jury: dashboard/backend/claims.py:49` — “dev split · illustrative · not evidence”
- The caption under the Mars example, always on: `jury: dashboard/backend/claims.py:46` — “Illustrative example. The mission is not simulated; only the controller's response is real.”
- No comparison before the final test: `jury: dashboard/backend/claims.py:63` — “Final comparison not run”
- What is true without the new screen: F17 (a changed file is caught by the file check).
- Status: new code in a working tree, not committed, not reviewed by a person. Its own checks: `v3/reports/jury.md`; the lead's: `v3/COMMITS.md`, section 3.

### V05 · The outcome rule
Used in: result slots (`result-slots/RESULT-SLOTS.md`); slide 9 with a result; both speeches with a result; paper (result section); jury answers.
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:21` — “Exact outcome rule · December 2 refined proposal · test in listed order”
- Step 1: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:24` — “If c+j > 20 or b+j > 20 of 400, report inconclusive for tracking”
- Step 2: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:25` — “a missing or unbounded L or U is inconclusive”
- Step 3: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:26` — “If U < −0.5 and c ≤ b, C is practically superior.”
- Step 4: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:27` — “If L > +0.5 and b ≤ c, B2 is practically superior.”
- Step 5: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:28` — “If L > −0.5 and U < +0.5, practical equivalence in tracking under the proposed rule.”
- Step 6: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:29` — “Otherwise inconclusive.”
- Who applies it and when: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:32` — “Humans apply the proposed rule only after preregistration and completed ancestry/summary verification.”
- Why the failed runs are always shown next to the outcome: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:32` — “Tracking equivalence does not establish equivalent failure rates.”
- Status: a proposal, not signed. The rule has four outcomes, not three: the grid search can come out ahead.
- Words of the kit: “gave lower tracking error” for “practically superior”, “no practical difference” for “practical equivalence in tracking”, “does not settle the question” for “inconclusive”.
- The kit applies the same steps in `_tools/kit.py` (`apply_rule`) only to check the outcome a person wrote into `RESULT.toml`. Its self-test: `_tools/test_kit.py`, 37 checks.

### V06 · The numbers of the final test
Used in: slide 9, both speeches, handout and paper, only in a kit built with a result.
- Today there is no result: `v3: result-slots/RESULT.toml:16` — “done = false”
- Where each number comes from: `v3: result-slots/RESULT.toml:10` — “block = "E-P", variant = "0", contrast = ["C", "B2"]”; `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:32` — “select summary.comparisons entry with block=E-P, variant="0", contrast=["C","B2"]”
- The numbers are typed by a person into `RESULT.toml`. No number of the final test is in this kit, and no program of the kit reads the result folders.

### V07 · Open bench, a third search method, a harder model
Used in: slide 10; 3-minute speech (slide 10); handout (“started”); paper (exploratory section); jury answers.
- Open bench, the way to plug in a tuner: `openbench: src/fusionmind_openbench/api.py:28` — “class TunerPlugin(Protocol):”; one example tuner: `openbench: src/fusionmind_openbench/examples/random_search.py:22` — “class RandomSearch:”
- A plugged-in tuner cannot take the name of a method of the comparison: `openbench: src/fusionmind_openbench/registry.py:13` — “RESERVED = frozenset({"b1", "b2", "c", "c_nom", "legacy_ffp", "pid_fixed"})”
- Practice cases only: `openbench: src/fusionmind_openbench/cases.py:3` — “Only the practice (dev) split can be reached from here.”
- No ranking: `openbench: src/fusionmind_openbench/README.md:19` — “It does not rank tuners.”; `openbench: src/fusionmind_openbench/README.md:21` — “It is not evidence.”
- A third search method: `explore: src/fusionmind_exploratory/bayes.py:43` — “class BayesSearch:”; `explore: src/fusionmind_exploratory/README.md:11` — “A third search method, for illustration.”
- A harder model, two kinds: `explore: src/fusionmind_exploratory/plants.py:34` — “class SecondOrderPlant:”; `explore: src/fusionmind_exploratory/plants.py:71` — “class SoftLimitPlant:”
- The label on every output: `openbench: src/fusionmind_openbench/__init__.py:7` — “LABEL = "exploratory · dev split · not evidence"”; `explore: src/fusionmind_exploratory/__init__.py:7` — “LABEL = "exploratory · dev split · not evidence"”; `explore: src/fusionmind_exploratory/README.md:25` — “It is not evidence.”
- Both packages sit beside the core and change none of its files: `explore: src/fusionmind_exploratory/README.md:5` — “sits beside the core package `fusionmind` and never changes it”
- Status: new code in two working trees, not committed, not reviewed by a person. No number from it is in the kit.

### V08 · How the file check can be passed by someone who rewrites everything
Used in: `demo/TRY-TO-CHEAT-30s.md`; jury answers.
- `main: docs/TRD.md:296` — “Rewriting a candidate score together with the corresponding summary, manifest and lock can preserve hash consistency.”
- `main: docs/TRD.md:296` — “Git ancestry establishes the relationships between the reviewed preregistration, code, tune results and gains revisions.”
- The same limit is written at the bottom of the screen “Try to cheat”: `jury: dashboard/views/tamper_check.py:36` — “Rewriting the summary and the fingerprints as well would pass this file check.”

### V09 · How the result reaches the dashboard, and what it says
Used in: `result-slots/RESULT-SLOTS.md` (section “The dashboard”, written by `_tools/build_texts.py`); `result-slots/RESULT.toml` (last comment); `result-slots/INSERT-RESULT.cmd`.
- The dashboard reads the run folder, not the kit: `jury: dashboard/backend/results.py:4` — “results/<suite>/test/<run_id>/{episodes.csv, summary.json, manifest.json}”; `jury: dashboard/backend/results.py:5` — “results/<suite>/test/ATTEMPTS.jsonl”
- In the checkout it is started from: `jury: dashboard/backend/paths.py:7` — “ROOT = Path(__file__).resolve().parents[2]”; `jury: dashboard/backend/paths.py:12` — “RESULTS_DIR = ROOT / "results"”
- One switch, no setting: `jury: dashboard/backend/results.py:15` — “The state is the dashboard's one switch for a result”; `jury: dashboard/backend/results.py:17` — “No setting does it.”
- The eight checks, as the screen names them: `jury: dashboard/views/results.py:38` — “Record is in the current format”; `jury: dashboard/views/results.py:39` — “Test used the unseen cases”; `jury: dashboard/views/results.py:40` — “Code matches a saved version”; `jury: dashboard/views/results.py:41` — “Record names the fixed rules and settings”; `jury: dashboard/views/results.py:42` — “Record is marked as the final test”; `jury: dashboard/views/results.py:43` — “Attempt is recorded, start to finish”; `jury: dashboard/views/results.py:44` — “Files match their fingerprints”; `jury: dashboard/views/results.py:45` — “Summary matches the single runs”. Order and stop at the first failure: `jury: dashboard/views/results.py:243` — “The checks run in this order; after a failure the rest do not run.”
- The menu entry: `jury: dashboard/ui/page.py:22` — “("results", "Results"),”
- Status line and the last row of the Overview: `jury: dashboard/backend/claims.py:24` — “experiments pending”; `jury: dashboard/backend/claims.py:29` — “controller tuners implemented and evaluated on unseen cases”; `jury: dashboard/backend/claims.py:63` — “Final comparison not run”; `jury: dashboard/backend/claims.py:64` — “Final comparison run, once, on unseen cases”; `jury: dashboard/backend/claims.py:66` — “Final comparison: the saved record failed a file check”
- The four sentences: `jury: dashboard/backend/claims.py:86` — “Cross-entropy search gave lower tracking error than the equal-budget grid search.”; `jury: dashboard/backend/claims.py:89` — “The equal-budget grid search gave lower tracking error than cross-entropy search.”; `jury: dashboard/backend/claims.py:92` — “No practical difference in tracking error between the two searches.”; `jury: dashboard/backend/claims.py:94` — “The test does not settle the question.”; always under them: `jury: dashboard/backend/claims.py:96` — “One final test, on unseen cases. Tracking error only.”
- The reason lines when the test is unclear: `jury: dashboard/backend/results.py:467` — “Both searches failed in more than {share} of the cases.”; `jury: dashboard/backend/results.py:472` — “failed in more than {share} of the cases.” with the names `jury: dashboard/backend/results.py:459` — “("Cross-entropy search", c + j),” and `jury: dashboard/backend/results.py:460` — “("The grid search", b + j),”; `{share}` is `jury: dashboard/backend/results.py:452` — “share = f"{cap:.0%}"”, 5% for `jury: dashboard/backend/results.py:70` — “FAILURE_CAP = 0.05”; `jury: dashboard/backend/results.py:475` — “The 95% interval of the difference has no finite end.”; `jury: dashboard/backend/results.py:485` — “The interval lies on one side, but the failed runs point the other way.”; `jury: dashboard/backend/results.py:489` — “The 95% interval of the difference lies partly inside ±{margin:g} and partly outside.”, ±0.5 for `jury: dashboard/backend/results.py:69` — “MARGIN = 0.5”
- The numbers on the screen: `jury: dashboard/views/results.py:61` — “Median paired difference”; `jury: dashboard/views/results.py:65` — “95% interval”; `jury: dashboard/views/results.py:68` — “Cases”; `jury: dashboard/views/results.py:69` — “cross-entropy search · grid search”; each count includes the cases where both failed: `jury: dashboard/views/results.py:158` — “p.ce_only_failed + p.both_failed”; `jury: dashboard/views/results.py:150` — “both failed in the same case”; sign and three decimals: `jury: dashboard/views/results.py:131` — “{value:+.3f}”; the run on the seal: `jury: dashboard/views/results.py:196` — “the last part of the run's name”
- Status: new code in a working tree, not committed, not reviewed by a person (see V04).
