# Try to cheat: rehearsal record (for people)

Items 6 and 7 of `Live-demo-review-checklist.md` (package sanzhar-2026-12-08b) can only be done by people. This sheet is for writing down one rehearsal on the show machine. Fill in one copy per rehearsal. Record the timed dry run separately under Form 06, as the checklist says.

## The setup

| Field | Fill in |
|---|---|
| Date and time | |
| Show machine (model, macOS version) | |
| Python version (`python --version`) | |
| Branch and commit (`git log --oneline -1`) | feature/jury-mode, |
| Network | off (Wi-Fi off, cable out) |
| Reviewer (name) | |
| How the reviewer established trust in the reference manifest | |
| Who runs the screen | |

## Expected values

The reference is the practice run's manifest, `results/tier1-v1/dev/tier1-v1__dev__6ca812ce9ddd8d47/manifest.json`. Git keeps these files with LF line endings (`.gitattributes`), so the fingerprints are the same on a Mac and on Windows.

| File | SHA-256 |
|---|---|
| manifest.json (the reference) | 38de7ef33e5cea4ceef9a16a90be3160a950d4a9a670799eb4171f32a0296f35 |
| episodes.csv, as saved | 3c585fa262173088416ae2e463c571f82fbe9cd3446d8e17d3dc18ad71ca96a4 |
| episodes.csv with one newline appended | 3b19b5daa4e5c373f6b17561b7a4c1c7aad905aa9ebe02a2cd866a91c65f111b |
| summary.json, as saved | ee103bdafda436dddc30cd6036da570cfea6e7b4171d482e76079c89cc59bc63 |

The screen shows each fingerprint short (first four and last four characters). The terminal where the dashboard runs prints them in full, one "[try to cheat]" line per step. Copy those lines into the table below.

## The steps

| # | Orange key pressed | Expected on the screen | Observed (screen and terminal line) | OK |
|---|---|---|---|---|
| 1 | check an unchanged copy | "Unchanged practice copy: matches the reference." | | |
| 2 | add one newline to the episode file | "Change detected in a practice file" / "Edited practice copy: episode file fingerprint mismatch." and the "Say:" sentence | | |
| 3 | make the episode file unreadable | "Verification could not finish: the episode file cannot be read." On a Mac: "read permission removed" | | |
| 4 | remove the episode file | "Verification could not finish: the episode file is missing." | | |
| 5 | restore the copy from the original | "Restored practice copy: matches the reference." and "The temporary folder is deleted." | | |
| 6 | start again | back to the start screen | | |

Reset between rehearsals: press "start again" after step 5. If the dashboard was stopped half-way, a folder named `fusionmind-try-to-cheat-…` may be left in the system's temporary folder; it holds only copies and can be deleted.

## Wording and timing

| Check | Observed | OK |
|---|---|---|
| The speaker said the "Say:" sentence word for word | | |
| The speaker named the scope limits (who changed it, untrusted manifest, no prevention, practice data, no comparison result) | | |
| Time from the first key to the end of step 2 (seconds) | | |
| Time for all five steps (seconds) | | |

## Backups (checklist item 7)

| Backup | Played offline on the show machine | OK |
|---|---|---|
| Offline HTML (`Offline-fallbacks/Open-offline-demo.html`) | | |
| PDF (`Offline-fallbacks/Demo-fallback.pdf`) | | |
| Silent MP4 (`Offline-fallbacks/Recorded-fallback.mp4`) | | |
| Film of the dashboard (`v4/demo/`) | | |

Decision if the live check, the reset or the timing is unreliable: switch to the recorded example.

Signed (reviewer): ______________________
