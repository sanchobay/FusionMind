# Brief: jury mode of the dashboard passes the delivery review (task WIS-14, item 5)

You are a helper of the lead agent. Owner: Elzhan (product). Science owner: Sanzhar. Today is 8 December 2026,
Almaty time; code freeze 9 December 14:00. Write your report in English; files meant for Elzhan in Russian,
files meant for Sanzhar in English. Plain adult wording, no filler, no emoji, no exclamation marks.

## Hard limits (no exceptions)
- No git writes of any kind (no add, commit, push, stash, checkout, branch, rebase, reset). Read-only git is fine.
  `C:\Projects\FusionMind` stays on `feature/m6-dashboard` at `eb1f04e`; do not edit anything there.
- Edit only `dashboard/` inside the worktree `C:\Projects\FusionMind-wt\feature\jury-mode`. Never touch `src\fusionmind`.
- Never open or list `results\tier1-v1\test` or `results\tier1-v1\tune`, `.env`, keys or tokens. No protected runs:
  no `tune`, `test`, `replay` or `verify --ancestry` commands of the project.
- No installs, nothing sent or uploaded. Do not touch `C:\Users\TRXpc\a360*`, other Claude sessions, Windows Terminal pid 30492.
- Folders v1, v2, v3 of `C:\Projects\FusionMind-presentation` and the package `C:\Projects\FusionMind-presentation\sanzhar-2026-12-08`
  are read-only. Leave `C:\Projects\FusionMind-presentation\v4\poster-brief` alone. Write only in the worktree's `dashboard/`
  and in `C:\Projects\FusionMind-presentation\v4\` (demo\, reports\, COMMITS.md, FOR-SANZHAR-offline-demo-fixes.md, _tools\build\dashboard\).
- One Streamlit, one browser, one test run at a time on this PC, each under the lock
  `C:\Projects\FusionMind-presentation\v4\_tools\lock.ps1 acquire|release -Owner <unique name, e.g. dash-<PID>>`.
  The lead agent uses the same lock for PowerPoint and Chromium; wait for it, never break it.
- Never call bare `python`. Interpreter: `C:\Projects\FusionMind\.venv\Scripts\python.exe` with `PYTHONPATH=<worktree>\src`.
  pytest with `-p no:cacheprovider`, ruff with `--no-cache`, `PYTHONDONTWRITEBYTECODE=1`.
- Budget: the owner's weekly limit is tight. No repeated runs of the same check; one full dashboard test run at the end.
  Aim to finish within about two hours. If something blocks you, write it down and stop.

Read first: the memory notes in `C:\Users\TRXpc\.claude\projects\C--Projects-FusionMind\memory\` (`fusionmind-environment-gotchas.md`,
`fusionmind-hard-limits.md`), then `C:\Projects\FusionMind-presentation\v3\reports\jury.md` (what jury mode is and how it was built),
`C:\Projects\FusionMind-presentation\v3\COMMITS.md` section 3 (its 36 files and the PR text).

## What to do
1. Read the review rules in the package (read-only):
   `...\sanzhar-2026-12-08\FusionMind-Team-Only-Handoff-2026-12-08\Human-acceptance-records\02-Acceptance-forms\03-M6-I-Delivery-review.txt`,
   `...\WISPO-December-08-baseline\04-Team-only\December-07-Team-review\G4-I-review.md` (section "M6-I and public claims review"),
   `...\WISPO-December-08-baseline\04-Team-only\Dashboard-handoff\Integration.md` (section "Public mode").
   Where they name planned features (banner, Run, Assumptions, Claims, Legacy, T-UI-01..05, T-INT-07), read their definitions
   read-only in `C:\Projects\FusionMind-wt\feature\open-benchmark\docs\` (that worktree is `origin/main` 6de9fde): `TEST_PLAN.md` §8, `IMPLEMENTATION_PLAN.md` §7.
2. Make jury mode pass that checklist with the smallest honest changes:
   - Hide the Results screen completely in jury mode: no navigation entry, and `?screen=results` (or any unknown screen) falls back
     to the overview. Keep its code reachable in developer mode only.
   - Hide the Mars picture (the illustrative mission image) in jury mode; keep it in developer mode. Imagery in jury mode is a
     generic feedback loop only, nothing that suggests a device or a vehicle.
   - No headline final-error metric and no comparative numbers anywhere in jury mode. "experiments pending" stays visible on every
     jury screen; every plot carries "dev split · illustrative · not evidence"; axes are dimensionless.
   - Title, subtitle and the status line appear together. Main line, word for word (the team's canon):
     "A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model."
     Replace any older main line in jury mode with it.
   - Assumptions and claims: if jury mode has no place that states the simplifying assumptions (one dimensionless state, no plasma,
     reactor or engine), what is claimed and what is not, the same-host limit of the exact repeats and the procedural limit of the
     unseen-case safeguards, add the smallest plain-text panel that does. Do not build big new screens.
   - No internal codes on screen (G0, G1, G2, G2b, G4-I, M2, M6-I, C-05, [S], [F], T-XXX-NN, Tier 1, B2 and the like),
     no "both teammates" (the team is three people), no "thrust", no "winner", no "replay" in jury mode.
   - Telemetry off and offline launch: check the Streamlit config and that nothing is fetched from the network.
   Keep the "Try to cheat" screen as it is unless a rule above requires a change there.
3. Checks, once each, at the end: dashboard tests (`-m pytest dashboard/tests -p no:cacheprovider -q` in the worktree, under the lock),
   ruff check and ruff format --check on `dashboard/` (both clean), and the app check `dashboard/design/final/check_app.py`
   for the jury screens (it needs the app on port 8501; always pass `--out <file under v4\_tools\build\dashboard\>`).
   Look at fresh screenshots of the three jury screens yourself (light theme, 1920x1080 and one laptop size such as 1366x650).
4. Films: if your changes alter what the "Try to cheat" screen or the bench shows, or if the existing films
   (`v3\demo\Fallback-try-to-cheat.mp4`, `v3\demo\Fallback-bench.mp4`) show the Mars picture or anything now hidden, re-record them
   into `v4\demo\` with `C:\Projects\FusionMind-presentation\v4\_tools\record_jury.ps1 -Film cheat` and `-Film bench`
   (it writes to v4\demo and uses the v4 lock). No replay key, no winner, nothing comparative in any frame; check the words in the
   frames as the v3 report `v3\reports\video.md` describes. If nothing changed on those screens, copy the two films, their PNG frames
   and `README.md` from `v3\demo\` into `v4\demo\` unchanged. Either way `v4\demo\Fallback-try-to-cheat.png` must show the rejected state.
5. Write `C:\Projects\FusionMind-presentation\v4\COMMITS.md` (Russian, commands for Elzhan): copy `v3\COMMITS.md`, mark sections 1 and 2
   (exploratory-tuners, open-benchmark) with one line "не для WISPO: код в защищённый период не добавляется; коммит по решению команды",
   and rewrite section 3 (jury-mode) from the actual `git status` of the worktree: base, the exact file list for `git add`, the commit
   message, the push line, the PR base and text, and the test numbers you measured with the time. Every file in a `git add` line must exist.
6. Read `...\WISPO-December-08-baseline\02-Offline-demo\Open-offline-demo.html` (Sanzhar's file, read-only; it is large, search it)
   and write `C:\Projects\FusionMind-presentation\v4\FOR-SANZHAR-offline-demo-fixes.md` in English: a short numbered list of fixes for
   him, each with the exact text on screen (or the line), what is wrong ("Both teammates" while the team is three; internal codes such as
   G2 and G4-I on screen; anything that reads as a result, a winner or a claim the materials do not make) and the replacement text.
   Do not change his file.
7. Report in `C:\Projects\FusionMind-presentation\v4\reports\dashboard.md`: what you changed (file, what, why, which checklist line),
   what you checked and the numbers, what you could not satisfy and why, whether the films were re-recorded, and anything Elzhan
   or Sanzhar must decide. Then reply to the lead with a summary of at most 15 lines.
