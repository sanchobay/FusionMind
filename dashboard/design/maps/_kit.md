# Kit parts — catalogue (target: `dashboard/kit/`, built in A2)

**Build classes:**
- **native**: a plain `st.*` call.
- **native + CSS**: an `st.*` call styled by the one kit CSS layer (`theme.css`, generated from `tokens.py`).
- **kit HTML**: a small HTML fragment rendered with `st.markdown(..., unsafe_allow_html=True)`, only inside `dashboard/kit/components.py`, escaped, with `data-fm` attributes.

No part needs a custom JS component (D-027).

| Kit part | Mockup class / `data-fm` | Props | Build |
|---|---|---|---|
| `page_config()` | — | title, icon=`dashboard/assets/favicon.svg` (◈ from tokens) | native (`st.set_page_config`, only in `app.py`) |
| `sidebar_nav(pages, pending)` | `.sb`, `.sb-link`, `.sb-cap` / `sidebar` | sections: list[(caption, list[Page])]; pending: set of page ids | native + CSS: `st.navigation(position="hidden")` + `st.sidebar.caption` + `st.page_link(page, label, disabled=…)` |
| `sidebar_brand()` | `.sb-brand` | — | native + CSS (`st.logo` with the glyph SVG + caption) |
| `sidebar_status(state)` | `.sb-foot` / `sidebar_status` | results_state, live_split="dev", network="offline" | kit HTML |
| `page_header()` | `.hdr` / `page_header`, `subtitle`, `status_line` | status_line: str (from `claims.status_line(ResultsState)`) | kit HTML (one component, every page; T-UI-01) |
| `page_title(title, lead, badges)` | `.ptitle` / `page_title` | title, lead (markdown), badges: list[Badge] | native + CSS (`st.title`, `st.markdown`) + `badge` |
| `badge(kind, text=None)` | `.badge.<kind>` / `badge` | kind ∈ evidence, dev, textbook, published, whatif, legacy, verifier, pending; run_id for evidence | kit HTML (`st.badge` lacks the colours and the dot; kept in the kit) |
| `card(title, sub, badges)` | `.card` / `card` | title, sub, badges (≥1 when it holds data), synthetic: bool (mockup only) | native + CSS: `st.container(border=True)` + header via `kit HTML` |
| `kpi_row(title, badges, tiles, cols)` | `.kpi-group` / `kpi_row` | title, badges, tiles: list[Kpi], cols 3/4 | native + CSS: header (kit HTML) + `st.columns(n)` |
| `kpi(label, value, unit, foot, series, lowest)` | `.kpi` / `kpi` | label, value: str (formatted), unit, foot, series key (swatch), lowest flag | native + CSS (`st.metric(label, value, help)` restyled; swatch and "lowest" flag via kit HTML label) |
| `callout(kind, key, body)` | `.callout.<kind>` / `callout` | kind ∈ info, warn, ok, bad; key text (e.g. "IN-SAMPLE") | native + CSS (`st.info`/`st.warning`/`st.success`/`st.error`, icon removed, key as bold prefix) |
| `select(label, options)` | `.select` / `select` | label, options, help | native + CSS (`st.selectbox`) |
| `slider(label, lo, hi, value, step, help)` | `.slider` / `slider` | label, bounds, value, step, help | native + CSS (`st.slider`) |
| `toggle(label)` | `.toggle` / `toggle` | label, value | native (`st.toggle`) |
| `radio(label, options)` | `.radio` / `radio` | label, options, index | native (`st.radio`) |
| `number_input(label, value)` | `.input` / `number_input` | label, value, format | native (`st.number_input`) |
| `button(label, kind)` | `.btn`, `.btn.primary` / `button` | label, primary: bool, disabled | native + CSS (`st.button(type="primary"/"secondary")`, `st.download_button`) |
| `tabs(labels)` | `.tabs` | labels | native + CSS (`st.tabs`) |
| `data_table(df, numeric_cols)` | `.tbl` / `table` | DataFrame, numeric column formats | native + CSS: `st.table` (static, fully styleable) for small tables; `st.dataframe` only when sorting is needed (canvas, theme-styled only) |
| `kv_list(pairs)` | `.kv` (`dl`) / `hash_strip` | list[(key, value)] in mono | kit HTML |
| `status_list(items)` | `.steps-list` + `.st.<pass/pend/fail/na>` | list[(label, status)] | kit HTML (status words always as text) |
| `verdict(word, ok, detail)` | `.verdict` | word VERIFIED/REJECTED, ok, detail | kit HTML |
| `empty_state(title, text, actions)` | `.empty` / `empty_state` | title, text, actions (page_links) | kit HTML + native `st.page_link` buttons |
| `loading(text)` | `.spin`, `.skel` | text | native (`st.spinner(text)` / `st.status`); skeleton via CSS on the placeholder container |
| `legend(series)` | `.legend` / `legend` | list of series keys | kit HTML (same dash as the chart). Altair's own legend is switched off so it matches. |
| `response_chart(trace_a, trace_b, measured)` | `svg.chart` / `chart` | traces, series keys, y title "Normalized output (dimensionless)", x "Time (step)" | native + theme (`st.altair_chart`, step interpolation, `strokeDash` per series, MOCK watermark not in the app) |
| `command_chart(trace, u_max)` | `svg.chart` | commanded vs applied, saturation bands (rect marks), limit rule | native + theme (Altair layer) |
| `line_xy_chart(...)` | `svg.chart` | sensitivity / convergence lines | native + theme (Altair) |
| `scatter_gains(grid_pts, cem_pts)` | `svg.chart` | points with shape per tuner | native + theme (Altair `point`, `shape` channel) |
| `interval_chart(rows)` | `svg.chart` (forest) | contrast rows (label, lower median, lo, hi), "unbounded" handling | native + theme (Altair `rule` + `point`) |
| `loop_diagram()` | `svg.diagram` / `diagram` | — (static) | kit HTML (static SVG asset, CSS colours from tokens) |
| `mock_ribbon` / `.mock` tag / `rs-switch` | mockup only | — | **not built**: mockup-only markers |
