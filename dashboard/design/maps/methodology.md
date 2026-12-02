# Map: Methodology (`mockup/methodology.html`)
Page (A2): `dashboard/pages/07_methodology.py`. Source: typed config + parameters loaders (assumptions, FR-T1-09), TRD §9.2 (claims, paraphrased, D-029), TRD §7.2/§7.6.

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Assumptions table with [E]/[S]/[F] tags | `card` + `data_table` + tag chips | generated from config; test fails on missing tag | native + CSS (`st.table`, tag via column formatting) or kit HTML table |
| "What we may and may not say" table | `card` + `data_table` | paraphrased; no banned words | native + CSS |
| Controllers in the protocol | `card` + `data_table` | C, B2, B1, C_nom, legacy_ffp (pid_fixed omitted) | native + CSS |
| Workflow and gates table | `card` + `data_table` + status words | gate status from repo docs | native + CSS |
