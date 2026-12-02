# Map: Tamper check (`mockup/tamper-check.html`)
Page (A3): `dashboard/pages/08_tamper_check.py`. Source: `backend/tamper.py` (port of `stand/tamper.py`): temp copy, edit, `provenance.verify_payloads`, cleanup in `finally`.

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Title + VERIFIER badge | `page_title` | — | native + CSS |
| Edit card: row select, metric select, number input (focus state shown), forger-level radio | `card`, `select`×2, `number_input`, `radio` | rows from the copy's episodes.csv | native + CSS |
| Two verdict cards (untouched / edited) | `card` + `verdict` | ok/bad word + verifier message | kit HTML |
| SHA-256 before/after + "committed files unchanged" / "temp folder deleted" | `card`, `kv_list`, `status_list` | real hashes in app (mock here) | kit HTML |
| Limit callout (TRD §7.3) | `callout(info)` | — | native + CSS |
