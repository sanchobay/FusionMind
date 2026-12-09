# Run the jury-mode dashboard on a Mac

For Sanzhar. Use this after Elzhan has pushed the branch `feature/jury-mode`. The branch starts from `feature/m6-dashboard` (commit `eb1f04e`); the dashboard changes for the jury are on top of it. Each step names the file in the branch that it comes from. Run every command from the repository root.

## 1. Get the branch

```bash
git fetch origin
git checkout feature/jury-mode
```

The remote is `origin` (`git remote -v` in the worktree). If you already have a local `feature/jury-mode`, run `git pull` after the checkout.

## 2. Python environment (once)

Python 3.11 only: `pyproject.toml` sets `requires-python = ">=3.11,<3.12"`. The commands are the ones in `README.md`, "Install from the lock":

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m pip check
```

`requirements-lock.txt` was frozen with pip on macOS and Python 3.11 (its first line); it pins Streamlit 1.67.0, which the dashboard is tested with. If your `.venv` from `main` already has this lock installed, activating it is enough.

## 3. Start the dashboard

```bash
python dashboard/run.py
```

The launcher is `dashboard/run.py`. It serves on `localhost`, port 8501, with Streamlit's usage statistics off and no other network use. Open http://localhost:8501 if the browser does not open by itself. The jury view is the default; nothing needs to be set (`dashboard/README.md`, "Two views, one switch"). `sh dashboard/run_dashboard.sh` does the same with `.venv/bin/python`.

Stop it with Ctrl+C in the terminal.

## 4. Open Try to cheat

Click "try to cheat" in the top bar, or open http://localhost:8501/?screen=tamper (`dashboard/README.md`, line 15). One orange key goes through the five steps of your live-demo checklist; each step prints one line starting "[try to cheat]" in the terminal where the dashboard runs. Those lines are the record for the rehearsal (see `REHEARSAL.md` in this folder). The practice copies are made in the system's temporary folder and deleted after the last step; the files under `results/` are only read. On a Mac the "unreadable" step removes the read permission of the copied episode file.

## 5. Developer mode

```bash
FM_DASHBOARD_MODE=developer python dashboard/run.py
```

The variable must be set before the app starts (`dashboard/README.md`, line 24). The developer view shows the two search-tuned controllers of the practice data side by side; it is for work on the code, never for the jury.

## 6. If port 8501 is busy

Another Streamlit is probably still running: stop it with Ctrl+C in its terminal. Or start on another port (`--port` in `dashboard/run.py`):

```bash
python dashboard/run.py --port 8502
```

and open http://localhost:8502.

## Optional: the dashboard's tests

```bash
python -m pytest dashboard/tests -p no:cacheprovider
```

(`dashboard/README.md`, line 18). On Windows on 9 December: 268 passed.
