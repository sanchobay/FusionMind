# Brief: the paper, 5 to 8 pages (agent name: `paper`)

You expand the science owner's 2-page manuscript into a 5 to 8 page paper for the WISPO 2026 final:
source with result slots, figures, a small build script, PDF. You build on his manuscript and on the
review that was already written; you do not start from zero.

First read `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` fully. It is binding
(where it says "your worktree", read "the files listed below").

## Where you may write (nothing else)

- `C:\Projects\FusionMind-presentation\v3\_tools\templates\Paper.md` (the source: a template with result slots)
- `C:\Projects\FusionMind-presentation\v3\_tools\build_paper.py`, `print_paper.py`, `make_paper_figures.py`
- `C:\Projects\FusionMind-presentation\v3\paper\` (outputs: `FusionMind-paper.md`, `.html`, `.pdf`,
  `figures\*.svg`, `REFERENCES-TO-VERIFY.md`, page previews in `preview\`)
- `C:\Projects\FusionMind-presentation\v3\reports\paper.md` and `paper-sources.md`
- scratch: `C:\Projects\FusionMind-presentation\v3\_tools\build\paper\`

Read-only for you: everything else, including `v3\paper\references-verified.md` (another agent writes it),
the package, the repositories and their worktrees. No git writes. No installs. No runs of protected
operations. You may run the exploratory illustration command only if the other agent's output folder is
missing AND its report says the command works (see "Figures").

## Read first, in this order

1. `C:\Projects\FusionMind-presentation\v3\REFRAME.md` (the new main line and what each word rests on).
2. `C:\Projects\FusionMind-presentation\v3\_tools\kit.py` (docstring: template language and placeholders;
   `OUTCOME_SENTENCES`, `UNCLEAR_REASONS`, `apply_rule`: the outcome rule).
3. The base: `C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07\01-Jury-materials\Manuscript.md`
   (918 words, 6 sections, two verified references) and `Abstract.md`.
4. The review of that manuscript with ready-made fixes:
   `C:\Projects\FusionMind-prompts\review\FIXES-FOR-SANZHAR.md`, section 2 (2.1 to 2.9: title block, an
   introduction text, references instead of codes, definitions, three figures and two tables, author
   contributions, use of AI tools) and section 1.1, 1.2 (status line, plain words for internal codes);
   `C:\Projects\FusionMind-prompts\review\REVIEW-SANZHAR-RESULT.md` (what the review found).
5. The repository at `origin/main` through the worktree `C:\Projects\FusionMind-wt\feature\open-benchmark`
   (read-only): `docs\TRD.md` (sections 3, 6, 7, 9), `docs\ADR-003.md`, `ADR-004.md`, `ADR-006.md`,
   `ADR-007.md`, `ADR-008.md` (statistics), `ADR-011.md` (provenance), `docs\citations.toml` (the register
   of sources: which IDs are verified by a human), `docs\TEST_PLAN.md`, `src\fusionmind\tuning\*.py`,
   `src\fusionmind\plants\surrogate.py`, `configs\suites\tier1-v1.toml`, `configs\controllers\tier1.toml`.
   Never open `results\tier1-v1\test` or `tune`.
6. Package files for facts: `03-Team-review\Engineering-evidence.md`,
   `05-G2-team-only\Recovered-approval-and-C20-attestation.txt` (lines 21 to 32: the outcome rule, a
   PROPOSAL of 2 December 2026, not signed; planned numbers), `04-Dashboard-handoff\Integration.md`.
7. `C:\Projects\FusionMind-presentation\SOURCES.md` and `v3\SOURCES-v2.md` (facts F.., N.. with file and line).
8. The exploratory work (two branches, not merged, written today by other agents; read their reports when
   they exist: `v3\reports\explore.md`, `v3\reports\openbench.md`; code in
   `C:\Projects\FusionMind-wt\feature\exploratory-tuners\src\fusionmind_exploratory\` and
   `C:\Projects\FusionMind-wt\feature\open-benchmark\src\fusionmind_openbench\`).
9. References: `C:\Projects\FusionMind-presentation\v3\paper\references-verified.md` (being written now by
   another agent that checks each candidate on the web). If it is not there yet, write the other sections
   first and check again. If it never appears, use only the three sources the science owner verified
   himself (the two in his manuscript and Efron and Tibshirani 1985, named in the package file of item 6)
   and say so in your report.

## What the paper says (do not drift from this)

- The registered title is the name of the project. The paper's own descriptive line is the contribution
  line of `REFRAME.md`. The title block has: the registered title; the subtitle "A reduced-order,
  fusion-propulsion-inspired control and optimization study."; the contribution line; the status line
  (pending: "Research prototype · no fusion or plasma simulation · controller tuners implemented ·
  experiments pending"; with a result: "Research prototype · no fusion or plasma simulation · controller
  tuners implemented and evaluated on unseen cases"); authors "Sanzhar Kuralbay, Yelzhan Turatbek, [name],
  [name]"; "[school, city], Kazakhstan"; "WISPO 2026 · team KAZ-WISPO-2026-0001".
- Contribution: a test bench and a procedure for a fair, checkable comparison of two ways to tune the same
  PID controller (a plain grid search and cross-entropy search) on a one-equation, dimensionless model.
  Four unfair ways to win a tuning comparison and the bench's answer to each: more tries (equal budget,
  enforced in code), a test seen before (separate unseen cases, used once; a procedure with an audit trail,
  not a lock), the best of many runs (one registered final run, every attempt logged), an edited result
  file (fingerprints and a recomputation check).
- Honest scope: no plasma, reactor, nozzle or engine is simulated; one equation, dimensionless; exact repeats
  are shown on one computer only; the safeguards are procedural and do not prevent deliberate manual access
  (`docs/TRD.md` lines 370 to 373). No performance claim about any device.
- State of the result. The final comparison has NOT been run today. The science owner may run it tonight.
  So the paper is a template with five states: `pending` and four outcomes. In the pending state it reports
  no comparison and names no winner; the rules are "written, not signed". Planned numbers (cases, tries,
  bootstrap replicates) may be stated in the paper as PLANNED design values with their source line; mark
  them "planned".
- Exploratory section, clearly separated (its own numbered section near the end, with a framed note at its
  top): the plug-in interface for other search methods; an exploratory third search (Bayesian optimization
  with a Gaussian-process model and an expected-improvement rule, numpy only); an exploratory harder model
  (second order plus delay). Every figure and number there carries the label
  `exploratory · dev split · not evidence`. No statement about which search is better. Say plainly that this
  code is on branches not yet merged and not yet reviewed by a human.

## Sections (5 to 8 A4 pages in total)

Title block · Abstract (150 to 200 words, with result slot) · 1 Introduction (the problem: a tuning claim is
easy to make look good; what we contribute; what we do not claim) · 2 Related work (PID tuning rules;
derivative-free search and the cross-entropy method; fair comparison of tuners and equal budgets;
pre-specifying analyses and reproducibility; bootstrap intervals; Bayesian optimization, only as background
for the exploratory section; one sentence that control of fusion plasmas is an active research area ONLY if
a verified reference supports it) · 3 Method (model, controller, the two searches, equal budget, the score,
the order of work, the file check; figure of the loop, figure of the order of steps, table of the four unfair
ways and the answers) · 4 Experimental setup (cases and splits in plain words, planned numbers, statistics:
paired differences, lower median, family-stratified paired bootstrap, failures, the outcome rule as a small
table, the margin) · 5 Results (result slot: see below; plus what already works today: the number of
automated tests, the file check, the repeat check, each with its source) · 6 Limitations · 7 Exploratory
extensions (separated) · 8 Conclusion (with slot) · Author contributions (placeholders where unknown: do not
invent who did what beyond the roles in `C:\Projects\FusionMind-presentation\v3\_tools\deck_v1_lib.py`
lines 35 to 40) · Use of AI tools (honest: AI coding assistants were used under human direction for code,
tests, review and these materials; the science owner runs the protected experiments by hand; state it as a
draft for the team to confirm, do not invent details) · References.

## Result slots

Use the template language of `kit.py` (whole-line HTML-comment markers `<!-- if: pending -->`,
`<!-- if: result -->`, `<!-- if: ce-better -->`, `grid-better`, `no-difference`, `unclear`, `<!-- end -->`)
and these placeholders exactly: `[n cases]` `[IAE diff]` `[CI low]` `[CI high]` `[failures C]`
`[failures B]` `[only C failed]` `[only B failed]` `[both failed]` `[date of test]` `[run id]` `[margin]`
`[failure cap]` `[unclear reason]`. C is cross-entropy search, B is the grid search; the difference is
cross-entropy minus grid, below zero favours cross-entropy. The outcome sentences are fixed (use them word
for word, from `kit.OUTCOME_SENTENCES`). Slots are needed in: the status line, the abstract, section 5
(a result table and one paragraph per outcome), limitations (one sentence), conclusion. Never write a real
or invented result number. In the pending state the result table shows the planned design and the words
"not run".

## Wording rules for a public paper

- No internal codes in the text (AGENT-RULES section 5): say "grid search", "cross-entropy search", "the
  test rules", "practice cases", "unseen cases", "tuning cases". File paths and command names may appear
  only in a short "Reproducibility" note and in the terms table below.
- The project's rule: every use of "AI", "intelligent" or "optimization" in materials must point to a
  module, a test and a run, or be marked "planned" (`docs/TRD.md` line 401). So: "AI" appears only inside
  the registered title and in the one allowed sentence ("In this project, the title's 'AI-driven
  optimization' refers to derivative-free optimization-based controller tuning."), followed in the pending
  state by the words that its evaluation is planned. Add a small table "Terms and where they point": for
  cross-entropy search and grid search the module, the test file and the run (pending: "planned"; result:
  `[run id]`); for the exploratory Bayesian search its module and test file and "exploratory".
  Banned words may appear only inside the title of a cited work.
- Banned: "validated", "realistic", "flight-ready", "breakthrough", "first", "novel", "state of the art",
  "tamper-proof", "guarantee", "proves". Calm, plain, adult English; short sentences; define every term at
  first use; a non-specialist juror must follow the abstract and the introduction.

## References (the strictest rule)

Only real works. Cite a work only if it is marked VERIFIED in `references-verified.md` with a DOI or a
publisher or arXiv page, or it is one of the three the science owner verified. Use the bibliographic data
exactly as given there. If you want a claim that has no verified source, drop the claim. The repository
rule (AGENTS.md rule 7) is that sources proposed by an AI stay "unverified" until a human checks them:
so write `paper\REFERENCES-TO-VERIFY.md` (one row per reference: full citation, DOI or URL, what the paper
uses it for, "checked on the web by an AI agent on 2026-12-08; a human must confirm before submission"),
and print a short note under the reference list in the paper: "References marked † were located and checked
online by an AI assistant; the authors confirm each before submission." Mark those with †. The three the
science owner verified carry no mark.

## Figures (5 or 6, vector, drawn by you as SVG; no matplotlib, no installs)

1. The feedback loop (controller, limit and delay, model, disturbance, noise). 2. The two searches with the
same budget (schematic, labelled "schematic · not data"). 3. The order of work with the four unfair ways and
where each is answered. 4. How the outcome rule reads the interval against the margin (schematic number
line with the four outcomes; no data). 5 and 6, in the exploratory section only, from the other agent's CSV
files in `C:\Projects\FusionMind-presentation\v3\_tools\build\explore\illustration\` (if the folder is not
there yet, write `make_paper_figures.py` so that it draws them when the files exist and draws a framed
"figure pending" box when they do not; the lead runs it again later): the response of the harder model and
of the one-equation model to the same practice inputs under one fixed controller; the search trace of the
exploratory search (one method only, never two methods on one chart). Each of these two carries the label
`exploratory · dev split · not evidence` inside the picture. Fonts: Barlow and Martian Mono from
`C:\Projects\FusionMind-presentation\v3\slides\fonts` (embed them in the HTML as base64 `@font-face`, as
`v3\_tools\make_handout.py` does). Style: calm, ink on white, one accent colour at most; the kit's colours
are in `v3\_tools\deck_v1_lib.py` lines 57 to 71. Every figure has a caption and is cited in the text.

## Build (one command for the lead)

- `build_paper.py --template <Paper.md> --state <pending | preview:<outcome> | path to RESULT.toml>
  --out-dir <folder> --fonts <font folder> --figures <folder>` renders the template with `kit.render`
  (import `kit` from the same folder), converts the Markdown to one self-contained HTML file (write a small
  converter with the standard library: headings, paragraphs, lists, tables, images, emphasis, code,
  footnote-style reference numbers) with print CSS for A4 (two columns are not needed; 10.5 to 11 pt serif
  or the kit's sans for body, page numbers, a running footer with the status line), and writes
  `FusionMind-paper.md` (the rendered source) and `FusionMind-paper.html` to the out folder. It runs with
  `C:\Projects\FusionMind-presentation\scratch\venv\Scripts\python.exe -B` (Python 3.11, standard library).
- `print_paper.py <html> <pdf>` prints to A4 PDF with headless Chromium through Playwright; it runs with
  `C:\Projects\fm-tools\venv\Scripts\python.exe -I -B` (see `v3\_tools\print_handout.py` for a working
  example: block every request that is not `file:` or `data:`). A browser is a heavy job: take the lock
  (`-Owner paper`) only for the seconds it runs.
- PDF pages to PNG for looking at them:
  `powershell -NoProfile -ExecutionPolicy Bypass -File C:\Projects\FusionMind-presentation\v3\_tools\render_pdf.ps1 -Pdf <pdf> -OutDir <folder> -Width 1400`
  LOOK at every page with the Read tool: no clipped table, no orphaned heading, figures readable, 5 to 8 pages.
- Build and check at least: `pending`, `preview:ce-better`, `preview:unclear`. Leave the pending build in
  `v3\paper\` and its page previews in `v3\paper\preview\`.

## Sources file

Every number and factual claim in the paper traces to a file and a line. Write `reports\paper-sources.md`
with one block per fact, in exactly this form (the lead's script checks the quotes):

```
### P01 · short name of the fact
Used in: section
- `main: docs/TRD.md:372` — “words copied from that line”
- `package: 03-Team-review/Engineering-evidence.md:12` — “words copied from that line”
```

Labels: `main` (the repository at `origin/main`, read through the open-benchmark worktree), `package`,
`kit` (`C:\Projects\FusionMind-presentation`), `v3` (`C:\Projects\FusionMind-presentation\v3`), `explore`
(`C:\Projects\FusionMind-wt\feature\exploratory-tuners`), `openbench`
(`C:\Projects\FusionMind-wt\feature\open-benchmark`). Quoted words must be an exact substring of that line.

## Report

`reports\paper.md`: pages and word count per state you built, the figure list, the reference list with
status, every place where you could not source a claim and dropped it, what the science owner must confirm
(list), how to rebuild. End with "Human decisions: unchanged, pending human sign-off".
Order of work if time runs short: source text with slots → build script and PDF → figures 1 to 4 →
exploratory figures → polish. A complete, honest 5-page paper beats an unfinished 8-page one.
