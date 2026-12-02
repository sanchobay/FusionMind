# Map: Overview (`mockup/index.html`)
Page file (A2): `dashboard/pages/01_overview.py`. Source of truth: static text + `ResultsState` (status, held-out card).

| Mockup element | Kit part | Props | Build |
|---|---|---|---|
| Sidebar (sections, active "Overview", pending explainers, status box) | `sidebar_nav`, `sidebar_brand`, `sidebar_status` | pending={mission, engine} | native + CSS / kit HTML |
| Claims banner (title, subtitle, status line) | `page_header` | status_line from `claims.status_line(state)` | kit HTML |
| "Overview" + lead | `page_title` | no badge (no data) | native + CSS |
| Three cards: What this is / What we do not claim / Where things stand | `card` ×3 in `st.columns(3)`; `status_list` | statuses from repo docs (merged/pending/not run) | native + CSS + kit HTML |
| Feedback loop schematic | `card` + `loop_diagram` | caption "Schematic, not to scale" | kit HTML (static SVG) |
| Held-out results card ("NOT RUN" + Open Results) | `card` + `verdict` + `st.page_link` | state word from `ResultsState` | kit HTML + native |
| "Booth path · 90 seconds" tiles A–D | `st.columns(4)` of `st.page_link` styled as cards | target page, one-line text | native + CSS |
| MOCK ribbon | — | — | mockup only |
