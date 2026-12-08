# Brief for helper `jury-2` (task WIS-13), 2026-12-08, from the lead

You continue the work of helper `jury`, which was stopped at 17:12 because of a model budget.
Its code is consistent and on disk, nothing is committed: dashboard tests 270 passed, ruff clean.
You finish the jury mode of the dashboard (milestone M2).

## Read first, in this order

1. `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` — the rules for every helper. Binding.
2. `C:\Projects\FusionMind-presentation\v3\_tools\briefs\jury-mode.md` — the original brief. Still valid.
3. `C:\Projects\FusionMind-presentation\v3\reports\jury.md` — the handover: what is done, files, checks,
   and "Left to do, in order" (section 4).
4. `C:\Projects\FusionMind-presentation\TASK-WIS13.md`, section "Additions", point B (what the owner asked for).

Worktree: `C:\Projects\FusionMind-wt\feature\jury-mode` (branch `feature/jury-mode`, base `feature/m6-dashboard`).
Write only under `dashboard/` there, and scratch files under `C:\Projects\FusionMind-presentation\v3\_tools\build\jury2\`.

## What to do, in this order (times are limits, not targets)

1. Section 4 of the handover, points 1 to 6, in that order: look at the Try to cheat screenshots and fix
   what is off; screenshots in the dark theme and at 1920x1080, 1366x768, 1366x650 and 1536x740 for the
   Overview, the bench and Try to cheat (every state of Try to cheat: sealed, number typed, rejected,
   put back, not a number); `check_app.py` with `--out <scratch file>` (never its default, which overwrites
   a tracked file); the developer view once; the three reviews. Look at every screenshot you take with
   your own eyes. Fix what you find, then take the screenshots again.
   The three reviews: read and apply `C:\Projects\FusionMind\.claude\skills\design-critique\SKILL.md`,
   `...\ux-writing\SKILL.md` and `...\web-design-guidelines\SKILL.md` (use the Skill tool if you have it).
   Fix what matters for a juror who sees the screen for one minute; list the rest in the report.
   The owner's taste: plain adult wording, calm, minimal text, no extra buttons, no exclamation marks,
   a non-specialist understands each screen in a minute.
2. Point 5, the result screen: see it in a browser through a scratch wrapper outside the repository (for
   example a small script under `v3\_tools\build\jury2\` that points the app's loader at a scratch folder
   holding a clearly made-up run, as the tests do in pytest's tmp folder), not through a change of the app
   made just for this. Name every such screenshot `madeup-...png` and keep it in scratch: it is never shown
   as a result. Never create, copy or fake anything under any `results/` folder of the worktree or of
   `C:\Projects\FusionMind`. Check the width of the interval cell with the widest values you can think of.
   If a wrapper is not possible without touching the app, check the width with a test or by reasoning, and say so.

Notes from the lead, who looked at `shots-a\cheat-1-start` and `cheat-7-typed-rejected` (1366x768 light):
the screen reads well and fits. Two points for your review, your call: the saved values show 15 decimals
(`10.524129078200534 changed to 5.2`), which is honest but long for a juror; and the Overview scrolls at
1366x650 (a maximised browser on a laptop): make it fit if that is simple and loses no needed text,
otherwise say so. Try to cheat and the bench must not scroll at 1366x768 and 1920x1080.
3. Point 7, the docs: `dashboard/README.md` (start command, the two views, Try to cheat, the result slot),
   `dashboard/EXPLAIN-RU.md` (short plain Russian; it still describes two controllers and thrust),
   `dashboard/design/DECISIONS.md` (append new decisions after the last one, same format),
   `dashboard/design/GAPS_FOR_SANZHAR.md` (add: the Mars picture versus the project's rule against vehicle
   imagery, kept as an illustration with a permanent caption, the owner decides; the branch is 7 commits
   behind main; MARGIN and FAILURE_CAP come from the unsigned rule proposal of 2 December 2026).
4. Point 8: the core suite once, under the lock, with the lead's script (about 6 minutes):
   `powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v3\_tools\run_suite.ps1 -Tree C:\Projects\FusionMind-wt\feature\jury-mode -Log C:\Projects\FusionMind-presentation\v3\_tools\build\jury2\suite.log -Owner jury2-suite`
   Never while a browser or Streamlit of yours runs.
5. Compatibility with main (the handover's first risk: this branch's core expects
   `fusionmind-verification-v1`, main has v2). In a scratch folder under `v3\_tools\build\jury2\main-plus-dashboard\`:
   export `origin/main` with read-only git
   (`git -C C:\Projects\FusionMind -c core.autocrlf=false -c core.eol=lf archive --format=tar origin/main | tar -x -C <folder>`),
   copy this worktree's `dashboard/` over it (all files, also the new untracked ones), then run there with
   `PYTHONPATH=<folder>;<folder>\src`: the dashboard tests, `ruff check --no-cache .` and
   `ruff format --check --no-cache .` (that is what CI will lint after a merge). Do not fix main's code.
   If dashboard tests fail only there, find out why and fix the dashboard so that it works on BOTH cores
   if that is small and safe; otherwise describe exactly what fails and why. No `git fetch`.
6. Optional, only if 1 to 5 are done before 19:40: record a new fallback film of Try to cheat, page only,
   never the desktop. Copy `C:\Projects\FusionMind-presentation\v2\_tools\record_video.py` to your scratch
   folder and adapt it (new keys: `.st-key-cheat-row-<case>`, `.st-key-cheat-value input`,
   `.st-key-cheat-auto`, `.st-key-cheat-check`, `.st-key-cheat-back`; check the real keys in
   `views/tamper_check.py`). Output: `C:\Projects\FusionMind-presentation\v3\video\Fallback-try-to-cheat.mp4`
   (1920x1080, about 30 seconds). Look at frames of it (ffmpeg to PNG) before you report it.
7. Report: rewrite `C:\Projects\FusionMind-presentation\v3\reports\jury.md` as one complete report of the
   branch (keep its structure: done, files, engineering verification with the real output lines, not done
   and risks, existing tests changed, proposed commit, PR text, human decisions). Include the exact `git add`
   list. End your turn with a short summary for the lead.

Time: points 1 to 5 and the report by 19:40. If time runs short, skip point 6 and report what is left.

## Limits (in addition to AGENT-RULES.md)

- Never `git add`, commit, push, stash, switch, checkout, fetch, reset or clean. Read-only git only.
- Never touch `C:\Projects\FusionMind` (the owner's checkout; read-only, and `git archive` from it is read-only).
- One Streamlit and one browser at a time, under the lock (`lock.ps1 acquire -Owner jury2`, release right
  after, also after a failure). Port 8502. Stop every process you started, by PID, including the child
  that owns the port. Do not run the core suite while your browser runs.
- The lock is also used by the lead (PowerPoint) and the paper helper (Chromium for the PDF). If it is busy,
  do other work (docs) and try again.
- Do not change existing tests except where the jury mode changes the behaviour they test; say each change
  in the report. Never skip, delete or weaken a test.
- No installs. Never bare `python`: core venv `C:\Projects\FusionMind\.venv\Scripts\python.exe` with
  `PYTHONPATH=<worktree>;<worktree>\src` and `PYTHONDONTWRITEBYTECODE=1`; Playwright venv
  `C:\Projects\fm-tools\venv\Scripts\python.exe -I -B`. pytest always with `-p no:cacheprovider`, ruff with `--no-cache`.
- Never open `results/tier1-v1/test` or `tune`, never `.env`, nothing under `C:\Users\TRXpc\a360*`.
