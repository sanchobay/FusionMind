# Brief for helper `texts-2` (task WIS-13), 2026-12-08, from the lead

You continue the work of helper `texts`, which was stopped at 17:21 because of a model budget.
Its work is good and on disk. You finish what is left. Time limit: everything done and reported by 18:20.

## Read first, in this order

1. `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` — the rules for every helper. They are binding.
2. `C:\Projects\FusionMind-presentation\v3\_tools\briefs\texts.md` — the original brief of `texts`. Still valid.
3. `C:\Projects\FusionMind-presentation\v3\reports\texts.md` — the handover: what is done (section 1 to 3),
   what is left (section 4), open questions (section 5).

## What to do, in this order

1. **Russian crib.** `v3\_tools\templates\Speech-RU-crib.md` is a complete draft. Render it for the state
   `pending` and for one result state (for example with the scratch checker
   `v3\_tools\build\texts\check_texts.py`, or with `kit.render(kit.preview_state(...))` from `v3\_tools\kit.py`)
   into a scratch folder under `v3\_tools\build\texts2\`, read both by eye, fix what reads badly, and check it
   against the trimmed speeches (`v3\_tools\templates\Speech-3min.md`, `Speech-1min.md`; rendered:
   `v3\speech\Speech-3min.md`, `Speech-1min.md`): same slides, same order, same facts, nothing the speech
   does not say. Plain short Russian, no filler. Remove the first line "DRAFT, not checked" when done.
2. **Drill, four files** in `v3\_tools\templates\drill\`: `RUBRIC.md`, `MOCK-JUDGE-PROMPT.md`,
   `DRILL-10min.md`, `DRILL-20min.md`. `texts` wrote some of them in its last minutes (at least `RUBRIC.md`,
   17:16): check those against the handover and finish them; do not start them again. Write the missing
   ones from the version 2 files in `v3\drill\` (copies; do not edit them, they are replaced when the lead
   builds the kit). Follow section 4, points 2 to 4, of the handover
   exactly: question numbers of the new `Jury-QA.md`, state blocks (`<!-- if: pending -->`, `<!-- if: result -->`,
   `<!-- end -->`), reference answers copied word for word from `Jury-QA.md`, "Try to cheat" instead of
   the live illustration, no speech length or date that can go stale.
3. **Checks.** Run `check_texts.py` on the crib and the four drill files (every state must render, no
   placeholder in the pending state, no banned word or internal code in a spoken line). Run the lead's
   source checker (read-only):
   `C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B C:\Projects\FusionMind-presentation\v3\_tools\check_sources_v3.py C:\Projects\FusionMind-presentation\v3 C:\Projects\FusionMind C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07 C:\Projects\FusionMind-wt`
   (problems of the form `CITED BUT NOT DEFINED P..` belong to the paper helper; ignore them, report any other).
   Run the lead's word scan on your files:
   `...\scratch\venv\Scripts\python.exe -B C:\Projects\FusionMind-presentation\v3\_tools\scan_words.py <file> [<file> ...]`
   (a banned word inside a juror's trap question or inside a list of "words not to say" is allowed; every
   other hit is fixed).
4. **Report.** Add a section "## texts-2" at the end of `v3\reports\texts.md`: files written, checks with
   the real output lines you saw, what you could not do, open questions. Then end your turn with a short
   summary for the lead.

## Limits

- Write only: `v3\_tools\templates\Speech-RU-crib.md`, `v3\_tools\templates\drill\*`, scratch files under
  `v3\_tools\build\texts2\`, and `v3\reports\texts.md` (append only). Nothing else.
- Do not edit `Jury-QA.md` unless a check shows a real error; if you do, say exactly what and why in the report.
- Do not edit the speech templates, `kit.py`, `build_texts.py`, `make_kit.ps1` or anything outside the list above.
  Do not run `make_kit.ps1`: the lead builds the kit.
- No git command that writes, no installs, no network, nothing sent. Never open `results/tier1-v1/test` or
  `tune`, never `.env`. No heavy jobs (PowerPoint, browser, Streamlit, test suites): you do not need them.
- Never call bare `python`; use the interpreter above with `-B` and `PYTHONDONTWRITEBYTECODE=1`.
- Every number and claim traces to a fact already in `SOURCES.md` (F..), `SOURCES-v2.md` (N..),
  `SOURCES-v3.md` (V..) or `reports/texts-sources.md` (T..). Do not add facts without a file and line.
