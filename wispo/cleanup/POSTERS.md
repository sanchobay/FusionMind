# Posters in the repository (inventory, 2026-12-10)

Nothing was deleted or changed. Dates: "PDF created" is the `/CreationDate` inside the PDF; "committed"
is the last commit of the file on `main` (Asia/Almaty, +05:00). SHA-256 of the working-tree file.

## Two files are each called "final"

| # | Path | Called final in | PDF created | Committed | Size | SHA-256 |
|---|---|---|---|---|---|---|
| 1 | `wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf` | `wispo-materials/sanzhar/README.md:29-30` ("The final poster is …"); listed in `jury-set/CONTENTS.txt` and `jury-set/SHA256SUMS` | 2026-12-08 22:29:30 | 2026-12-09 13:40 (PR #13) | 1,197,017 B | `b5679271ba3d59a563598e5fc855c5c0030b7134caa048d2960c9d7bcf0db5d9` |
| 2 | `wispo-materials/v4/poster/FusionMind-WISPO2026-poster-A0.pdf` | `wispo-materials/README.md` ("the final A0 poster"); choice of sketch C in `v4/poster/CHOICE.md` | 2026-12-08 19:39:12 | 2026-12-09 12:24 (PR #10) | 256,490 B | `ab74fd31ed8871735655e0282e9b8c69d9219a86df7ab3e71cb955f69dc7e768` |
| 2a | `wispo-materials/v4/poster/FusionMind-WISPO2026-poster-A0-150dpi.png` (raster of #2) | same as #2 | — | 2026-12-09 12:24 | 2,906,011 B | `48694176dd793cadac4fc16c97959d4f65c544ca1a3bfb9e6c3ed779106667db` |

Copies on other branches: the same blobs (identical Git object IDs) of #1, #2 and #2a are on
`wispo/judge-task` and `wispo/sanzhar-materials`; #2 and #2a are also on `wispo/materials`. No other
branch checked (`docs/wispo-publication`) holds a poster PDF. `feature/judge-mode` was not inspected
(it belongs to the other session).

## Earlier versions and sources (history, not final)

| Path | What it is | PDF created | Committed on `main` |
|---|---|---|---|
| `archive/wispo-materials/v4/poster-brief/inputs/01-elzhan-3-pdfs/01-Sanzhar-poster-concept-A-dark.pdf` | Sanzhar's concept A (dark) | 2026-12-08 13:57:41 | 2026-12-09 00:01 (moved to `archive/` on 2026-12-10) |
| `archive/wispo-materials/v4/poster-brief/inputs/01-elzhan-3-pdfs/02-Sanzhar-poster-concept-B-journal.pdf` | Sanzhar's concept B (journal) | 2026-12-08 13:57:52 | 2026-12-09 00:01 |
| `archive/wispo-materials/v4/poster-brief/inputs/04-poster-reference/Sanzhar-poster-A0-baseline.pdf` | Sanzhar's A0 baseline | 2026-12-08 15:33:12 | 2026-12-09 00:01 |
| `archive/wispo-materials/v4/poster-brief/inputs/04-poster-reference/Sanzhar-poster-A0-redesign.pdf` | Sanzhar's A0 redesign | 2026-12-08 13:44:16 | 2026-12-09 00:01 |
| `archive/wispo-materials/v4/poster-brief/inputs/04-poster-reference/all-4-sanzhar-posters.png`, `posterview-A.png`, `posterview-B.png`, `concept-A-source/*`, `concept-B-source/*` | previews and sources of the concepts above | — | 2026-12-09 00:01 |
| `wispo-materials/sanzhar/editorial-sources/Poster-Concept-A/source/FusionMind-A0-Concept-A.html` | HTML source of concept A | — | 2026-12-09 13:40 |
| `wispo-materials/v4/poster/thumbs/sketch-{a,b,c}.png`, `v4/poster/src/sketch-{a,b,c}.html` | three sketches; C was chosen for #2 | — | 2026-12-09 00:01 |
| `wispo-materials/v4/poster/src/poster.html` | HTML source of #2 | — | 2026-12-09 12:24 |

Decision needed: which of #1 and #2 is the poster the team keeps as final (see `wispo/cleanup/REPORT.md`).
