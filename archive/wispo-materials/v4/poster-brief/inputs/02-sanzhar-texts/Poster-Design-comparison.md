# FusionMind A0 poster: two concepts

Both concepts are portrait A0 (841 × 1189 mm), one page, with vector diagrams and embedded fonts. They share the same verified wording, taken from `FusionMind-WISPO-Final-2026-12-08/01-Jury-materials/Manuscript.md`, `Abstract.md` and `Poster-text.md`. Both follow the section order the organizers recommend (Guideline p. 14): an identity band, then Introduction, Method, Data and discussion, Conclusion, Recommendation and References.

| | A · Aerospace Laboratory | B · Scientific Editorial |
|---|---|---|
| Feel | A lab instrument panel at night: near-black field, engineering grid, a faint orbit sketch in the masthead | A Swiss scientific journal: white page, one cobalt plane, black line drawings |
| Type | Big Shoulders (display), Outfit (text), Geist Mono (labels and equations) | Helvetica Neue throughout; Times italic for mathematical variables |
| Colour | Cyan marks what is active and connected; orange marks disturbance, pending stages and "not evidence" | Cobalt marks the question and the evidence numbers; orange marks disturbance, pending status and "not evidence" |
| Structure | 12-column grid, full-width sections, one schematic plate for the model | Asymmetric grid: a 3-column index on the left holds the section names, a 9-column field holds the content |
| Focal point | The "FusionMind" wordmark, then the research question with the two fairness conditions in cyan | A monumental wordmark, then the cobalt question plane that bleeds off the right edge |
| Strongest for | Visual impact at the booth and the "engineering research lab" impression (criterion 4) | Reading speed and reading order from 1–2 m; looks like printed science (criteria 2 and 5) |
| Risks | A dark page uses a lot of ink. Ask for a proof print, because dark fields can band or shift on some printers | A quieter first impression in a hall of colourful posters |

## How each concept serves the five judging criteria (Guideline p. 16)

1. **Scientific originality.** The contribution statement sits directly under the title. The question names the two fairness conditions, the same budget and unseen cases.
2. **Scientific methodology.** It covers the model equation and variables, the feedback loop, both searches drawn on the same bounds with the same number of evaluations, the list of conditions held identical, the IAE score, the paired primary contrast, failure handling and the five-step workflow. The workflow marks the current position before step 1.
3. **Research impact and relevance.** The poster lists the possible applications in teaching and method screening as "remain to be evaluated". It lists the limitations and future work explicitly.
4. **Poster design and visual communication.** Large diagrams and one clear reading path per concept. Body text is 25 pt, figure text is at least 16 pt, and headings are 46–66 pt. Every text colour pair passes WCAG AA, most above 7:1.
5. **Clarity and interaction with judges.** An "At the booth, ask us" panel offers four conversation starters drawn from the Q&A and the offline demo, plus a reserved QR area.

## Scientific accuracy rules applied

- No comparative result, ranking or "outperform" wording. The held-out experiment is "pending" everywhere, in the team's unified status line: Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending.
- The search illustration carries the label "schematic, two gains shown, not data". It shows the principle of each search, never an outcome.
- The legacy trace is the team's existing image, with the same crop as the verified package. It carries the label "Legacy demo · illustrative · not evidence".
- The file check is described as rejecting a one-newline change relative to a trusted SHA-256 manifest. Neither poster claims general tamper protection, and both state that someone with the files or seeds could bypass the safeguards.
- Engineering numbers appear only as the manuscript states them:
  - 331 tests passed at revision 6de9fde (7 December record)
  - all 42 legacy golden cases matched
  - 3 synthetic run pairs from 2 test fixtures
  - one same-host rebuild
  - one newline detected
- A word scan of both PDFs found none of the terms ADR-003/004 forbid. "AI", "Intelligent" and "Optimization" appear only in the registered title and subtitle, next to the status line. References [1] and [2] match `docs/citations.toml` and their DOIs.

## Design skills used

- **Discovered:**
  - canvas-design (Anthropic, installed at user level earlier today after approval)
  - frontend-design (official plugin)
  - ui-ux-pro-max
  - impeccable
  - dataviz
  - artifact-diagramming
  - document-skills:pdf
- **Not available as installed skills:** graphic-design, typography, visual-design, infographic-design, scientific-poster-design and SVG-illustration skills. The skills above cover their ground, so nothing new was installed.
- **How each was applied:**
  - canvas-design: craft discipline and the bundled OFL fonts.
  - frontend-design: the anti-template checks. No cream, serif and terracotta default; no single acid accent; no decorative numbering except the genuinely ordered workflow steps.
  - ui-ux-pro-max: the typography search, which pointed to a Swiss single-family system for B.

## Files

```
FusionMind-Poster-Designs/
  A-Aerospace-Laboratory/
    FusionMind-A0-Concept-A.pdf                print file
    FusionMind-A0-Concept-A-preview-150dpi.png 4967 × 7021 px
    source/FusionMind-A0-Concept-A.html        editable source (text, CSS, SVG diagrams)
    source/FusionMind-A0-Concept-A-vector.svg  vector export for Illustrator, Inkscape or Affinity
    source/fonts/                              OFL fonts with licence files
    source/assets/legacy-disturbance.png       copy of the team's figure
  B-Scientific-Editorial/                      same layout; uses the macOS system font Helvetica Neue
  Design-comparison.md
  Unconfirmed-team-details-checklist.md
```

## Editing and re-printing

Edit the text in the `.html` file. Placeholders are the bracketed amber or brown strings. Then print it again with headless Chrome:

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer \
  --allow-file-access-from-files --virtual-time-budget=5000 \
  --print-to-pdf=FusionMind-A0-Concept-A.pdf "file://$PWD/source/FusionMind-A0-Concept-A.html"
```

The SVG exports are for designers who prefer a vector editor. Their text is converted to glyph outlines, so make wording changes in the HTML.

## Known limitations

- The legacy figure is the existing 1440-pixel raster. At its printed width it is about 85–110 dpi, which is acceptable at viewing distance but soft up close. A sharper copy must come from the team's own export of the legacy demo. It was not redrawn here, so as not to fabricate a curve.
- Concept B needs Helvetica Neue, which ships with macOS. On another system the source falls back to Arial. The PDF already embeds the fonts, so the print file is unaffected.
- The files have no bleed or crop marks. Ask the print shop whether it wants 3–5 mm of bleed. Concept A's dark background would then need extending.
