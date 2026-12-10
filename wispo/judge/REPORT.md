# Judge mode: final report (2026-12-10)

Task: `wispo/judge/PROMPT-CLAUDE-JUDGE.md`. Cloud session; base `main` = a5df440 (it has not moved).
Step-by-step log: `wispo/judge/PROGRESS.md`.

## What was done

| Item | Status | In brief |
|---|---|---|
| A. requirements.txt | ✅ | `deploy/streamlit-cloud` branch, one file. Installs in a clean venv on Python 3.11; `dashboard/app.py` starts without `run.py`. Fonts without `run.py`: fixed in round 2 via `.streamlit/config.toml` (static serving + accent colour). Choose Python 3.11 on Cloud. |
| B. README, LICENSE | ✅ (poster skipped, as the cloud instruction says) | README for the jury: what it is, links, how to run (`python dashboard/run.py`), how to reproduce, roles, AI disclosure. MIT: proposed, Sanzhar confirms. |
| F. Lab | ✅ look 2 by default (Yelzhan's choice) | 3 steps: Rig it → The judge → Certificate. Look 2 is the default; looks 1 and 3 via `?look=1|3`. Simplified for the jury in round 2, screenshots. Separate entry point `dashboard/lab_app.py` (see "Why separate"). |
| C. Cheating demo | ✅ | 3 cheats on made-up data (budget, scoring on the tuning cases, best of N seeds); the judge names the broken rule; its own run by the rules → the four-outcome rule → "No practical difference". |
| D. Certificate | ✅ (no QR) | `python -m fusionmind_judge certify|verify`, HTML certificate, seal; one byte / deletion / addition / hash swap / forgery are caught. No QR library in the lock, so: seal + text instruction. |
| G. QR site | ✅ prepared, not deployed | "Open the lab" button, "opens Dec 10" and "coming soon" removed, Yelzhan's role = product, dashboard, design. `CODE_OPEN` stays False. |
| E. IMPACT.md | ✅ | EN ~180 words + RU + ready paragraphs; `[source needed]` where a source is required. |

### Why the lab is a separate entry point
The existing tests `test_the_default_is_the_jury_view` and `test_a_fresh_app_is_in_the_jury_view` pin the exact jury
navigation (overview/break/tamper). A fourth screen means changing them, and AGENTS.md rule 5 forbids that without approval
naming the test. So: new files only; the old dashboard is not touched. Embedding the lab in the jury navigation is 2 lines
+ an update to those two tests, after Sanzhar's approval.

## Branches and commits
- `deploy/streamlit-cloud`: `c7516d4` deploy: add requirements.txt for Streamlit Cloud (pushed).
- `feature/judge-mode` (pushed; not merged into main, no PR):
  `fdaff34` progress A · `a6a8fc8` README + LICENSE · `8da06fe` progress B · `039defa` judge: cheats ·
  `557c699` judge: certificate · `3a06051` dashboard: the lab · `d6305ec` screenshots + progress C/D/F ·
  `69a31f7` qr-site · `0615d8a` IMPACT.md · `33814a6` report ·
  round 2: `cabc7c4` config static serving · `49ab57a` look 2 default, jury wording, screenshots · plus the progress/report commit.

Changed/new files (excluding screenshots): `LICENSE`, `README.md`, `docs/IMPACT.md`,
`src/fusionmind_judge/{__init__,__main__,cheats,certificate}.py`, `tests/test_judge_{cheats,certificate}.py`,
`dashboard/{lab_app,run_lab}.py`, `dashboard/backend/lab.py`, `dashboard/views/lab.py`, `dashboard/ui/assets/lab.css`,
`dashboard/tests/test_lab.py`, `.streamlit/config.toml`, `wispo-materials/v4/qr-site/index.html`, `wispo-materials/v4/_tools/{build_site.py,TEAM.toml}`,
`wispo/judge/{PROGRESS,REPORT,PROMPT-CLAUDE-JUDGE}.md`. Diffstat vs main: about 24 files, +2900 / −30 lines (+ 20 PNGs).
Of the existing files only these were edited: README.md, `.streamlit/config.toml` (round 2, two blocks added), and the three QR-site files (item G).
`.claude/settings.json` and AGENTS.md rule 9 were relaxed **locally only** for this session (Sanzhar's permission); not committed.

## How to check
```
python3.11 -m venv .venv && .venv/bin/pip install -r requirements-lock.txt && .venv/bin/pip install -e . --no-deps
.venv/bin/python -m ruff check . && .venv/bin/python -m ruff format --check .
.venv/bin/python -m pytest tests            # 585 passed (was 545, +40 new)
.venv/bin/python -m pytest dashboard/tests  # 313 passed (was 268, +45 new)
git diff main -- src/fusionmind configs     # empty
.venv/bin/python dashboard/run_lab.py       # the lab, http://localhost:8502 (look 2)
.venv/bin/streamlit run dashboard/lab_app.py # as Streamlit Cloud runs it: fonts and colours must match
.venv/bin/python dashboard/run.py           # the old jury dashboard, unchanged
.venv/bin/python -m fusionmind_judge demo
.venv/bin/python -m fusionmind_judge certify --tuner exploratory_bayes --budget 12 --seed 1 --out /tmp/cert
.venv/bin/python -m fusionmind_judge verify /tmp/cert --expect <seal>
```
Results in this session: ruff "All checks passed", format "116 files already formatted"; pytest 585 + 313 passed;
the core and configs diff is empty; the optimizers (`src/fusionmind/tuning`), exploratory, openbench and devanalysis are not touched;
requirements-lock/pyproject are not changed, no new dependencies. A grep of the diff finds no comparison numbers and no "C better than B2"
wording (only the description of the method in the README and banned words inside tests).

## Screenshots (`wispo/judge/screens/`)
Look 2, the three steps (round 2, launched without `run.py`): `lab-v2-step1-rig.png`, `lab-v2-step2-judge.png`,
`lab-v2-step3-cert-empty.png`, `lab-v2-step3-cert.png`, `lab-v2-step3-cert-tampered.png`.
Earlier (round 1):
Design variants: `lab-variant-1-rig.png`, `lab-variant-2-rig.png` (chosen; before the round-2 simplification), `lab-variant-3-rig.png`, `lab-variant-1-rig-dark.png`.
Demo: `lab-rig-cheat2.png`, `lab-rig-cheat3.png`, `lab-judge-cheat1.png`, `lab-judge-cheat2.png`, `lab-judge-cheat3.png`.
Certificate: `lab-cert-empty.png`, `lab-cert-bayes.png`, `lab-cert-tampered.png` (red check), `lab-cert-restored.png`.
QR site: `qr-site-desktop.png`, `qr-site-phone.png`. All taken automatically (Playwright + Chromium).

## Poster
Not replaced (cloud instruction: the PDF will be uploaded separately). The new poster's sha256 was not checked: the file is not in the container.
Sanzhar's second poster `wispo-materials/sanzhar/jury-set/01-Poster-A0/` is untouched; the README links both.

## Open questions for Sanzhar
1. Can this be merged: the code has been frozen since 9 December 14:00.
2. Confirm the MIT license and the copyright holder "FusionMind team, WISPO 2026".
3. AI disclosure for Sanzhar and Akhmad (currently `[to confirm with Sanzhar]` in the README).
4. Contributions: Yelzhan's role is now "product, dashboard, design" in the README and TEAM.toml (the kit will change on rebuild); is that right?
5. Embed the lab in the jury navigation (requires changing 2 existing tests, named above)?
6. Which poster is the main one for the README: v4 or the jury set?
7. Green for "fair": add a `good` token to `dashboard/ui/tokens.py`?

## Draft PR description (do not create the PR)
**Title:** Judge mode: rigged-comparison lab, check certificate, README/LICENSE, QR site

**Change class:** E/V (engineering + visual). No scientific change: `src/fusionmind`, `configs`, protocol, G2 parameters and the optimizers are not touched.

**What:**
- `src/fusionmind_judge/`: a demonstration of three rigged comparisons on made-up data (Method A and Method B are the same search) and the
  judge (rule checks + its own run by the rules + the four-outcome rule from `fusionmind_devanalysis.decision` as a library);
  a check certificate for open-bench practice runs (SHA-256 per file, seal, verify that names changed/missing/added files), CLI.
- `dashboard/lab_app.py` + `run_lab.py` + `views/lab.py` + `backend/lab.py` + `ui/assets/lab.css`: the lab in 3 steps
  (look 2 by default; looks 1/3 via `?look=`). The old dashboard is unchanged.
- `.streamlit/config.toml`: static serving (fonts load without `run.py`, as on Streamlit Cloud) and the run-key accent colour.
- README for the jury, LICENSE (MIT, proposed), `docs/IMPACT.md`, QR site (lab button; not deployed).

**Verification:** ruff check/format clean; pytest tests 585 passed; pytest dashboard/tests 313 passed; `git diff main -- src/fusionmind configs` empty.

**Not evidence:** everything in the lab is labelled `demonstration · made-up data · not evidence`; the certificate
`exploratory · dev · not evidence` (Bayes) or the open bench's label. No numbers comparing the project's methods.

**Implemented by:** Claude Code (Anthropic), for Turatbek Yelzhan. **Independent review by:** pending (teammate review, ADR-012).

**Branch for deploy:** `deploy/streamlit-cloud` has requirements.txt only; the lab and the config are on this branch. Streamlit Cloud needs both on one branch.

## Reminder
Push to the feature branches was done with Sanzhar's permission for this session. **The PR, the Streamlit Cloud deploy
(main file `dashboard/lab_app.py`, Python 3.11), the Vercel deploy and the merge are done or allowed only by Yelzhan, after Sanzhar's OK.**
Human decisions: unchanged — pending human sign-off.
