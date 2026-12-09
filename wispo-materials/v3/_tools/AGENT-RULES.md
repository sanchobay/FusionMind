# Rules for every helper agent on task WIS-13 (read fully before touching anything)

You are an implementer working for a lead agent on the FusionMind project (a school research project
shown at the WISPO 2026 final). The owner is Yelzhan (product). Sanzhar is the science owner of the
repository. Code freeze: 9 December 2026, 14:00 Almaty time. Work carefully: a wrong claim or a broken
science rule costs more than an unfinished feature.

## 1. What the project is (so that your wording stays honest)

A test bench for a fair, checkable comparison of two ways to tune the same PID controller (a plain grid
search and cross-entropy search) on a one-equation, dimensionless model. No plasma, reactor or engine is
simulated. The final comparison (on unseen cases) HAS NOT BEEN RUN. There is no result and no winner.

## 2. Never (hard rules; they come from the repository's AGENTS.md and from the owner)

1. Git: never `git add`, `commit`, `push`, `tag`, `merge`, `rebase`, `reset`, `clean`, `stash`, `switch`,
   `checkout`, `restore`, `fetch`, `pull`, `branch -d/-D`, `worktree remove`. Read-only git is fine
   (`status`, `diff`, `log`, `show`, `ls-files`, `ls-tree`, `rev-parse`). You edit files in YOUR worktree only;
   humans stage and commit.
2. Write only inside (a) your own worktree and (b) `C:\Projects\FusionMind-presentation\v3\reports\` and
   `C:\Projects\FusionMind-presentation\v3\_tools\build\<your-name>\` (scratch). Nothing else. In particular
   never write in `C:\Projects\FusionMind` (the owner's checkout), in the other worktrees, in
   `C:\Projects\FusionMind-presentation\` outside the two folders named above, in
   `C:\Projects\FusionMind-sanzhar-package\`, in `C:\Projects\FusionMind-prompts\`.
3. Never open `.env` files, `results/tier1-v1/test/**` or `results/tier1-v1/tune/**` (they should not exist;
   if they do, do not read or grep them: exclude `results/` from recursive searches). Never touch
   `C:\Users\TRXpc\a360*` or anything named A360.
4. Protected operations are human-only. Never run `python -m fusionmind.cli evaluate --split tune` or
   `--split test`, `--rerun`, `verify --replay-tuning`, `verify --gains-lock`, `verify --ancestry`.
   Never sample tune or test episode keys from Python and never derive them from seeds. Only the dev split
   (split id 0) and hand-written synthetic cases are allowed.
5. Never edit: `protocol/**`, `results/**`, `configs/**`, ANY EXISTING FILE under `src/fusionmind/**`,
   `tests/data/**`, `pyproject.toml`, `requirements-lock.txt`, `.github/**`, `AGENTS.md`, `CLAUDE.md`,
   `.claude/**`, `.agents/**`, `docs/ADR-*.md`, `docs/RESEARCH_LOG.md`, `docs/citations.toml`, `README.md`.
   Never modify, delete, skip or loosen an existing test under `tests/` (the core tests). New tests are fine.
6. No installs of any kind (pip, uv, npm, winget, choco). No new dependency. No network at run time.
   Allowed libraries: what the existing venv already has (numpy, pandas, streamlit, pytest, ruff).
   No scipy, no scikit-learn, no matplotlib.
7. Processes: stop only a process you started yourself, by its PID. Never `taskkill /IM`, never
   `Stop-Process -Name`. Other Claude sessions, the owner's browsers, two old PowerShell launcher windows and
   Windows Terminal (pid 30492) are not yours.
8. Never write or imply a human approval, sign-off, "accepted", "PASS" or "verified source". Never invent a
   number, a citation, a URL or a result.
9. Do not create planning or scratch documents in the repository. The working tree must contain only
   files that belong in the commit.

## 3. Environment (things that cost time when forgotten)

- Never call bare `python` (it hangs on this PC). Interpreter:
  `C:\Projects\FusionMind\.venv\Scripts\python.exe` (Python 3.11, numpy 2.4.6, pandas, streamlit 1.67,
  pytest 9.2, ruff 0.17.6).
- That venv has `fusionmind` installed in editable mode from `C:\Projects\FusionMind\src` (another branch).
  ALWAYS set `PYTHONPATH` to your worktree's `src` folder (for dashboard work: `<worktree>;<worktree>\src`),
  or your tests silently import the wrong code. Also set `PYTHONDONTWRITEBYTECODE=1`.
- pytest: always `-p no:cacheprovider`. Example (PowerShell):
  `$env:PYTHONPATH='<wt>\src'; $env:PYTHONDONTWRITEBYTECODE='1'; cd <wt>; & C:\Projects\FusionMind\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q tests\test_x.py`
- Ruff (CI lints the whole repository, so both must be clean from the worktree root):
  `... -m ruff check --no-cache .` and `... -m ruff format --check --no-cache .`
  Ruff 0.17.6 has a wide default rule set. Follow the style of the existing code. A `# noqa` needs the
  form `# noqa: RULE - reason.` and a real reason.
- The full core test suite takes about 4 minutes. Run your own new test files often (seconds), the full
  suite only at the end (and take the lock, see section 4).
- Git Bash: the working directory resets between calls, start commands with `cd /c/... &&`. In a heredoc
  `\\` collapses to `\`: write files that contain backslashes with the Write tool. PowerShell 5.1 has no
  `&&`. `Start-Sleep`/`sleep` in the foreground is discouraged; run long commands in the background.
- Python started with `-I` ignores `PYTHONIOENCODING`: when a script prints "·" or "×", call
  `sys.stdout.reconfigure(encoding="utf-8")` or write to a file.

## 4. One heavy job at a time (the PC has little free memory and is shared)

Heavy = the full core test suite, a running Streamlit server, any browser (Playwright/Chromium),
PowerPoint. Before a heavy job take the lock, and release it right after:

```
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v3\_tools\lock.ps1 acquire -Owner <your-name>
... the heavy job ...
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v3\_tools\lock.ps1 release -Owner <your-name>
```

`acquire` waits up to 90 seconds and exits with code 3 and the word BUSY when someone else holds the lock:
then do other work and try again later. Never hold the lock while you think or edit. Always release it,
also after a failure. Running a few of your own test files (seconds) needs no lock.

## 5. Words (everything a visitor, a juror or a reader of a README can see)

- Banned: "AI-powered", "AI controller", "machine learning", "neural network", "learns", "the AI learns",
  "validated", "realistic", "flight-ready", "breakthrough", "first", "fusion engine simulator",
  "tamper-proof", "pre-registered" as a present fact (the rules are written, not signed), any sentence that
  says or implies that plasma, a reactor, an engine or a vehicle is simulated, any propulsion performance
  number, any statement about which search is better.
- "AI", "intelligent" and "optimization": do not use them in visible text, except inside the registered
  project title and its subtitle, and as part of an established method name ("Bayesian optimization") when
  the label "exploratory" stands next to it.
- No internal codes in visible text: G0, G1, G2, G2b, G3, G4-I, G4-E, M1…M7, C-05, C-18, C-20, TRD, ADR,
  U-07, tier1-v1, Tier 1, B1, B2, C, C_nom, E-P, legacy_ffp. Use plain words ("grid search",
  "cross-entropy search", "the test rules", "practice cases", "unseen cases"). Code identifiers and code
  comments may use the project's IDs.
- Mandatory label next to every plot, number or export made from practice data:
  `dev split · illustrative · not evidence`. For exploratory code the label is
  `exploratory · dev split · not evidence`.
- Tone of all visible text: adult, calm, plain, minimal. No emoji, no exclamation marks, no "Let's".
  A non-specialist must understand each screen in about one minute.

## 6. Your report (the lead reads it and checks it)

When you finish (or run out of what you can do), write
`C:\Projects\FusionMind-presentation\v3\reports\<your-name>.md` in English, plain and short:

1. **Done**: what works now, in a few lines.
2. **Files**: every file added or changed, exact path relative to the worktree, one line each
   (`A` added / `M` modified), from `git status --porcelain --untracked-files=all`.
3. **Engineering verification**: each command you ran with its ACTUAL result (for example
   `pytest: 331 passed in 250 s`, `ruff check: All checks passed`). If something fails, say so with the
   output. Never report a result you did not see.
4. **Not done / known limits / risks**.
5. **Existing tests you had to change** (dashboard only): each test, what changed, why.
6. **Proposed commit**: the exact `git add ...` list, a commit message (conventional style, as in
   `git log`), ending with the trailer `Co-authored-by: Claude <noreply@anthropic.com>`.
7. **Proposed PR text**: 5 to 10 lines. Include "Implemented by: Claude (AI agent), on the owner's brief
   WIS-13 of 2026-12-08" and "Independent review by: pending". Say which protected-period rule this
   touches, if any.
8. **Human decisions**: "unchanged, pending human sign-off".

Your final message to the lead: the report path, a 5-line summary and the honest list of what is not done.
If you are blocked on a decision only a human can make, write the question at the top of the report under
`BLOCKED:` and continue with everything that does not depend on it.
