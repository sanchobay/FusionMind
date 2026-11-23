# FusionMind — Research Prototype

**Project:** AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration  
**Status:** V0.1 research scaffold / educational control demonstrator  
**Competition:** WISPO Bali Finals, December 2026

## What this is
An interactive **abstract dynamic-system control demonstrator** that explores feedback control and disturbances. The current equations and numerical values are illustrative: **not** a verified fusion reactor, nuclear system, or rocket propulsion model. No performance or energy-saving claims should be made from this demo.

## Start
Python 3.10+ recommended.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Run checks: `python -m unittest discover -s tests -v`.

## Workflow
Read `docs/BRD.md` → `docs/PRD.md` → `docs/TRD.md` → `docs/IMPLEMENTATION_PLAN.md` before making major changes. Use feature branches and Pull Requests. Record experimental assumptions and conclusions in `docs/RESEARCH_LOG.md`.

## Research integrity
This is an early proof-of-workflow. The 'intelligent' controller is **not implemented**. Future comparisons must report model assumptions, validation, control definitions, identical test scenarios, and measured uncertainty. Never present illustrative plots as measured experimental results.
