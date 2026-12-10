# Brief: fallback videos of the dashboard's jury view (WIS-13 tail, item 3)

Owner: Elzhan. Lead: the chat that launched you. Deadline: 20:20 on 2026-12-08 (Almaty). If you cannot finish, stop cleanly by then (see "Stop") and report what is left.

## Goal

Two short MP4 films of the NEW dashboard (jury view), to play if the live demo does not start. Each with one preview frame (PNG) and one short README for both. Recorded the same way as in version 2 (Playwright page screencast + ffmpeg), only the browser page, never the desktop.

1. `v3\demo\Fallback-try-to-cheat.mp4` (about 30 s) and `v3\demo\Fallback-try-to-cheat.png`: the screen "Try to cheat". Follow the timing of `v3\demo\TRY-TO-CHEAT-30s.md` (read it): 0 s the sealed screen; about 5 s a number is typed into the field (type `5.2` visibly, character by character, into the field of one case); about 15 s "run the file check" is pressed; about 20 s the answer "seal broken · rejected" with the row "Changed" (old and new value) is on screen and stays readable for several seconds; about 27 s "put the sealed copy back" is pressed and the sealed screen is shown to the end. Preview frame: the rejected state.
2. `v3\demo\Fallback-bench.mp4` (20 to 30 s) and `v3\demo\Fallback-bench.png`: the bench with ONE controller, "Legacy controller (unchanged)", and the permanent practice label `dev split · illustrative · not evidence` readable. Start from the Overview for a few seconds if it helps, then the bench. Do NOT show "Your own settings" (it draws a before/after comparison) and do NOT show the Mars example (an open question about vehicle pictures).
3. `v3\demo\README.md`, in Russian, short: a table (file, what is in it, length, when to show it); for the try-to-cheat film the lines to say over it, which are the lines of `TRY-TO-CHEAT-30s.md` with the first line replaced by "This is a recording of the same check, on practice data."; one line on how the films were made (the command), and that nothing in them compares the two searches.

## Hard rules for the picture (check every frame you extract)

- **No replay.** The bench shows a key "replay" (or "play" with reduced motion) once a run has finished: `dashboard/ui/assets/bench.js:655-658` (`playKey()`, shown when `phase === "sealed"`) and `bench.html:16`. Neither word, and no such key, may be visible in ANY frame. Find an honest sequence that never shows it (for example: the start state with the legacy controller chosen and the label visible, one run while its trace is drawing, and the film ends before the run finishes; read `bench.js` around `finish()`, `play()`, `run()` (lines ~650-730) to see what appears when). Do not change the app, do not inject CSS or scripts that hide or alter anything, do not cover a part of the page with an overlay. If it truly cannot be done, record the bench without a run and say so in the report.
- **No winner.** No word or number that says which search, controller or setting is better: no "better", "best", "worse", "beats", "winner", "improved", no score table, no two controllers side by side. Only the jury view (do NOT set `FM_DASHBOARD_MODE`).
- No "MOCK", "pending", "TBD", "thrust", "[wording", "Tier 1" anywhere in the frame.
- Whatever `record_video.py` lays over the picture (the small plate in the left margin) must read exactly `dev split · illustrative · not evidence`, or be left out. The pointer it draws to show clicks is fine.
- 1920 x 1080, light theme, no audio, nothing scaled or cropped.

## How (reuse, do not reinvent)

- Version-2 method: `v3\_tools\record_video.py` (screencast over CDP, PNG frames, ffmpeg) and `v3\_tools\record_dashboard.ps1` (starts the dashboard headless on 8501, guards, stops only its own process). Copy them to NEW files `v3\_tools\record_jury.py` and `v3\_tools\record_jury.ps1` and change the copies; leave the originals as they are.
- Start the app from the jury-mode worktree, not from `C:\Projects\FusionMind`: `$env:PYTHON = 'C:\Projects\FusionMind\.venv\Scripts\python.exe'` and `C:\Projects\FusionMind-wt\feature\jury-mode\dashboard\run_dashboard.ps1` (or the worktree's `dashboard\run.py --port <p> --headless` with `PYTHONPATH=<worktree>;<worktree>\src`), `PYTHONDONTWRITEBYTECODE=1`. Keep record_dashboard.ps1's guard that refuses to start if a folder `results\tier1-v1\test` exists (a `Test-Path` only; never list or open anything in it).
- How the previous helper drove the jury view (selectors, Streamlit 1.67 text field `stTextInputRootElement`, waiting for reruns): `v3\_tools\build\jury2\shots2.py` and `serve.ps1`. Read them; do not run them as they are.
- Screen texts and keys of Try to cheat: `C:\Projects\FusionMind-wt\feature\jury-mode\dashboard\views\tamper_check.py` (lines 140-265). Keys are drawn in lower case by the kit's CSS.
- Playwright Python: `C:\Projects\fm-tools\venv\Scripts\python.exe` (no Pillow there). `ffmpeg` and `ffprobe` are on PATH. Make contact sheets or scaled stills with ffmpeg if you want them.
- Scratch (raw frames, logs, stills): `v3\_tools\build\video3\`. Only the five deliverables go into `v3\demo\`.

## Limits

- Lock: every Streamlit or browser run under `v3\_tools\lock.ps1 acquire -Owner video3-<PID>` ... `release -Owner video3-<PID>` (status: `lock.ps1 status`). The lead may need the lock for short paper prints; release it between recordings.
- One Streamlit and one browser at a time. Stop every process you started (by PID) before you end. Ports 8501/8502: check they are free first.
- Never write into the worktree or the repository; nothing in git (no add, commit, push, stash, checkout). Never read `results/tier1-v1/test` or `results/tier1-v1/tune`. Never open `.env`. Never touch `C:\Users\TRXpc\a360*`. No installs. Nothing sent or uploaded. Never bare `python`.
- Do not touch `v3\video\`, the templates in `v3\_tools\templates\`, the demo script or any other kit file: the lead updates references after you report.
- Budget (Elzhan's rule): no repeated recordings unless a frame breaks a rule above; look at frames at reduced scale; at most about 12 images viewed in all.

## Check before you report

Extract stills at the key moments (try-to-cheat: 0, 6, 16, 21, 25, 29 s; bench: start, mid-run, last frame) and look at them. Run a text check of what each screen said (record_video.py writes such a file) for the words in "Hard rules". `ffprobe` each MP4: duration, 1920x1080, no audio stream.

## Stop

By 20:20 at the latest: stop your processes, release the lock, write the report, end your turn.

## Report

`v3\reports\video.md`, two parts:
1. Engineering: what was made (paths, durations, sizes), the exact commands, what you looked at and what you saw (frame by frame, short), the rule checks with their real output, what is left or could not be done.
2. Human decisions: unchanged, pending human sign-off.
