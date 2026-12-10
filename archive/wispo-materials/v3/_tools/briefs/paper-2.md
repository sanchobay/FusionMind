# Brief for helper `paper-2` (task WIS-13), 2026-12-08, from the lead

You continue the work of helper `paper`, which was stopped at 17:16 because of a model budget.
The paper builds and prints, but at 11 pages; the limit is 8. You finish the paper (milestone M4).

## Read first, in this order

1. `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` — the rules for every helper. Binding.
2. `C:\Projects\FusionMind-presentation\v3\_tools\briefs\paper.md` — the original brief. Still valid.
3. `C:\Projects\FusionMind-presentation\v3\reports\paper.md` — the handover: commands that work, the cut
   plan, references, the planned fact list P01 to P42, what is left in order.
4. `C:\Projects\FusionMind-presentation\TASK-WIS13.md`, point E (what the owner asked for) and the
   "Principle" section (no invented numbers or citations, banned words, no internal codes).

## Done means

- `v3\paper\FusionMind-paper.pdf` (state pending) has **5 to 8 A4 pages including the references**, and so
  does every result state (`preview:ce-better`, `preview:grid-better`, `preview:no-difference`,
  `preview:unclear`). Previews: `v3\paper\preview\FusionMind-paper-<state>.pdf`.
- All required parts stay: title (the registered one, unchanged) and subtitle, authors with placeholders,
  abstract, introduction, related work (verified references only), method, setup, the result slot in every
  state, limitations, the exploratory section clearly separated and labelled
  `exploratory · dev split · not evidence`, references, figures.
- You looked at **every page** of the pending PDF and of one result-state PDF with your own eyes (render with
  `v3\_tools\render_pdf.ps1`), and at the page count of all five. No text cut off, no label touching a box
  (Figure 1 "command" is a known fault), no large white gap you could close.
- `v3\reports\paper-sources.md` exists: facts P01 ... in the format of `v3\SOURCES-v3.md`
  (`label: path:line` — “quote”, labels `main|package|repo|kit|v3|jury|openbench|explore`; read that file's
  table of labels), and the lead's checker passes for it:
  `C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B C:\Projects\FusionMind-presentation\v3\_tools\check_sources_v3.py C:\Projects\FusionMind-presentation\v3 C:\Projects\FusionMind C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07 C:\Projects\FusionMind-wt`
  Every P number cited in the paper is defined; every quote is found. A claim you cannot source is cut.
  Facts already in `SOURCES.md` (F..), `SOURCES-v2.md` (N..), `SOURCES-v3.md` (V..) may be cited instead.
  Test counts of the new branches: `v3\COMMITS.md` holds the lead's own runs; cite it only if the paper needs them.
- `v3\paper\REFERENCES-TO-VERIFY.md`: every reference marked †, with what was checked (DOI, arXiv or
  publisher page, from `v3\paper\references-verified.md`) and what a person still has to confirm.
- The lead's word scan of the built Markdown has no hit you did not intend, and you say each intended one:
  `...\scratch\venv\Scripts\python.exe -B C:\Projects\FusionMind-presentation\v3\_tools\scan_words.py C:\Projects\FusionMind-presentation\v3\paper\FusionMind-paper.md`
- `v3\reports\paper.md` rewritten as one complete report (done, commands with real results, pages per
  state, references, what a person must confirm, human decisions: unchanged, pending human sign-off).
  End your turn with a short summary for the lead.

## How to cut (from the handover; your judgement may differ, say why)

Typography and figure height first (margins, font size and leading of body text, figure heights), then
text: say each thing once (Table 1 and the method sections repeat each other), shorten related work to what
the reader needs, keep the limitations whole. Do not drop the exploratory section or the result slot.
Never cut a "not", a limit or a label that keeps a claim honest.

## Limits (in addition to AGENT-RULES.md)

- Write only: `v3\_tools\templates\Paper.md`, `v3\_tools\build_paper.py`, `print_paper.py`,
  `make_paper_figures.py`, `v3\paper\**`, `v3\reports\paper.md`, `v3\reports\paper-sources.md`, scratch
  under `v3\_tools\build\paper2\`. Nothing else (not `make_kit.ps1`, not `kit.py`, not other templates).
- Keep the command line of `build_paper.py` and `print_paper.py` as it is: the lead's `make_kit.ps1` calls
  `build_paper.py --template --state --out-dir --fonts --figures [--accept-stated-outcome]` and
  `print_paper.py <paper.html> <out.pdf>`.
- Printing uses Chromium: take the lock first (`lock.ps1 acquire -Owner paper2`), release right after,
  also after a failure. If it is busy, edit and try again later.
- No installs, no network fonts, nothing sent. Never bare `python`. Never open `results/tier1-v1/test` or
  `tune`, never `.env`. No git command that writes.
- Time: done and reported by 19:30. If time runs short, the page limit and the sources file come first.
