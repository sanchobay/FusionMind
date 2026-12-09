# WISPO 2026: final set and editorial sources

Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending.

This folder is not project code. It changes nothing in `src/`, `configs/`, `dashboard/`, `protocol/` or `results/`.

## jury-set/

The exact files of the final set, byte for byte. Verify: `cd jury-set && shasum -a 256 -c SHA256SUMS`.

| File | SHA-256, first 12 |
|---|---|
| `01-Poster-A0/FusionMind-A0-Poster.pdf` (A0 portrait) | `b5679271ba3d` |
| `02-Manuscript/FusionMind-Manuscript.pdf` (5 × A4) | `751b7a973f8b` |
| `03-Abstract/FusionMind-Abstract-250-words.pdf` | `c604e73f5255` |
| `04-Offline-demo/Open-offline-demo.html` | `5a6814a6e032` |
| `04-Offline-demo/Demo-fallback.pdf` | `99163def26f4` |
| `04-Offline-demo/Recorded-fallback.mp4` (90 s, silent) | `14bc834803a3` |

## editorial-sources/

HTML sources of the poster, manuscript and abstract, with the images and fonts they load through
`../../_shared-assets/`. The fonts are under the SIL Open Font License; each licence text sits next to its
font. Verify: `cd editorial-sources && shasum -a 256 -c SHA256SUMS`.

## Notes

- Some fonts and images here have the same bytes as files under `../v4/`. Git stores identical content once;
  this folder stays self-contained.
- Poster versions under `../v4/poster-brief/inputs/` are history. The final poster is
  `jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf`.
- `.gitattributes` turns off line-ending conversion in this folder so that the checksums hold on every
  operating system.
- Team-only records (approvals, forms, checklists, rehearsal notes, candidate decks, engineering patches) are
  kept outside the repository.

Organizer logo assets are excluded from this repository. Rebuilding the poster may require separately authorized copies of those assets.
