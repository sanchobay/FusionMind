# FusionMind — Research Prototype

**Registered title:** FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration
**Scope:** *A reduced-order, fusion-propulsion-inspired control and optimization study.*
**Competition:** WISPO Bali Finals, December 2026 (exact date to be confirmed)
**Status line:** Research prototype · no fusion or plasma simulation · controller-tuning code implemented · optimization-based tuning comparison: planned, not yet evaluated

> The registered title names the research direction. It does **not** mean that an AI controller or a fusion-propulsion simulation has been implemented or validated (ADR-003, ADR-004).

## Project status on 10 December 2026

Gate status is unchanged since the latest RESEARCH_LOG entry (8 December).

| Item | Status |
|---|---|
| Scientific scope | Scope B approved in tiers (ADR-002). |
| Tier 1 | The simulation core, development harness and controller-tuning components are implemented. Formal simulation-core acceptance remains pending. |
| WISPO delivery | Sanzhar reports that he and Yelzhan jointly selected G4-I, the infrastructure-only delivery path, in person on December 8. Formal G4-I sign-off is pending. |
| Optimization-based controller tuning comparison | Planned under ADR-004 and ADR-006. Candidate C and equal-budget grid search (B2) are implemented. Nominal PID (B1) is a reference. |
| Machine-learning / neural-network controller | **Not implemented, not planned for the MVP** |
| Experimental results | **None yet.** Comparative experiments are pending G2. G2b is also pending. Held-out evaluation follows the protocol and gains locks and the attempt recording and disclosure requirements in [TRD §7.6](docs/TRD.md#76-canonical-experimental-workflow-normative-the-single-source-for-adr-007-and-implementation_plan). |
| Current app (`app.py`) | V0.1 legacy demo of a dimensionless first-order system with a feedforward and proportional controller. |
| Dashboard (`dashboard/`) | Streamlit dashboard with a jury mode, merged on 9 December (PRs #15 and #11). It never runs protected (tune/test) work; its runs are labelled illustrative and not evidence (`dashboard/README.md`). |
| Sibling packages | `src/fusionmind_exploratory` (exploratory search and harder models, PR #8), `src/fusionmind_openbench` (bench for outside tuners on practice cases, PR #9), `src/fusionmind_devanalysis` (four-outcome rule as code and the dev-split analysis in `docs/dev-analysis/`, PR #12). They sit outside the frozen `src/fusionmind`. Dev-split numbers are preliminary and are not the frozen comparison. |
| Tier 2 | Optional reduced-order power-to-thrust model with a parametric, uncertain power source. Subject to G3, which defaults to no-go. |
| Scope C | Deferred 0-D plasma burn modelling. |

The Kazakhstan WISPO roster has three participants, including an exhibition-materials contributor. Scientific sign-off stays with the two teammates under IMPLEMENTATION_PLAN §1.2. Repository access follows ADR-012.

## Scientific disclaimer
- This project does **not** simulate fusion plasma, a fusion reactor or a fusion engine. Nothing here has been validated against any real device.
- **Established [E]:** standard control and optimization methods (Tier 1). Tier 2 is optional and not scheduled; **if** built, it would use standard rocket relations (thrust, jet power, specific impulse) with assumed inputs.
- **Assumptions [S]:** the Tier 1 plant is abstract. The planned Tier 2 power source is a black-box stand-in for a fusion source with *assumed* parameter ranges. Any Tier 2 thrust or Isp numbers will follow from assumed inputs and are **not performance predictions**.
- **Future [F]:** plasma physics, magnetic-nozzle physics, thermal management, real-device data, learned controllers.
- The current demo's numbers are illustrative. No performance, efficiency or energy claims should be made from it.
- References listed in `docs/RESEARCH_LOG.md` are **unverified candidates** until marked "Verified".

## Start (V0.1 legacy demo)
**G0 PASS (2026-11-24).** Sanzhar approved directly in writing. Yelzhan approved verbally by phone, as reported by Sanzhar. The call date is unspecified. See `docs/IMPLEMENTATION_PLAN.md` §1.2 for the approval policy and `docs/RESEARCH_LOG.md` for the approval record.

### Install from the lock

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

### Launch after installation

The installed demo runs offline with Streamlit telemetry disabled.

```bash
python -m streamlit run app.py
```

Run the test suite, which includes the four legacy tests (T-LEG-01..04), with `python -m pytest -v`. Check the source with `python -m ruff check .` and `python -m ruff format --check .`.

### Install on an offline machine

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
