# Task breakdown (planning-and-task-breakdown)

The skill's default location is `tasks/`; the brief allows writing only inside `variants/`, so the plan lives here. Design decisions are in `PLANS.md`.

## Phase 1: foundation
- [x] T1 Read inputs (brief, constraints, references and shots, manager sketches, UI rules, decisions, tokens). Done when: PLANS.md cites them.
- [x] T2 Design plans for four directions with the AI-default review (PLANS.md). Done when: each direction has palette, type, layout, principles, revisions; the four hard questions are answered.
- [x] T3 Fonts: fetch OFL fonts per direction into `<id>/fonts/` with licence files. Verify: licence file next to every woff2.
- [x] T4 Shared engine `_shared/engine.js` (plant, theme, routing, chart and loop helpers, hold, scramble). Verify: a test page runs with no console errors.
- [x] T5 Tooling: `_tools/build.py`, `_tools/shoot.py`, `_tools/check.py`. Verify: build is idempotent; check reports every acceptance item.

### Checkpoint 1
- [x] Build + check run end to end on one direction.

## Phase 2: directions (one vertical slice each: both screens, both themes, five widths)
- [x] T6 A Figure 1. Verify: check.py passes; 20 screenshots reviewed by eye.
- [x] T7 B Bench instrument. Same verification.
- [x] T8 C Workbench. Same verification.
- [x] T9 D Ticket (hold, scramble, ticket, stamp; reduced motion = click). Same verification plus a reduced-motion run.

### Checkpoint 2
- [x] All four pass check.py; thumbnails tell the four apart.

## Phase 3: review and documents
- [x] T10 Impeccable: detector on each page; critique (Assessment A and B in isolated sub-agents) and audit per direction. Fix round once.
- [x] T11 Moodboards (`MOODBOARD.md` + `moodboard.png`), compare pairs (`compare/`), `REVIEW.md` per direction.
- [x] T12 `COMPARISON.png`, `README.md` (Russian, one line per direction).

### Checkpoint 3 (done)
- [x] STATUS.md first line `DONE`; `git status` shows changes only under `dashboard/design/variants/`.

## Phase 4: round 2 (independent review and fix)
- [x] T13 Re-shoot all four from the round-1 build; run a stricter `check.py` on it and keep the result as `<id>/checks-r1.json`. Done when: every defect has a measured "found" value.
- [x] T14 Checker: slider thumbs measured from painted pixels, text blocks at most 2 lines at every width, MOCK on every number in every state, one window per screen, empty bands, theme control, banner of three parts. Verify: the round-1 build fails where the manager saw defects.
- [x] T15 Fix A, B, C and D (one window per screen, Light/Dark control, status wording, 44 px handles; per-direction fixes in `PLANS.md` section 9). Verify: `check.py` all pass; shots reviewed by eye at five widths, both themes.
- [x] T16 Detector on all four (CLI and rendered); `COMPARISON.png`, moodboards and compare pairs rebuilt.
- [x] T17 `<id>/REVIEW-R2.md` ×4, `README.md`, `PLANS.md` section 9, STATUS.md.

### Checkpoint 4
- [x] Every `REVIEW-R2.md` table is all pass; `git status` shows changes only under `dashboard/design/variants/`.

## Risks
| Risk | Impact | Mitigation |
|---|---|---|
| Two directions look alike in thumbnails | High | Distinct silhouettes and colour fields fixed in PLANS.md; COMPARISON.png checked by eye |
| Copy grows | Medium | Copy deck in PLANS.md section 1; line-count check |
| Low RAM | Medium | One headless browser at a time; close after each batch; no dev servers |
| Hold-to-run accessibility | Medium | Keyboard runs at once; reduced motion is a click |
