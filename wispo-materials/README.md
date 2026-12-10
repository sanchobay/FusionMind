# WISPO 2026 materials: FusionMind (Team KAZ-WISPO-2026-0001)

This folder holds the team's presentation materials. It is not project code and changes nothing in `src/`, `dashboard/` or `results/`.

- `v3/`: the presentation kit finished on 2026-12-08 (slides, handout, speech, jury Q&A, demo videos, result slots, reports, build scripts in `_tools/`).
- `v4/`: the **final v4 kit of 2026-12-09** (the first commit on this branch held a work-in-progress snapshot of the night of 2026-12-08; this folder now replaces it):
  - `slides/`: 11 slides, `FusionMind-WISPO-v4.pdf`, `.pptx` and `png/`;
  - `handout/`: the A4 handout (`Handout-A4.pdf`, `.png`, `Handout-text.md`);
  - `poster/`: the final A0 poster (`FusionMind-WISPO2026-poster-A0.pdf` and `-150dpi.png`), `CHOICE.md` (why sketch C was chosen), `STATUS-poster.md`, the sketches in `thumbs/`, checks in `checks/`, and the build scripts in `src/` (`make_poster.py`, `poster_final.py`, `render.py`, `build.py`);
  - `qr/`: the QR code for the site (`fusionmind-qr.png`, `.svg`);
  - `qr-site/`: source of the QR site (https://fusionmind-wispo.vercel.app): `index.html`, fonts, media and the handout PDF;
  - `speech/`, `qa/`, `drill/`, `demo/`: speeches, jury Q&A, rehearsal drills and fallback demo videos of the jury-mode dashboard;
  - `dashboard-for-sanzhar/`: `RUN.md` and `REHEARSAL.md` for running the jury-mode dashboard on a Mac (the jury mode is merged into `main`, PR #11);
  - `reports/`: progress log, critique, dashboard and dev-analysis reports;
  - `_tools/`: build scripts and templates;
  - `STATUS.md`: status of the v4 kit and open questions for the team (with a 10 December update at the top).
- `reports/`: review documents written for Sanzhar:
  - `FULL-CHECK-RU.md`: full check of the project (2026-12-09, about 00:10 Almaty);
  - `SYNC-REPORT-RU.md`: review of Sanzhar's package of 2026-12-08;
  - `PROMPT-CLAUDE-TIER1-RUN.md` and `SUMMARY-RU.md`: prompt for the tier-1 run (the real run is done by Sanzhar himself) and its summary.

Archived on 2026-12-10 (moved to `archive/` at the repository root, history kept; see `archive/README.md`): `v3/COMMITS.md`, `v3/STATUS.md`, `v4/COMMITS.md`, `v4/DEV-STATUS.md`, `reports/MSG-SANZHAR-RU.md`, the retired v3 paper `v3/paper/` (references not verified by a person), and the working briefs `v3/_tools/briefs/`, `v4/_tools/briefs/` and `v4/poster-brief/`.

Removed on 2026-12-10 because they belong to the WISPO organizers, not to the team: the organizer regulations and booth layout PDF, the WISPO 2026 Final Round Guideline PDF with two page images, and the WISPO event and organizer logo files (`v4/poster/src/assets/`). Rendered PDFs and images were not changed; the v4 poster builds with empty logo slots by default (`poster_final.py`, `LOGOS_FROM_PACKAGE = False`).

Left out on purpose:

- `v3/_tools/build/` and `v4/_tools/build/`: intermediate build output. It can be rebuilt with the scripts in `_tools/`, and it contains a copy of the repository and made-up demo runs, so it is not stored here.
- From `v4/`: `poster/.claude/skills` (third-party skill packs), `poster-brief/poster-v4.zip`, and the `.vercel` folder of `qr-site/`.
- Sanzhar's own package archives.

`ruff.toml` keeps the presentation helper scripts in this folder out of the repository's ruff lint and format checks. The root `pyproject.toml` and the project code are unchanged.
