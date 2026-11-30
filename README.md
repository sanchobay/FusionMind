# FusionMind — Research Prototype

**Registered title:** FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration
**Scope:** *A reduced-order, fusion-propulsion-inspired control and optimization study.*
**Competition:** WISPO Bali Finals, December 2026 (exact date to be confirmed)
**Status line:** Research prototype · no fusion or plasma simulation · optimization-based tuning: **not yet implemented** · finals deliverable: Tier 1 only

> The registered title names the research direction. It does **not** mean that an AI controller or a fusion-propulsion simulation has been implemented or validated (ADR-003, ADR-004).

## Project status (2026-11-23)
| Item | Status |
|---|---|
| Scientific scope | **Approved:** Scope B, in tiers (ADR-002) |
| Tier 1 — robust-control benchmark on a dimensionless surrogate plant (**finals deliverable**) | Specified; **not implemented** |
| Tier 2 — reduced-order power-to-thrust model with a parametric, uncertain power source | **Optional future work**; built only if feasibility Gate G3 passes (default: not built) |
| Scope C — 0-D plasma burn modelling | **Deferred** (future work) |
| Optimization-based controller tuning (candidate C), compared with equal-budget grid search (B2); nominal PID (B1) as reference | **Not implemented** (planned; ADR-004, ADR-006) |
| Machine-learning / neural-network controller | **Not implemented, not planned for the MVP** |
| Experimental results | **None yet.** No protocol is frozen (Gate G2). The held-out test split can only be evaluated after the protocol and gains locks are committed following the single canonical workflow in TRD §7.6, with every held-out attempt recorded and disclosed. |
| Current app (`app.py`) | V0.1 **legacy toy demo**: a dimensionless first-order system with a feedforward + proportional controller |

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

Run the four legacy tests (T-LEG-01..04) with `python -m pytest -v`. Check the source with `python -m ruff check .` and `python -m ruff format --check .`.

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
| `docs/ADR-001.md` … `docs/ADR-013.md` | Architecture and scientific decisions. G0 accepted ADR-002 Amendment 1 and ADR-009, ADR-010, ADR-012, and ADR-013. ADR-003's title and subtitle are accepted and its remaining provisions are proposed. |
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
