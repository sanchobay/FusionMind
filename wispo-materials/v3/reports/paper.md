# Report: the paper (helpers `paper` and `paper-2`, task WIS-13) · 8 December 2026, 17:55

One complete report. It replaces the partial handover of helper `paper` (17:15). Helper `paper-2` continued
from it on the brief `_tools/briefs/paper-2.md`.

## Done

- **The paper fits the limit in every state: 8 A4 pages including the references.** It was 11 pages before this
  round. The cuts are typography and figure heights first, then text. No limit and no honest label was cut.
- All required parts are there: the registered title (unchanged) and subtitle, contribution line, status line,
  authors with placeholders, abstract, 1 Introduction, 2 Related work, 3 Method, 4 Experimental setup,
  5 Results (with the result slot in every state), 6 Limitations, 7 Exploratory extensions (framed note, label
  `exploratory · dev split · not evidence`), 8 Conclusion, Author contributions, Use of AI tools, References.
  There are 6 figures and 5 tables.
- **Figure 1 fixed:** the label "command" now has clear space on both sides (before, it touched both boxes).
- `reports/paper-sources.md` defines facts P01 to P42 with 409 file:line quotes. The lead's checker reports
  0 problems. Every P number cited in the paper is defined.
- `paper/REFERENCES-TO-VERIFY.md` written: the 12 † references with what was checked and what a person must
  confirm, and the 3 unmarked ones with their status on record.
- The lead's word scan of the built Markdown: no unintended hit (details below).
- I looked at every page of the final pending PDF and of the final `grid-better` preview with my own eyes.
  For the other three result states I checked the page count only, as the lead's budget rule of 17:41 says.

## Pages and words per state (final build)

| State | PDF | Pages | Words in all / without references / abstract |
|---|---|---|---|
| pending | `paper/FusionMind-paper.pdf` (235,571 bytes) | **8** | 4,587 / 4,122 / 176 |
| preview:ce-better | `paper/preview/FusionMind-paper-ce-better.pdf` (239,921) | **8** | 4,624 / 4,159 / 184 |
| preview:grid-better | `paper/preview/FusionMind-paper-grid-better.pdf` (240,057) | **8** | 4,637 / 4,172 / 184 |
| preview:no-difference | `paper/preview/FusionMind-paper-no-difference.pdf` (239,626) | **8** | 4,606 / 4,141 / 183 |
| preview:unclear | `paper/preview/FusionMind-paper-unclear.pdf` (239,999) | **8** | 4,587 / 4,122 / 182 |

In the two states I looked at (pending, `grid-better`), page 8 holds only references and is less than half full,
so typing in the real numbers should not create a ninth page. For the other three states I know only the page
count. Print and count again after filling: a person has to see that.

Page previews of the pending PDF: `paper/preview/pending-p1.png` … `pending-p8.png` (1100 px wide).

## Files (the presentation folder is not a git repository; A added, M modified)

- M `v3/_tools/templates/Paper.md`: the source, a template with result slots
- M `v3/_tools/build_paper.py`: CSS only (A4 margins and spacing). The command line is unchanged.
- M `v3/_tools/print_paper.py`: the text-column width of the layout check, 168 to 178 mm. The command line is unchanged.
- M `v3/_tools/make_paper_figures.py`: Figure 1 fixed; all six figures shorter; Figure 5 label moved
- M `v3/paper/FusionMind-paper.md`, `.html`, `.pdf`: the pending build, now current
- M `v3/paper/figures/fig1-loop.svg` … `fig6-models.svg`: redrawn
- A `v3/paper/REFERENCES-TO-VERIFY.md`
- A `v3/paper/preview/FusionMind-paper-{ce-better,grid-better,no-difference,unclear}.pdf`, `pending-p1.png` … `pending-p8.png`
- A `v3/reports/paper-sources.md`. A sub-agent drafted it on my written brief; it wrote only that file. I checked
  it with the lead's checker and edited it in six places.
- M `v3/reports/paper.md`: this report
- Scratch: `v3/_tools/build/paper2/` (result-state builds, page renders). The old scratch of helper `paper` in
  `v3/_tools/build/paper/` is left as it was.
- Not touched: `make_kit.ps1`, `kit.py`, other templates, `paper/references-verified.md`, any repository or package.

## Engineering verification (commands as run, actual results)

From `C:\Projects\FusionMind-presentation\v3\_tools` in Git Bash (`PY=/c/Projects/FusionMind-presentation/scratch/venv/Scripts/python.exe`):

```
$PY -B make_paper_figures.py
$PY -B build_paper.py --template templates/Paper.md --state pending --out-dir ../paper --fonts ../slides/fonts --figures ../paper/figures
$PY -B build_paper.py --template templates/Paper.md --state preview:<outcome> --out-dir build/paper2/<outcome> --fonts ../slides/fonts --figures ../paper/figures
powershell -NoProfile -ExecutionPolicy Bypass -File lock.ps1 acquire -Owner paper2
/c/Projects/fm-tools/venv/Scripts/python.exe -I -B print_paper.py ../paper/FusionMind-paper.html ../paper/FusionMind-paper.pdf
/c/Projects/fm-tools/venv/Scripts/python.exe -I -B print_paper.py build/paper2/<outcome>/FusionMind-paper.html ../paper/preview/FusionMind-paper-<outcome>.pdf
powershell -NoProfile -ExecutionPolicy Bypass -File lock.ps1 release -Owner paper2
powershell -NoProfile -ExecutionPolicy Bypass -File render_pdf.ps1 -Pdf ../paper/FusionMind-paper.pdf -OutDir ../paper/preview -Width 1100 -Prefix pending
```

| Check | Result |
|---|---|
| Figures | 6 drawn, none pending. Heights in units: 136, 170, 170, 186, 180, 186 (before: 172, 212, 194, 222, 216, 218) |
| Print, all five states | 8 pages each; "wider than the text column: nothing"; "figure labels outside their picture: nothing"; "requests blocked: 0"; fonts Barlow 400/500/600 and Martian Mono SemiCond 400 loaded |
| Rounds | first print 9 pages (gaps on pages 2, 4, 5); second print 8 pages with a 41 mm gap on page 6; third print 8 pages without large gaps |
| Outcome sentences | each result build holds its own sentence of `kit.OUTCOME_SENTENCES` 3 times and no other; pending holds none, no placeholder, and the pending status line |
| Build from the real fill-in file | `--state ../result-slots/RESULT.toml` gives "state: pending" (`done = false`) |
| Lock | acquired and released 4 times as `paper2`, each time released right after the print; no process of mine is running |
| Sources checker (final run, after the last edit to any file it reads) | `reports/paper-sources.md: facts 42, references 409, with a quote 409`; `SOURCES-v3.md: facts 8, references 44, with a quote 43`; `reports/texts-sources.md: facts 13, references 67, with a quote 67`; `note: T07 is cited in no deliverable yet`; **`problems: 0`**, exit 0 |
| Word scan of `paper/FusionMind-paper.md` (final run) | group 1: 3 hits; group 2: **0 hits**; exit 1 because of group 1. The same counts in all four result builds. |

The word-scan hits, each intended:
- Group 1 ("machine learning", 3): only inside cited venue or book titles: [6] "International Conference on Machine
  Learning", [10] "Journal of Machine Learning Research", [14] "Gaussian Processes for Machine Learning".
- Group 3 "AI" (5): the one allowed sentence ("the title's 'AI-driven optimization' refers to derivative-free
  optimization-based controller tuning", followed by "Its evaluation is planned and has not been run"); the
  heading and two sentences of "Use of AI tools"; the † note. The brief requires the last two, and the section
  says the words mean assistants, not the method.
- Group 3 "simulate" (5): all negative ("no plasma … is simulated"). "pre-registered" (1): title of [9].
  "better / win" (12): "unfair ways to win", "the best of many runs", "names no winner", "expected-improvement
  rule". "dev split" (3): the exploratory label. "slot" (53): placeholders and reference numbers.
- "Optimization" outside the title: only in the allowed sentence, in "Bayesian optimization" next to the word
  "exploratory" (Section 2, Section 7), and in cited titles.

## What changed in this round, and why

1. **Typography** (`build_paper.py`). Margins went from 17/21/20/21 mm to 13/16/15/16 mm. Body text stays
   10.5 pt (the brief's minimum), with line height 1.4 to 1.3. Paragraph, heading, figure, equation and title
   spacing is tighter. Tables and captions went from 8.9 to 8.5 pt. References are 8 pt in two columns.
2. **Figures** (`make_paper_figures.py`). All six are shorter, same content. Figure 1: the arrow between the
   controller and the limit box is now 58 units long, and a width check keeps the label "command" inside it.
   Figure 3: the boxes are lower, and the connectors run on two levels so that no two runs share a line.
   Figure 5: the label and the run details sit under the legend, clear of the low scores.
3. **Text** (say each thing once; the limitations kept whole):
   - The introduction's list of the four unfair ways became one paragraph. Table 1 and Figure 3 carry the detail.
   - Related work: the last two paragraphs were merged.
   - 3.6: the five steps are named once; Figure 3 shows them.
   - 4.2: the notation is now IAE_i(ce) − IAE_i(grid). The stacked sub- and superscripts had broken the line spacing.
   - 5.2: the bullets are shorter.
   - Figure 5 moved next to Figure 6 at the end of Section 7. This closed a 41 mm gap at the foot of page 6.
4. **Wording fixed after the source check.** Each claim now says only what its source says:
   - "Apart from the budget, the safeguards are procedural" (abstract, introduction) and "The budget is enforced
     in code; the other answers are procedural" (conclusion). The equal budget is enforced in code, so
     "procedural" was not true of all four answers.
   - "The proposed primary score" (`docs/ADR-008.md:27` says "Proposed primary").
   - "Every practice or test run writes a per-case file". A tuning run writes a file with one row per try.
   - "the rule proposal of 2 December 2026" instead of "the team's rule proposal". The file is a recovered
     proposal, and both teammates' decisions are pending.
   - "A delivery report of 7 December 2026 records 331 passing automated tests" instead of "The team's record".
   - Margin: "a project-specific choice … the proposal asks the team to record why it is appropriate" instead of
     "not a derived value".
   - Table 1, row 1: "It does not show that the budget is enough for either search to converge". The source
     says "These choices give no convergence guarantee".
   - Limitations: "with one operator and one reviewer" instead of "for a small team with one operator".
   - Section 7 note and 5.3: the code is "not yet committed, merged or reviewed by a human". The files are untracked.
   - Use of AI tools: "for code, review, documentation and these materials". There is no record that assistants
     wrote tests. Also "one designated team member runs the tuning and the final test by hand": no file names
     the operator; `docs/TRD.md:342` says "One designated operator".

## References (15 in the paper)

- Not marked, verified by the science owner: [2] Rivera, Morari, Skogestad 1986 (register: verified);
  [4] de Boer et al. 2005 (register: verified); [12] Efron and Tibshirani 1985 (the register still says
  "unverified"; his check is recorded only in the package; team adoption not recorded).
- Marked †, record checked by an AI agent on 2026-12-08 (`paper/references-verified.md`), a person must confirm:
  [1] Ziegler and Nichols 1942; [3] Rubinstein 1999; [5] Lucic et al. 2018; [6] Sivaprasad et al. 2020;
  [7] Choi et al. 2019 (preprint, said so in the text); [8] Simmons et al. 2011; [9] Nosek et al. 2018;
  [10] Cawley and Talbot 2010; [11] Efron 1979; [13] Shahriari et al. 2016; [14] Rasmussen and Williams 2006;
  [15] NIST FIPS 180-4.
- **Cut in this round:** Degrave et al. 2022 (Nature) with its sentence "Control of fusion plasmas is an active
  research area". `docs/TRD.md:398` allows that sentence only with a verified citation, and its register entry
  C-01 is "unverified". A person may restore it after verifying C-01. The list was renumbered; NIST is now [15].
- Cut earlier by helper `paper`: Skogestad 2003, Agarwal et al. 2021, Jones et al. 1998, Seo et al. 2024,
  Bergstra and Bengio 2012.

## Claims dropped or reworded for lack of a source

- This round: "uses no external registry" (no file says it); the plasma-control sentence (above); "not a derived
  value"; "tests" in the list of assistant use; "the science owner runs the tuning and the final test" (became
  "one designated team member").
- Earlier (helper `paper`): who introduced "expected improvement"; any fusion propulsion concept citation; the
  count of matched repeat runs; that the tests of the two exploratory branches pass.

## Not done, known limits, risks

- **In the result states the reference list starts at the foot of page 7** with only one reference before the
  page break (seen in `grid-better`). This is cosmetic. I left it, because forcing the list onto a new page
  would leave a larger gap in the pending state.
- In the pending and the `grid-better` PDF, equation (4) ends page 2 and its sentence goes on at the top of page 3.
- The maths uses the system fonts Cambria and Cambria Math, because the kit fonts have no Greek letters. The
  SVG files name the kit fonts but do not embed them; the HTML and the PDF do.
- In the result states Table 2 still shows the proposal's values; the text says the signed rules are the authority.
- Line numbers of the facts in the two exploratory working trees can move until those files are committed. Run
  the checker again then.
- The preview PDFs show the placeholders themselves (dotted underline). They are previews, not results.
- The `<!-- sources: P.. -->` comment lines pass into the built Markdown on purpose, for traceability. All are defined.

## For a person to confirm (science owner and team)

1. Every † reference (`paper/REFERENCES-TO-VERIFY.md`), or delete it with its sentence.
2. [12] Efron and Tibshirani: adopt the science owner's check, or update the register.
3. `AGENTS.md:43` (proposed) says to cite only IDs in `docs/citations.toml`. 11 of the 15 references are not
   in it. Add them, or accept the † approach.
4. The sentence "the title's 'AI-driven optimization' refers to …": `docs/TRD.md:396` allows it while marked
   planned, but `docs/ADR-004.md:8` (proposed) says it may come only after the evaluation. The science owner decides.
5. Table 2, Table 3 and `kit.apply_rule` against the signed rules (today a proposal of 2 December, not signed).
6. Authors, roles ([name], [role]), school and city, the repository link ([link TBD]).
7. The draft "Use of AI tools": which tools, whether tests were written with assistants, who runs the protected steps.
8. The wording of 3.2 and 3.4 against the code. The contribution line still waits for the science owner's yes.
9. Whether to restore the plasma-control sentence after C-01 is verified.

## How to rebuild

Run the commands above in that order: figures, then the five builds, then the prints under the lock, then the page
renders. For a real result, use the lead's `make_kit.ps1`, or `--state <path to RESULT.toml>` (add
`--accept-stated-outcome` only as the kit documents). Then print, count the pages, and run the checker and the scan:

```
C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B C:\Projects\FusionMind-presentation\v3\_tools\check_sources_v3.py C:\Projects\FusionMind-presentation\v3 C:\Projects\FusionMind C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07 C:\Projects\FusionMind-wt
C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B C:\Projects\FusionMind-presentation\v3\_tools\scan_words.py C:\Projects\FusionMind-presentation\v3\paper\FusionMind-paper.md
```

## Proposed commit and PR text

Not applicable. The paper lives in `C:\Projects\FusionMind-presentation\v3\`, which is not a git repository. If
the team later moves it into the repository (a `docs/paper-v2` branch), that is a separate change with its own
review. It touches no protected-period rule: no tuning or test run was started, and nothing was read from
`results/tier1-v1/test` or `tune`.

Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08. Independent review by: pending.

Human decisions: unchanged, pending human sign-off
