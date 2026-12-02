# Map: Results (`mockup/results.html`, states `#no-results`, `#infra-only`, `#evidence`, `#invalid`)
Page (A4): `dashboard/pages/05_results.py`. Source: `backend/results_loader.py` → `ResultsState` (spec §7). The state switcher is mockup only.

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Title + lead (no badge until EVIDENCE) | `page_title` | — | native + CSS |
| State switcher (MOCKUP ONLY) | — | — | not built |
| NO_RESULTS: empty panel + actions + "What has to happen" gate list | `empty_state`, `status_list` | gate statuses from repo | kit HTML + `st.page_link` |
| INFRA_ONLY: warn callout, accepted milestones, pending list, no numbers | `callout`, `card`, `status_list`, `badge(pending)` | milestone list from docs | kit HTML |
| EVIDENCE: synthetic callout (mockup only) | — | — | not built |
| EVIDENCE: primary contrast KPI row (median ΔIAE, CI, worst case, failure count) | `kpi_row` + `kpi` | badges=[evidence(run_id)]; "unbounded" strings for ±inf | native + CSS |
| EVIDENCE: contrast interval chart | `card` + `interval_chart` | rows C−B2 (primary), C−B1, B2−B1 | native (Altair) |
| EVIDENCE: provenance kv + export buttons | `card`, `kv_list`, `st.download_button`×2 | run_id, suite, hashes, commit, evidence_status, attempt | kit HTML + native |
| EVIDENCE: medians table E-P, failure list | `card` + `data_table` | failed/N/A distinct | native + CSS |
| EVIDENCE: supplementary tabs E-S/E-A/E-X | `card` + `tabs` | labelled descriptive | native + CSS |
| INVALID: red callout with verifier message, loader-check table | `callout(bad)`, `data_table` with `st.` statuses | checks per spec §7 that the UI can run (GAP-4) | native + CSS |
