# Sources for version 2

Version 2 uses the facts F01 to F43 of `SOURCES.md` in the folder above, unchanged.
This file adds the facts that are new in version 2 (N01 ...) and says what version 2 no longer uses.

How to read a line: `where: file:line` — “words copied from that line”.
The quotes are checked by a script: `_tools/check_sources_v2.py` opens each file, reads the line and looks for the quoted words.

Where the files are:

| Label | Place |
|---|---|
| `main` | branch `origin/main` of `C:\Projects\FusionMind`, read with `git show` |
| `package` | `C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07\` |
| `repo` | working tree of `C:\Projects\FusionMind`, branch `feature/m6-dashboard` |
| `kit` | the folder above this one (version 1) |

Nothing was read from `results/tier1-v1/test`. No simulation, tuning run or test run was started.
The only program of the project that ran is the dashboard, for the recording (see N07).

## Facts

### N01 · The contribution line
Used in: slide 2; both speeches; handout; Q&A 7 and “What is your contribution?”; mock-judge fact sheet.
- `kit: SANZHAR-BRIEF-RU.md:48` — “A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.”
- Why “one-equation” and not “first-order”: `kit: SANZHAR-BRIEF-RU.md:44` — “надёжнее «one-equation model»”
- The line has none of the words of the table `main: docs/TRD.md:394-397`, and neither “AI”, “intelligent” nor “optimization” (`main: docs/TRD.md:401` — “or be marked "planned"”).
- Status: proposed to Sanzhar in that brief. His yes is still awaited.

### N02 · Live runs carry the label “dev split · illustrative · not evidence”
Used in: slide 8; 3-minute speech (slide 8); the label in the corner of every film; Q&A “What does "dev split" mean?”.
- `main: docs/TEST_PLAN.md:198` — “live runs are labelled "dev split · illustrative · not evidence"”
- `main: docs/IMPLEMENTATION_PLAN.md:30` — “any live runs labelled "dev split · illustrative · not evidence"”
- `main: docs/IMPLEMENTATION_PLAN.md:181` — “offline runs of the legacy demo and of dev-split illustrative episodes”
- `main: docs/IMPLEMENTATION_PLAN.md:182` — “backup recording”
- The two pictures of the offline demo carry the same label inside the image (`package: 02-Offline-demo/legacy-step.png`, `legacy-disturbance.png`; seen in the recorded frames).

### N03 · The practice data is a handful of cases
Used in: slide 8 (“Practice cases only”); 3-minute speech (after the illustration); Q&A “Which one won on your practice data?” and “What does "dev split" mean?”.
- `main: configs/suites/tier1-v1.toml:10` — “dev = 4”
- `kit: SANZHAR-BRIEF-RU.md:73` — “в dev по 4 на семейство, всего 8”
- `kit: SANZHAR-BRIEF-RU.md:100` — “A handful of practice cases is too few to tell.”

### N04 · No date for the final test is in force
Used in: slide 10 and handout (the slot “[date from Sanzhar]”); Q&A “When exactly will you run the final test?”; the note at the end of the 3-minute speech.
- `package: START-HERE.md:15` — “The timetable proposal in the G2 records is inactive.”
- `package: 05-G2-team-only/G2-review/Calendar-for-team-approval.md:2` — “This schedule requires approval from both teammates before it takes effect.”
- The calendar proposes days for the next steps (its lines 9 to 11). Version 2 states none of them.

### N05 · The number of matched pairs is not confirmed
Used in: slide 7 and handout (“synthetic runs repeat byte for byte, on one computer”, no count); both speeches (no count); Q&A “How many repeated runs matched?”; the fourth screen of the demo is left out of the main film.
- `package: 03-Team-review/Engineering-evidence.md:7` — “Three paired synthetic runs matched”
- `package: 05-G2-team-only/Runtime-and-evidence/evidence/comparison.json:11` — “test_t_tun_10_exact_replay_acr0”
- `package: 05-G2-team-only/Runtime-and-evidence/evidence/comparison.json:17` — “test_t_tun_10_exact_replay_acr0”
- In that record the second and the third pair have the same name and the same hashes (lines 12 to 14 and 18 to 20). So the record shows two different pairs and one repeat. Until Sanzhar confirms the count, version 2 says “repeated synthetic runs” without a number. What is true either way is F20.

### N06 · Rules for the title, the status line and the limits
Used in: slide 1 and the top of the handout (title, subtitle and status in one view); slide 9 (status and limits).
- `main: docs/TRD.md:385` — “it must be accompanied by”
- `main: docs/TRD.md:386` — “A reduced-order, fusion-propulsion-inspired control and optimization study.”
- `main: docs/TRD.md:387` — “a status line stating what is”
- `main: docs/TRD.md:389` — “the subtitle and the status line appear in the same view, slide or page”
- `main: docs/TEST_PLAN.md:198` — “the materials list accepted vs. pending milestones and say "experiments pending"”
- `main: docs/TEST_PLAN.md:201` — “The limitations slide lists the [S] assumptions, the [F] items, and the held-out-protection limitation”
- The line “Team sign-off so far: project start, foundation” (F40) left slide 9 and is on the handout.

### N07 · What the dashboard films show
Used in: `video/Fallback-dashboard.mp4`, `video/Fallback-dashboard-tamper-only.mp4`; the lines to say in `video/VIDEO-NOTES.md`.
- How it was started: `repo: dashboard/run.py:3` — “python dashboard/run.py [--port 8501] [--headless]”
- The check is the project's own, on a temporary copy: `repo: dashboard/backend/tamper.py:8` — “Verification is the repository's own check for a dev run”
- `repo: dashboard/backend/tamper.py:4` — “is only read;”
- `repo: dashboard/backend/tamper.py:93` — “refusing to edit anything under results/”
- Tamper check screen: `repo: dashboard/views/tamper_check.py:19` — “the saved record of the practice runs, under a seal. Alter one number and the seal breaks.”
- `repo: dashboard/views/tamper_check.py:79` — “A fingerprint is a short code computed from a file. Change the file and the code changes.”
- `repo: dashboard/views/tamper_check.py:80` — “The change is made in a temporary copy. The saved files are only read.”
- `repo: dashboard/views/tamper_check.py:99` — “The check rejected the altered copy.”
- `repo: dashboard/views/tamper_check.py:133` — “Untouched copy”
- `repo: dashboard/views/tamper_check.py:138` — “Altered copy”
- `repo: dashboard/views/tamper_check.py:143` — “Saved files”
- `repo: dashboard/views/tamper_check.py:148` — “Temporary copy”
- The limit of the check, shown on the same screen: `repo: dashboard/views/tamper_check.py:178` — “Rewriting the summary and the fingerprints as well would pass this file check.”
- Overview screen: `repo: dashboard/views/overview.py:11` — “a study that compares two ways for a computer to find controller settings, and where that study stands today.”
- `repo: dashboard/backend/claims.py:44` — “Simulator and scoring code”
- `repo: dashboard/backend/claims.py:45` — “Test rules fixed in advance”
- `repo: dashboard/backend/claims.py:46` — “Controller settings fixed in advance”
- The tag on the number: `repo: dashboard/backend/claims.py:34` — “MOCK · practice data, not the final result”
- Three texts of the dashboard that do not follow the rules of this kit. They are flagged in `STATUS.md` and in `video/VIDEO-NOTES.md`:
  - `repo: dashboard/views/overview.py:22` — “Here that quantity is engine thrust, as an illustration only.”
  - `repo: dashboard/backend/claims.py:25` — “[wording pending Sanzhar]”
  - `repo: dashboard/backend/claims.py:22` — “finals deliverable: Tier 1 only”
- The number on the screen (11.5517, altered to 10.3965) is one saved value of one practice run. It compares nothing.

### N08 · The formula and its legend on the handout
Used in: handout (“how it works”).
- `main: docs/TRD.md:200` — “x[k+1] = x[k] + α·(K·u_eff[k] − x[k]) + w[k]”
- “α, K: constants”: `main: docs/TRD.md:201` — “`0 < α ≤ 1`, `K > 0`”
- “u_eff: limited, delayed command”: `main: docs/TRD.md:148` — “actuator.apply(u_cmd[k])”
- `main: docs/TRD.md:150` — “u_eff[k] = actuator.delayed(u_applied[k])”
- “w: disturbance”: `main: docs/TRD.md:212` — “disturbance[k] = w[k]”
- `package: 01-Jury-materials/Poster-text.md:13` — “A delayed, clipped actuator command drives a single dimensionless state.”

### N09 · Planned numbers that version 2 does not state
Used in: nowhere. The mock-judge prompt lists them as a forbidden claim.
- `kit: SANZHAR-BRIEF-RU.md:105` — “по 400 новых случаев на семейство и 1000 проб на каждый поиск”
- They are planned and not signed. Version 2 names no size of the final test and no number of tries until Sanzhar allows it (decision 4 in that brief).

## What version 2 no longer uses

- F19, the count of matched pairs (“3/3” on slide 7 of version 1): replaced by wording without a number. See N05.
- F18, the Python rebuild: the fourth screen of the demo is not shown, so the rebuild is not mentioned.
- The label “legacy demo · illustrative · not evidence” of version 1, slide 8: replaced by the label of N02.
- The formula left slide 4 (F12) and is on the handout (N08).

## Numbers that are measured, not quoted

| Number | Where | How it was obtained |
|---|---|---|
| 132 words, 1:01 | 1-minute speech | `_tools/count_words.py` counts the words of the spoken lines (those that start with `>`); time is words ÷ 130 × 60 |
| 377 words, 2:54 | 3-minute speech | same script |
| 19, 54, 30, 25, 32, 27, 27, 103, 35, 25 words | 3-minute speech, per slide | same script |
| 25, 17, 20, 22, 27, 26, 25, 21, 27, 25 words | slides 1 to 10, without the title | `_tools/build_deck_v2.py` counts the words it puts on each slide; the full table is `slides/word-counts.md` |
| 260 words | handout | `_tools/make_handout.py`; the formula, its legend and the words in the drawing are not counted |
| 51.4, 34.3, 51.0 and 64.6 seconds | the four films | `ffprobe` on each file |
| second marks of each screen | `video/VIDEO-NOTES.md` | the recorder writes the time of every click (`_tools/build/video/*-marks.json`) |
| 30, 19 and 33 words; 32, 23 and 28 words | lines to say over the films | counted by `_tools/self_check.py`; at 130 words per minute every line is shorter than its screen |

All times must be checked with a stopwatch at rehearsal.

## Visual style

Same colours and fonts as version 1 (`SOURCES.md`, “Visual style of the slides”). The handout adds one character from another font: the Greek α in the formula is set in Consolas, because Barlow and Martian Mono do not have it.
