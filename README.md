# FusionMind — Research Prototype

**Registered title:** FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration
**Scope:** *A reduced-order, fusion-propulsion-inspired control and optimization study.*
**Competition:** WISPO 2026 Finals, Bali · poster session 11 December 2026
**Status line:** Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending

> The registered title names the research direction. It does **not** mean that an AI controller or a fusion-propulsion simulation has been implemented or validated (ADR-003, ADR-004).

## In one minute

FusionMind is a fair, checkable way to compare two methods of tuning the same PID controller on a dimensionless one-equation test bench. Both methods get exactly the same budget: an equal-budget grid search (B2) and a cross-entropy search (candidate C). They are scored by integrated absolute error (IAE) in paired comparisons on cases neither method saw during tuning, and a pre-registered rule with four possible outcomes decides what may be claimed. The rules are frozen before the protected run (gate G2, with an environment fingerprint), and every saved run carries a SHA-256 manifest, so any changed byte is detected.

**No comparative result is presented.** The final protected run has not been run. Comparative experiments are pending G2.

| Open | Where |
|---|---|
| Lab: rig a comparison, watch the judge catch it (demonstration · made-up data · not evidence) | `python dashboard/run_lab.py` locally; online once deployed to Streamlit Cloud (main file `dashboard/lab_app.py`) |
| Jury dashboard (offline) | `python dashboard/run.py` → see [Run the dashboard](#run-the-dashboard) |
| Poster (A0) | [`wispo-materials/v4/poster/FusionMind-WISPO2026-poster-A0.pdf`](wispo-materials/v4/poster/FusionMind-WISPO2026-poster-A0.pdf) · team jury set: [`wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf`](wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf) |
| Manuscript (paper) | [`wispo-materials/sanzhar/jury-set/02-Manuscript/FusionMind-Manuscript.pdf`](wispo-materials/sanzhar/jury-set/02-Manuscript/FusionMind-Manuscript.pdf) |
| Abstract | [`wispo-materials/sanzhar/jury-set/03-Abstract/FusionMind-Abstract-250-words.pdf`](wispo-materials/sanzhar/jury-set/03-Abstract/FusionMind-Abstract-250-words.pdf) |
| QR site | https://fusionmind-wispo.vercel.app |
| Practice-data (dev) analysis — preliminary, not evidence | [`docs/dev-analysis/`](docs/dev-analysis/) |
| Plug in your own tuning method | [`src/fusionmind_openbench`](src/fusionmind_openbench) |
| Exploratory Bayesian tuner — exploratory · dev · not evidence | [`src/fusionmind_exploratory`](src/fusionmind_exploratory) |

## Project status

Gate status is unchanged since the latest RESEARCH_LOG entry (8 December).

| Item | Status |
|---|---|
| Scientific scope | Scope B approved in tiers (ADR-002). |
| Tier 1 | The simulation core, development harness and controller-tuning components are implemented. Formal simulation-core acceptance remains pending. |
| WISPO delivery | Sanzhar reports that he and Yelzhan jointly selected G4-I, the infrastructure-only delivery path, in person on December 8. Formal G4-I sign-off is pending. |
| Optimization-based controller tuning comparison | Planned under ADR-004 and ADR-006. Candidate C and equal-budget grid search (B2) are implemented. Nominal PID (B1) is a reference. |
| Machine-learning / neural-network controller | **Not implemented, not planned for the MVP** |
| Experimental results | **The final protected run has not been run.** Comparative experiments are pending G2. G2b is also pending. The repository holds practice (dev) data only. Held-out evaluation follows the protocol and gains locks and the attempt recording and disclosure requirements in [TRD §7.6](docs/TRD.md#76-canonical-experimental-workflow-normative-the-single-source-for-adr-007-and-implementation_plan). |
| Dashboard (`dashboard/`) | M6 dashboard with a jury view (the default): Overview, Break the controller, Try to cheat. Merged on 9 December (PRs #15 and #11). It never runs protected (tune/test) work; its runs are labelled illustrative and not evidence (`dashboard/README.md`). |
| Legacy app (`app.py`) | V0.1 legacy demo of a dimensionless first-order system with a feedforward and proportional controller. Kept for reference; it is **not** the dashboard. |
| Sibling packages | `src/fusionmind_exploratory` (exploratory search and harder models, PR #8), `src/fusionmind_openbench` (bench for outside tuners on practice cases, PR #9), `src/fusionmind_devanalysis` (four-outcome rule as code and the dev-split analysis in `docs/dev-analysis/`, PR #12). They sit outside the frozen `src/fusionmind`. Dev-split numbers are preliminary and are not the frozen comparison. |
| Tier 2 | Optional reduced-order power-to-thrust model with a parametric, uncertain power source. Subject to G3, which defaults to no-go. |
| Scope C | Deferred 0-D plasma burn modelling. |

**G0 PASS (2026-11-24).** Sanzhar approved directly in writing. Yelzhan approved verbally by phone, as reported by Sanzhar. The call date is unspecified. See `docs/IMPLEMENTATION_PLAN.md` §1.2 for the approval policy and `docs/RESEARCH_LOG.md` for the approval record.

## Scientific disclaimer
- This project does **not** simulate fusion plasma, a fusion reactor or a fusion engine. Nothing here has been validated against any real device.
- **Established [E]:** standard control and optimization methods (Tier 1). Tier 2 is optional and not scheduled; **if** built, it would use standard rocket relations (thrust, jet power, specific impulse) with assumed inputs.
- **Assumptions [S]:** the Tier 1 plant is abstract. The planned Tier 2 power source is a black-box stand-in for a fusion source with *assumed* parameter ranges. Any Tier 2 thrust or Isp numbers will follow from assumed inputs and are **not performance predictions**.
- **Future [F]:** plasma physics, magnetic-nozzle physics, thermal management, real-device data, learned controllers.
- The current demo's numbers are illustrative. No performance, efficiency or energy claims should be made from it.
- References listed in `docs/RESEARCH_LOG.md` are **unverified candidates** until marked "Verified".

## Install

From the repository root, create and activate a fresh Python 3.11 virtual environment.

```bash
# macOS/Linux
python3.11 -m venv .venv
source .venv/bin/activate
```

```powershell
# Windows
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

Use the pinned lock for development, CI, and the demo. It includes pytest and Ruff. The editable install uses the build backend pinned in `pyproject.toml`.

```bash
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m pip check
```

## Run the dashboard

```bash
python dashboard/run.py
```

This starts the dashboard offline with telemetry off and opens the jury view: Overview, Break the controller, Try to cheat. Do **not** use `streamlit run app.py` for the jury: that is the V0.1 legacy demo. The developer view is for work on the code only (`FM_DASHBOARD_MODE=developer`); see `dashboard/README.md`.

The legacy demo, if you need it: `python -m streamlit run app.py`.

## Reproduce the checks

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest            # tests/ (the CI suite)
python -m pytest dashboard/tests
```

The protected evaluation runs (tune and test splits) are human-only operations under TRD §7.6; they are not part of these checks.

## Install on an offline machine

For a fresh offline install, bring Python 3.11 with pip, the repository, and a wheelhouse. On a connected machine with matching Python, OS, and architecture, download the runtime and development wheels plus the editable build backend. The setuptools pin must match `pyproject.toml`.

```bash
python -m pip download --only-binary=:all: --dest wheelhouse -r requirements-lock.txt "setuptools==80.9.0"
```

Copy the wheelhouse onto the offline machine. From a fresh activated environment, install using only those wheels.

```bash
python -m pip install --no-index --find-links=wheelhouse -r requirements-lock.txt
python -m pip install --no-index --find-links=wheelhouse -e . --no-deps
python -m pip check
```

## Documentation map
| Document | Purpose |
|---|---|
| `docs/BRD.md` | Scope, objectives, limitations, risks, tiered deliverables |
| `docs/PRD.md` | Functional requirements with acceptance criteria and priorities |
| `docs/TRD.md` | Architecture, interfaces, models, configuration, provenance, integrity rules |
| `docs/IMPLEMENTATION_PLAN.md` | Milestones M1–M6 (+ optional M7), gates G0–G4 (G4-E evidence / G4-I infrastructure-only), protected rehearsal period |
| `docs/TEST_PLAN.md` | Test IDs and the claims checklist |
| `docs/ADR-001.md` … `docs/ADR-013.md` | Architecture and scientific decisions. G0 accepted ADR-002 Amendment 1 and ADR-009, ADR-010, ADR-012, and ADR-013. ADR-003’s title and subtitle are accepted. The December 7–8 records document agreement on ADR-003 items 2–5 (the provisions due at G2). Those provisions apply provisionally and become effective at G2 after formal sign-off. See the [December 8 in-person confirmation](docs/RESEARCH_LOG.md#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection). |
| `docs/RESEARCH_LOG.md` | Decisions, unresolved items, citation register, future pre-registration |

## Workflow
- Read the BRD → PRD → TRD → implementation plan before making major changes.
- One task = one branch = one Pull Request (see `CONTRIBUTING.md`). Never merge with failing tests.
- Record assumptions, pre-registrations, runs and deviations in `docs/RESEARCH_LOG.md`.

## Research integrity
- Follow the branding rule and the may-state / must-not-state table in `docs/TRD.md` §9.
- Every use of "AI", "intelligent" or "optimization" must point to implemented code, a test and a results run, or be explicitly marked "planned". Result statements say "optimization-based tuning", never "AI".
- Never present illustrative plots, tuning-split results or single-seed curves as experimental evidence.
- Report null and negative results.

## Team and contributions

Sanzhar Kuralbay, Turatbek Yelzhan (National School of Physics and Mathematics, Almaty) and Mukhametkaliev Akhmad (Innoverse, Taldykorgan) · Team ID KAZ-WISPO-2026-0001 · Supervisor: none.

- **Sanzhar Kuralbay:** science (scientific decisions; owner of the repository).
- **Turatbek Yelzhan:** product, dashboard, design.
- **Mukhametkaliev Akhmad:** see the manuscript (contributions section).

Scientific sign-off stays with the two teammates under IMPLEMENTATION_PLAN §1.2. Repository access follows ADR-012.

## Use of AI tools

Turatbek Yelzhan worked on the dashboard and materials with the help of Claude Code (Anthropic). Decisions, checking and responsibility for the result rest with the team.
Sanzhar Kuralbay: [to confirm with Sanzhar]. Mukhametkaliev Akhmad: [to confirm with Sanzhar].

## License

MIT, see [`LICENSE`](LICENSE). **The license is proposed; Sanzhar (the repository owner) confirms it.**
