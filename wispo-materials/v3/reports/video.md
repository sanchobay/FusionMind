# Report: fallback films of the dashboard's jury view (WIS-13 tail, item 3)

Helper `video3`, on the brief `v3\_tools\briefs\video-3.md`. Written 2026-12-08, 19:06 Almaty. Lock owners used: `video3-31556` (probe), `video3-31420` (try-to-cheat film), `video3-30848` (bench film), each released at the end of its run.

## BLOCKED: two decisions for the lead (read first)

1. **"pending" is in every frame of both films. Removing it would mean hiding part of the page.**
   - The jury view draws a status line at the bottom of every screen: "Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending". It comes from `dashboard/backend/claims.py:20-24` and is drawn by `app.py:44` through `kit.nameplate`. At 1920x1080 it sits at y = 1024-1047, inside the frame.
   - The bench also prints "Practice cases only: an illustration, not a result. Experiments pending." (`bench.html:57`). This sentence stays while no verified final result is loaded (`views/break_it.py:21`).
   - The brief's rule says no "pending" anywhere in the frame. It also says not to hide, cover or crop anything. Both cannot hold, so I recorded the page as it is.
   - This is the project's honest status line, not a placeholder such as "pending Sanzhar". Whether the rule meant placeholders is a decision for you or Elzhan. If the word must go, only a change to the app can remove it, and that is out of my scope.
2. **The bench film has no run.**
   - While a run draws (6.2 s), the jury bench shows the line "Running: closer to the target is better." (`bench.js:22`, set in `play()` at line 698).
   - When the run ends, the bench shows the "replay" key (`playKey()`, `bench.js:655-658`).
   - So every frame of a run breaks one of two rules: the word "better", or the replay key. As the brief allows, I recorded the bench without a run.
   - The line compares nothing: one controller, and how to read its trace. If you decide it is acceptable, a run that ends before the seal can be added to `take_bench` in a few lines. That variant is not written and not recorded.

## 1. Engineering verification

### Made

| Path | What | Length | Size |
|---|---|---|---|
| `v3\demo\Fallback-try-to-cheat.mp4` | Try to cheat, timed to `TRY-TO-CHEAT-30s.md` | 31.0 s | 728,310 bytes |
| `v3\demo\Fallback-try-to-cheat.png` | Preview: the rejected state. The lossless screencast frame at 16.32 s, 1920x1080 | - | 165,442 bytes |
| `v3\demo\Fallback-bench.mp4` | Overview, then the bench with "Legacy controller (unchanged)" alone, no run | 26.0 s | 727,661 bytes |
| `v3\demo\Fallback-bench.png` | Preview: the bench as it opens. Raw frame at 5.60 s, 1920x1080 | - | 194,265 bytes |
| `v3\demo\README.md` | In Russian: the table, the lines to say over the try-to-cheat film, how the films were made | - | 2,636 bytes |
| `v3\_tools\record_jury.py` | Copy of `record_video.py`, changed (see below) | - | - |
| `v3\_tools\record_jury.ps1` | Copy of `record_dashboard.ps1`, changed (see below) | - | - |

Both films are H.264 yuv420p, 30 fps, 1920x1080, light theme, no audio. The originals `record_video.py` and `record_dashboard.ps1` are unchanged. Scratch files are in `v3\_tools\build\video3\`: stills and sheets in `frames\`, plus `*-screens.txt`, `*-wordcheck.txt`, `*-marks.json`, the Streamlit logs and the ffconcat lists. The raw frames were deleted after encoding.

### What changed against the version-2 tools

`record_jury.py`:
- **Takes.** The takes are `cheat`, `bench` and `probe`. `probe` makes no film: it prints where the parts of both screens are, and their words.
- **No plate.** The v2 plate splits the label over three lines and drops the dots, so it does not read exactly `dev split · illustrative · not evidence`. The page shows the label itself on both screens, so I left the plate out.
- **Words.** The script reads the page and its frames: visible text only, at every mark and every 1.5 s. The bench is an iframe, and v2's `inner_text("body")` would miss it. Screen-reader-only text is kept apart. Each film gets a word check against the brief's words.
- **Pointer.** It rests in the empty right margin (the page content ends at x = 1683), so it covers no text.
- **Preview.** The preview is the lossless raw frame nearest to the chosen moment.
- **Encoding.** Same encoder settings as v2. The only filter is `fps=30,scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1`: same size in and out, so it only converts colours.

`record_jury.ps1`:
- **Launch.** It starts `<worktree>\dashboard\run.py --port 8501 --headless` with `-B`, `PYTHONPATH=<wt>;<wt>\src` and `PYTHONDONTWRITEBYTECODE=1`, from `C:\Projects\FusionMind-wt\feature\jury-mode`. It refuses to start if `FM_DASHBOARD_MODE` is set.
- **Guards.** It keeps the `Test-Path` guard for `results\tier1-v1\test`, in the worktree and in `C:\Projects\FusionMind`. It refuses a busy port.
- **Lock.** It takes the lock per run as `video3-$PID` and releases it in `finally`.
- **Stopping.** It stops only what it started: `taskkill /PID <id> /T /F`. The venv's `python.exe` is a launcher and the server is its child.
- **After the run.** It checks that the port is free, that the process is gone, and that `git status --porcelain --untracked-files=all` of the worktree has not changed.

### Commands and their real output (short)

1. `powershell -NoProfile -ExecutionPolicy Bypass -File v3\_tools\record_jury.ps1 -Film probe`
   - Lock and server: `ACQUIRED by video3-31556`, `started the dashboard, process 2860`, `the dashboard answers; port 8501 is held by process 23920`.
   - Bench state: `{"solo": true, "controller": "legacy", "phase": "idle", "check": true, "picker": "Legacy controller (unchanged)", "pickers": 1}`.
   - After: `RELEASED by video3-31556`, `port 8501 after: free`, `process 2860 after: stopped`, `worktree unchanged: True`.
2. `... record_jury.ps1 -Film cheat` (19:01)
   - Marks: `0.0 s sealed`, `3.8 s click at 1516,219`, `5.4 s click at 1459,293`, `7.4 s typed`, `15.0 s click at 1459,417`, `15.4 s rejected`, `27.0 s click at 1459,354`, `27.4 s put back: sealed`.
   - Film: `captured frames: 1920x1080 px` and `video: Fallback-try-to-cheat.mp4 | 31.0 s | 1920x1080 | h264 yuv420p | 30/1 fps | 0.73 MB | audio streams: 0`.
   - Frames and still: `frames captured: 463 | blocked requests: 0` and `still: Fallback-try-to-cheat.png = raw frame f-00344.png at 16.32 s`.
   - After: `RELEASED by video3-31420`, `port 8501 after: free`, `process 22324 after: stopped`, `worktree unchanged: True`.
3. `... record_jury.ps1 -Film bench` (19:02)
   - Marks: `0.0 s Overview`, `5.1 s click at 1240,62`, then the bench state `{"solo": true, "controller": "legacy", "phase": "idle", "check": true, "picker": "Legacy controller (unchanged)", "pickers": 1}`, then `5.8 s bench`, `14.4 s bench: hint of the disturbance slider`, `18.9 s bench: hint of the noise slider`, `22.9 s bench: end`.
   - Film: `video: Fallback-bench.mp4 | 26.0 s | 1920x1080 | h264 yuv420p | 30/1 fps | 0.73 MB | audio streams: 0`.
   - Frames and still: `frames captured: 273 | blocked requests: 0` and `still: Fallback-bench.png = raw frame f-00083.png at 5.60 s`.
   - After: `RELEASED by video3-30848`, `port 8501 after: free`, `process 15084 after: stopped`, `worktree unchanged: True`.
4. Standalone `ffprobe` (format and streams):
   - `Fallback-try-to-cheat.mp4`: `stream|index=0|codec_name=h264|codec_type=video|width=1920|height=1080|pix_fmt=yuv420p|r_frame_rate=30/1` and `format|...|duration=31.000000|size=728310`. Only one stream, so no audio.
   - `Fallback-bench.mp4`: the same stream line and `format|...|duration=26.000000|size=727661`. Only one stream, so no audio.
   - The two PNGs: `codec_name=png|width=1920|height=1080|pix_fmt=rgb24`.
5. At the end:
   - `lock.ps1 status`: `FREE`. Ports 8501 and 8502: no listener.
   - PIDs 2860, 23920, 22324, 18560, 15084 and 30428: all gone.
   - `git -C C:\Projects\FusionMind status --porcelain`: `?? .claude/` and `?? skills-lock.json`, as at the start.

### The two films, second by second

**Try to cheat (31.0 s).**
- 0 s: the sealed screen, case 1 picked.
- 3.8 s: case 3 is picked on the right.
- 5.4 s: click into its field. `5.2` is typed one character at a time (380 ms apart), then Enter.
- 7.4 s: "Put the sealed copy back" replaces "Change it for me".
- 15.0 s: "Run the file check" is pressed.
- 15.4 s: "seal broken · rejected" with the row "Changed" ("Practice case 3, tracking error: 10.5241 changed to 5.2"), Time taken 10 ms, Saved files "Only read, and unchanged. The copy was deleted." It stays on screen for 11.6 s.
- 27.0 s: "Put the sealed copy back" is pressed.
- 27.4 s: sealed again, to the end.

One difference from `TRY-TO-CHEAT-30s.md`: the answer arrives at 15.4 s, not 20 s, because the check takes 10 ms. The 20 s line is said over an answer that is already on screen.

**Bench (26.0 s).**
- 0 s: the Overview.
- 5.1 s: the top-bar key "break the controller" is clicked.
- 5.8 s: the bench, with one controller "Legacy controller (unchanged)", the label, "No run yet", and "Simulator check: 14 of 14 runs match the study's code."
- 8.5 s: the pointer on the picker's arrow, not on its name.
- About 13 s: hover on the disturbance slider, which shows its own hint "Disturbance size: how hard the outside push is."
- About 17.5 s: hover on the noise slider, "Sensor noise: how shaky the output reading is."
- 22 s: the pointer back in the margin.

Nothing inside the bench is clicked. There is no run, so the replay key keeps its `hidden` attribute.

### What I looked at (4 images in all, reduced or cropped)

1. **Try-to-cheat sheet**: stills at 0, 6, 16, 21, 25 and 29 s, a third of full size.
   - 0 s: sealed, empty field.
   - 6 s: case 3 picked, "5." being typed, the pointer on the field.
   - 16, 21 and 25 s: the rejected answer with its old and new value, field "5.2", the key "put the sealed copy back".
   - 29 s: sealed again, field empty, "change it for me".
2. **Bench sheet**: stills at 0, 2.5, 6.8, 15.9, 21.0 and 25.6 s.
   - 0 and 2.5 s: the Overview.
   - 6.8 s: the bench as it opens, one controller, the label, "not sealed · no run yet".
   - 15.9 s: the disturbance hint.
   - 21.0 s: the noise hint. The pointer sits over the lower part of the noise slider, near its cap; it covers no words.
   - 25.6 s: the pointer in the margin, the default hint.
3. **Both preview PNGs** side by side at half size.
   - Try-to-cheat: the rejected state, with the pointer in the right margin.
   - Bench: the bench, with the pointer still on the top-bar key just clicked (not on the bench).
4. **Full-resolution crops of the encoded films**: the bench at 12 s (the row with "Legacy controller (unchanged)" and the label), and try-to-cheat at 21 s (the answer). All text is sharp and readable.

### Rule checks

Word check (`*-wordcheck.txt`; visible text of the page and its frames, read at every mark and every 1.5 s: 20 readings in the try-to-cheat film and 17 in the bench film).

Try-to-cheat, drawn text:
```
none  replay, play, better, best, worse, beats?, winner, improv*, mock, TBD, thrust*, [wording, Tier 1, Your own settings, Mars, mission, scores?, A and B, grid, cross-entropy
FOUND '\bpending\b': from 0.0 s, in: ['experiments pending']
FOUND 'dev split · illustrative · not evidence': from 0.0 s
```

Bench, drawn text:
```
none  replay, play, better, best, worse, beats?, winner, improv*, mock, TBD, thrust*, [wording, Tier 1, Your own settings, Mars, scores?, A and B
FOUND '\bpending\b': from 0.0 s, in: ['Practice cases only: an illustration, not a result. Experiments pending.', 'experiments pending']
FOUND '\bmission\b': from 5.8 s, in: ['mission example']
FOUND '\bgrid\b' and 'cross-entropy': from 0.0 s, in: ["Two searches look for the controller's settings, each allowed the same number of tries: grid search checks a f..."]
FOUND 'dev split · illustrative · not evidence': from 5.8 s
```

Screen-reader text (not drawn), both films: none of the words.

| Rule of the brief | Result |
|---|---|
| No "replay" or "play" key or word in any frame | Met. None in any reading; no run in the bench film; the try-to-cheat screen has no such key. |
| No winner | Met. One controller; no score table; none of better/best/worse/beats/winner/improved. The Overview only names the two searches and asks "which one leaves less tracking error", next to "Final comparison not run". |
| No "MOCK", "TBD", "thrust", "[wording", "Tier 1" | Met (none found). |
| No "pending" | **Not met**: see BLOCKED 1. |
| The plate | Left out. |
| 1920x1080, light, no audio, nothing scaled or cropped | Met (ffprobe; frames captured at 1920x1080, 1:1; light theme by URL and colour scheme). |
| Bench: one controller, "Legacy controller (unchanged)", label readable | Met (the bench's own state check; one picker; the crop). |
| No "Your own settings", no Mars example | Met. Never chosen or opened, and the word is in no reading. The key label "mission example" is visible on the bench as part of the page; the example itself is never shown. |
| Jury view only | Met. `FM_DASHBOARD_MODE` unset (the script refuses if it is set); the bench reports `solo: true`. |

### Left or not done

- "pending" in every frame: BLOCKED 1.
- No run on the bench: BLOCKED 2.
- `demo\TRY-TO-CHEAT-30s.md` still names the v2 film `video\Fallback-dashboard-tamper-only.mp4` (lines 19 and 37), and line 37 says that film was made before the screen was redone. The new film is `demo\Fallback-try-to-cheat.mp4` and shows the new screen. I did not change it: the brief leaves references to you. Its timestamp changed to 18:58 while I worked. I re-read it at 19:03, and the five lines used in the README are the same.
- No git command other than `status` and `show`; nothing staged or committed. Nothing was written into the repository or the worktree.

## 2. Human decisions

Unchanged, pending human sign-off. Two open questions for the lead or Elzhan are under BLOCKED above.

## Summary

- **Made:** two films of the new jury view, recorded with the version-2 method (page screencast and ffmpeg, page only).
  - `demo\Fallback-try-to-cheat.mp4` (31.0 s), with the preview `Fallback-try-to-cheat.png` (the rejected state).
  - `demo\Fallback-bench.mp4` (26.0 s: the Overview, then the bench with the legacy controller alone and no run), with the preview `Fallback-bench.png`.
  - `demo\README.md` in Russian.
  - The tools `_tools\record_jury.py` and `_tools\record_jury.ps1`, copies of the v2 tools.
- **Looked at:** 4 images (two sheets of six stills each, the two previews side by side, full-size crops of the label and the answer); the word check of every reading; ffprobe of both films; the final state of the lock, ports, processes and git.
- **Not met or not done:** "pending" (the status line, and the bench's caveat) is unavoidable without hiding part of the page; the bench has no run, because a run shows "better" and then "replay".
