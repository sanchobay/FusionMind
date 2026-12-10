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

---

## F + C + D. The lab, the cheating demo, the certificate: done (built on look 1)

Commits: `039defa` (C, logic), `557c699` (D, certificate + CLI), `3a06051` (lab screens), plus this one (screenshots).

### Key decision: the lab is a separate entry point, not a fourth screen in the jury navigation
The existing tests pin the jury navigation exactly: `test_the_default_is_the_jury_view` asserts
`page.available() == ("overview", "break", "tamper")`, and `test_a_fresh_app_is_in_the_jury_view` checks the
keys `nav-overview/nav-break/nav-tamper`. Registering a new screen would mean changing those two tests, which
AGENTS.md rule 5 forbids without approval naming the test. So the lab is **new files only**:
`dashboard/lab_app.py` (entry point), `dashboard/run_lab.py` (launcher with the same offline flags as `run.py`),
`dashboard/views/lab.py`, `dashboard/backend/lab.py`, `dashboard/ui/assets/lab.css`. Existing screens unchanged.
- Locally: `python dashboard/run_lab.py` (port 8502). The old dashboard is still `python dashboard/run.py`.
- Streamlit Cloud (`fusionmind-lab.streamlit.app`): main file `dashboard/lab_app.py`.
- **Question for Sanzhar:** if you want the lab inside the jury navigation, the change is 2 lines in
  `dashboard/ui/page.py` (SCREENS) + `dashboard/views/registry.py` (RENDER) and updating the expected tuple in the
  two tests named above. That needs your approval naming those tests.

### Lab design (F): three variants of the main screen, the build uses look 1
Screenshots in `wispo/judge/screens/` (1440×900, @2x):
| Look | File | Idea |
|---|---|---|
| **1 (default, everything built on it)** | `lab-variant-1-rig.png`, `lab-variant-1-rig-dark.png` | "Instrument", one step at a time: on the left a screen with a big claim and two numbers, on the right three cheat keys, one knob and one orange "Ask the judge" key. The verdict is on step 2. |
| 2 | `lab-variant-2-rig.png` | "Side by side": the cheater's claim and the judge's verdict (CAUGHT + 3 rule lamps) on one screen, updating live from the knob. Steps 1 and 2 merged. |
| 3 | `lab-variant-3-rig.png` | "Three cards": a big question and three cards (one cheat each, with its own knob and a small verdict). No screen; calm, like paper. |

Switching: the `look` address parameter: `?look=1|2|3` (for example `http://localhost:8502/?look=2`). Looks 2 and 3 redraw only
the first step; steps 2–3 are shared. To make another look the default, change `DEFAULT_LOOK` in `dashboard/views/lab.py`.
Each step has a question heading, one sentence, one main (orange) key and a big result; details sit behind
"More detail". English, no jargon (the jury-view wording rules apply to the lab's own tests). Style: the existing "Bench instrument"
tokens, nothing new. Red only means "caught". There is no green token in `ui/tokens.py` (only `bad`); "fair" is a filled
lamp on the screen. If you want green, that is one new `good` token in `tokens.py` (an existing file, not touched).

### C. "How benchmarks get cheated" (step 1 + step 2)
- Logic: `src/fusionmind_judge/cheats.py` (new package; the core is only imported). Made-up world, fixed seed 20261211.
  **Method A and Method B are the same random search**, so any lead is the cheat's doing.
  1. Extra budget: A 50 tries vs B 5 → "Method A shows 39% lower error". Caught: Equal budget.
  2. Tune→check leak: A is scored on the cases it was tuned on → 9% "advantage". Caught: Separate check cases.
  3. Best of 20 seeds: → 35% "advantage". Caught: One seed, fixed in advance.
  The judge's own run (100 tries each, 200 new cases, one seed): the four-outcome rule
  `fusionmind_devanalysis.decision.decide_from_iae` (used unchanged as a library, with A/B outcome names) →
  **"No practical difference"**. On seeds 1–30 it never says "better" (26× no difference, 4× unclear).
- The knob moved to its fair end (5/5 tries, peeking off, 1 run) → "FAIR. Every rule holds."
- Notice on steps 1–2, large and first: "Demonstration on made-up data. This is not a result of the project's
  comparison of its two tuning methods." + the label `demonstration · made-up data · not evidence`.
  **Deviation from the task wording:** the task asks for "…not a C vs B2 comparison result" and "dev/synthetic"; in the jury view the
  codes "C", "B2" and the word "dev" are banned by tests (`CODES`, `JARGON`), so the same meaning is in plain words.
- No C/B2 numbers anywhere (no project data at all: neither dev nor tune/test is read).
- CLI: `python -m fusionmind_judge demo`.

### D. Check certificate (step 3)
- `src/fusionmind_judge/certificate.py` + CLI `python -m fusionmind_judge certify|verify`.
- Any tuner from the openbench registry; the exploratory `exploratory_bayes` is registered as the example of a plug-in.
  The run goes through `fusionmind_openbench.run_bench` (practice cases only, all bench checks).
- Certificate (`certificate.json` + self-contained `certificate.html` that prints to A4): method, label
  (`exploratory · dev · not evidence` for Bayes, the bench's label for random_search), split, budget, seed, number of
  cases + hash of their inputs, verification policy (`fusionmind-verification-v2`), environment fingerprint (core
  `verification_environment()`, SHA-256), code commit, SHA-256 of every file, one hash of all files, and the seal (SHA-256 of
  the certificate). Hashing = the core's `protocol.digest` + `config.canonical_json`, no second mechanism.
  There is no existing SHA-256 manifest for openbench runs (the core manifest is only for evaluator runs, and
  "Try to cheat" works with that), so the certificate is a separate document on the same primitives.
- `verify` names changed / missing / added files, an edited certificate (seal does not match) and a full
  forgery (`--expect SEAL` compares with the seal you were given).
- **No QR:** the lock has no QR library and new dependencies are not allowed. Instead: the seal in large type + a text
  instruction for checking. (Option for later: generate the QR with an external tool from the seal.)
- In the lab: "Bayesian search" / "Random search" → certificate, all lamps "matches"; "Change one byte" →
  "CHECK FAILED", "Change detected in openbench-diagnostics.csv."; "Undo the change" → matches again; "Download the
  certificate" (HTML). Files live only in a temporary folder.
  It is not merged into "Try to cheat": that screen checks the core's evaluator run manifest, a different object.

### Checks
- `ruff check .` → All checks passed; `ruff format --check .` → 116 files already formatted.
- `pytest tests` → **585 passed** (was 545; +40 new: `test_judge_cheats.py`, `test_judge_certificate.py`).
- `pytest dashboard/tests` → **310 passed** (was 268; +42 new: `test_lab.py`). Existing tests not changed.
- `git diff main -- src/fusionmind configs` → empty. No new dependencies.
- The lab opens without errors in Chromium (no page exceptions, no JS errors), offline.

### Screenshots (`wispo/judge/screens/`)
`lab-variant-{1,2,3}-rig.png`, `lab-variant-1-rig-dark.png`, `lab-rig-cheat{2,3}.png`,
`lab-judge-cheat{1,2,3}.png`, `lab-cert-empty.png`, `lab-cert-bayes.png`, `lab-cert-tampered.png` (red check),
`lab-cert-restored.png`. Taken automatically with Playwright + Chromium against the running lab.

---

## G. QR site: prepared, NOT deployed

Changes (in both the generated page and the builder, so a rebuild gives the same page):
- `wispo-materials/v4/qr-site/index.html` and `wispo-materials/v4/_tools/build_site.py`:
  - "opens Dec 10" removed; the Code button stays a non-link with the badge "private for now" while `CODE_OPEN = False`.
    **`CODE_OPEN` was not switched on**: the repo is private. Once it is public: `CODE_OPEN = True` in `build_site.py`, rebuild, deploy.
  - "Paper and abstract: coming soon." removed (the manuscript PDF is not on the site; whether to add it is the team's call).
  - New first button **"Open the lab"** → https://fusionmind-lab.streamlit.app ("Try to rig a comparison and watch the judge catch it").
    Buttons in a 2×2 grid; on a phone the lab comes first.
- `wispo-materials/v4/_tools/TEAM.toml`: Yelzhan's role is "product, dashboard, design" (was "scientific decisions").
  ⚠️ TEAM.toml is the single source for the kit: on the next `make_kit.ps1` the role also changes on the slides, the handout and in the answers.
  The already generated slides/handout were **not** rebuilt.
- Checked: the builder's banned-word list (`BANNED`) finds nothing on the page; screenshots
  `screens/qr-site-desktop.png`, `screens/qr-site-phone.png`.
- The "Open the lab" link only works after the Streamlit Cloud deploy (item A; main file `dashboard/lab_app.py`).

Deploy command (on Yelzhan's PC, where Vercel is signed in; copy `index.html` from the repo into the v4\qr-site folder first, or rebuild):
```
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v4\_tools\deploy_site.ps1
```
Without the PowerShell wrapper, from the site folder: `npx --yes vercel@latest deploy --prod --yes`.

---

## E. Impact section: done

`docs/IMPACT.md`: English (~180 words), a short Russian version for slides, and ready-made paragraphs for a slide, the QR site and the
README, with where to put each. The principle is "Check first, then trust claims about AI". It states explicitly that the system checks
whether a comparison is fair and does not prove that a method is superior. The application domains (drones, kilns/furnaces, medical pumps)
are marked `[source needed]` / `[нужен источник]`: no source from `docs/citations.toml` covers them. No statistics, markets, quotes or
"already deployed" claims. The QR site and the README were not edited for this item: the texts are in the file.

---

## Round 2 (2026-12-10): look 2, fonts on Streamlit Cloud, jury pass

Instruction: Yelzhan chose design look 2; make it the default, fix fonts for Streamlit Cloud, walk the three steps
as the jury, take screenshots. Core, configs and existing tests not touched.

### 1. Look 2 is the default: done
- `dashboard/lab_app.py`: `DEFAULT_LOOK = "2"` (claim and judge side by side). Looks 1 and 3 stay available:
  `?look=1`, `?look=3` (`?look=2` or no parameter gives look 2).
- New test `test_look_two_is_the_default` (a fresh app opens on look 2, step 1, with the key "See the fair re-run").

### 2. Fonts without `run.py`: done (pitfall 1 of item A is fixed)
- `.streamlit/config.toml` (commit `cabc7c4`): `[server] enableStaticServing = true`.
- Same file (commit `49ab57a`): `[theme] primaryColor = "#F05A0A"`, the run key's orange from `tokens.LIGHT["run"]`.
  Without it Streamlit's own sliders were red when started without `run.py`. A test keeps the two values in step.
- Checked as Streamlit Cloud runs it, without `run.py`:
  `streamlit run dashboard/lab_app.py --server.headless true`
  - `/app/static/fonts/*.woff2` → 200 `font/woff2` (before: `text/html`);
  - in Chromium `document.fonts`: Barlow 400/500/600 and Martian Mono "loaded";
  - the slider is orange; no page errors, no exceptions, on all three steps.
- Tests: `test_fonts_are_served_without_run_py`, `test_the_accent_of_the_config_is_the_run_key_token`.
- Note for the deploy: `requirements.txt` is on `deploy/streamlit-cloud`, the lab and this config are on
  `feature/judge-mode`. Streamlit Cloud needs a branch that has both (main file `dashboard/lab_app.py`, Python 3.11).

### 3. Jury pass: what was simplified (lab files only)
- Questions: "Can you make one method look better?" / "What does a fair test say?" / "Can a changed file go unnoticed?".
- "What you're looking at" lines shortened to one sentence each.
- Step 1: the knob sits right under the cheat keys; claim (left) and judge (right); one orange key
  "See the fair re-run". The footer about "the same search" was removed (the first line already says it).
  Knob label for the lucky-run cheat: "Runs of Method A, best one kept (Method B runs once)".
- Step 2: one big verdict ("No practical difference") with the fair terms in one line
  ("100 tries each · 200 new cases · seed fixed in advance"); beside it "Your comparison: caught. <reason>"
  (or "fair") and the judge's rules marked "kept". The per-method error numbers moved into
  "More detail", so nobody reads them as a result. One orange key "Next: the certificate".
- Step 3: empty state is one line; the full seal moved into "More detail"; side legends "Pick a method",
  "Now try to cheat".

### 4. Screenshots (`wispo/judge/screens/`, 2x, launched without `run.py`)
`lab-v2-step1-rig.png`, `lab-v2-step2-judge.png`, `lab-v2-step3-cert-empty.png`, `lab-v2-step3-cert.png`,
`lab-v2-step3-cert-tampered.png`.

### Checks
- `ruff check .` → All checks passed; `ruff format --check .` → 116 files already formatted.
- `pytest tests` → 585 passed; `pytest dashboard/tests` → 313 passed (was 310; +3 new in `test_lab.py`).
- `git diff main -- src/fusionmind configs` → empty. Existing tests: unchanged.

Commits: `cabc7c4` (config static serving), `49ab57a` (look 2 + wording + screenshots), plus this progress/report commit.
