# Judge mode: progress

Task: `wispo/judge/PROMPT-CLAUDE-JUDGE.md` (copied from branch `wispo/judge-task`, commit 52ea8c1).
Base: `main` = a5df440 (checked with `git ls-remote` on 2026-12-10; main has not moved).
Order: A → B → C → D → F → E → G, as the task lists them, with F's design variants built before C/D.

Session permissions: on 2026-12-10 Sanzhar (repo owner), in person, allowed this session to commit and
push only to `feature/judge-mode` and `deploy/streamlit-cloud`, and to run `pip install` in a separate
venv. For that, `.claude/settings.json` and rule 9 of `AGENTS.md` were relaxed **locally only**; those
edits are never committed. No push to `main`, no merge, no PR.

---

## A. requirements.txt for Streamlit Cloud: done

- Branch `deploy/streamlit-cloud` (from main a5df440), commit `c7516d4`, pushed. The only change is the new
  `requirements.txt`:
  ```
  -r requirements-lock.txt
  -e .
  ```
- Check: a clean Python 3.11.x venv, `pip install -r requirements.txt` → installs (streamlit 1.67.0);
  `python -c "import streamlit, fusionmind"` → OK. `streamlit run dashboard/app.py --server.headless true`
  (as Streamlit Cloud launches it, without `run.py`): Overview, Break the controller and Try to cheat load in
  Chromium with no exception on the page and no JS errors.

How to verify:
```
python3.11 -m venv /tmp/venv-a && /tmp/venv-a/bin/pip install -r requirements.txt
/tmp/venv-a/bin/streamlit run dashboard/app.py
```

Possible Streamlit Cloud pitfalls (nothing fixed, no existing file edited):
1. **Fonts do not load without `run.py`.** `run.py` passes `--server.enableStaticServing true`; `app.py` on its own
   does not. Without it `/app/static/fonts/*.woff2` returns the HTML page (checked: `content-type: text/html`), so
   Barlow and Martian Mono fall back to system fonts. Everything still works. **Proposed minimal fix
   (not done):** add to the existing `.streamlit/config.toml`
   ```
   [server]
   enableStaticServing = true
   ```
   Streamlit Cloud reads `.streamlit/config.toml` from the repo root.
2. **Theme first paint.** The `--theme.*` flags from `run.py` are not applied either: only the first frame
   before the app's CSS arrives uses Streamlit's default theme. Cosmetic. The same config.toml could carry a
   `[theme]` block, but it would duplicate `dashboard/ui/tokens.py`, so I have not proposed it.
3. **Python version.** `pyproject.toml` says `requires-python = ">=3.11,<3.12"`. In Streamlit Cloud choose
   Python 3.11 under Advanced settings; with the default (newer) Python `-e .` fails.
4. **Lock.** It was frozen on macOS; the platform-specific pins have markers (`colorama` win32 and so on).
   It installed cleanly on Linux x86_64 (the Streamlit Cloud platform). pytest and ruff are installed too;
   harmless.
5. **Paths.** `app.py` puts the repo root on `sys.path` itself; the jury view is the default
   (`FM_DASHBOARD_MODE` unset). Nothing to do.
6. **Telemetry.** Already off in `.streamlit/config.toml` (`gatherUsageStats = false`).

Not done: the deployment itself (Yelzhan's decision).

---

## B. README, LICENSE (poster skipped): done

Commit `a6a8fc8` on `feature/judge-mode`.

- **README.md** rewritten at the top, existing sections kept (scientific disclaimer, install from the lock,
  offline install, documentation map, workflow, research integrity):
  - "In one minute": what the project is in 3 sentences, plus a link table: poster
    (`wispo-materials/v4/poster/…-A0.pdf` and Sanzhar's jury set `wispo-materials/sanzhar/jury-set/01-Poster-A0/`),
    manuscript `wispo-materials/sanzhar/jury-set/02-Manuscript/FusionMind-Manuscript.pdf` (path checked),
    abstract, QR site https://fusionmind-wispo.vercel.app, `docs/dev-analysis/`, `src/fusionmind_openbench`,
    `src/fusionmind_exploratory`.
  - Launch: `python dashboard/run.py` (jury view); it states explicitly that `streamlit run app.py` is the V0.1 legacy demo.
  - Reproduce: ruff + `pytest` + `pytest dashboard/tests`.
  - Removed "exact date to be confirmed" (now: poster session 11 December 2026, Bali, as in the task).
    "Experimental results: None yet" → "The final protected run has not been published". Checked against the tree:
    `results/tier1-v1/` holds only `dev/`; no tags; the latest RESEARCH_LOG entry (2026-12-08) says G2, G2b
    and G4-I are pending.
  - Team roles only as already written in the repo: Sanzhar: science; Yelzhan: product, dashboard, design
    (Dec 7 handoff brief); Akhmad: "see the manuscript".
  - AI use: the wording for Yelzhan as in the task; for Sanzhar and Akhmad `[to confirm with Sanzhar]`.
- **LICENSE**: MIT, "FusionMind team, WISPO 2026". README says: "The license is proposed; Sanzhar
  (the repository owner) confirms it." **The license is proposed; Sanzhar confirms it.** GitHub metadata untouched.
- **Poster**: skipped (the cloud instruction says the PDF will be uploaded separately). The README links the
  existing path, which the new file will replace.

Checks: `ruff check .` → All checks passed; `ruff format --check .` → 105 files already formatted;
`pytest tests` → 545 passed; `pytest dashboard/tests` → 268 passed.

Open question: the README links two posters (v4, and Sanzhar's jury set). Which one is the jury's poster is for Sanzhar to decide.
