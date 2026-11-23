# Implementation Plan — milestones, tasks and acceptance gates
**Version:** 0.1 | **Start:** 23 Nov 2026 | **Target:** early Dec demonstration

## Phase 0 — Scope and reproducibility (23 Nov)
- [x] BRD, PRD, TRD initial drafts
- [x] Minimal code architecture
- [x] Local demo + deterministic tests in starter
- [ ] Confirm exact competition presentation and prototype criteria
- [ ] Create private GitHub repository, invite teammate

**Exit:** everyone can run demo and explain limitations.

## Phase 1 — Research framing (24–25 Nov)
- [ ] Select a specific **research question**, narrower than the project title
- [ ] Review high-quality published concept overviews
- [ ] Separate observed physics, assumed physics, and toy examples
- [ ] Write hypothesis and success metrics before experimenting

**Exit:** signed-off research brief; no misleading physical claims.

## Phase 2 — Controller experiments (26–29 Nov)
- [ ] Establish baseline behavior on a shared scenario suite
- [ ] Specify a genuinely distinct second controller (AI only if ML is actually used)
- [ ] Implement common evaluation method and reproducible test runs
- [ ] Record failures and limitations, not only best-case outcomes

**Exit:** two defined methods + fair metrics + tests, or honestly report one method.

## Phase 3 — Research evidence (30 Nov–3 Dec)
- [ ] Results tables, parameter sensitivity, limitations
- [ ] Independent teammate review
- [ ] Update PRD/TRD after approved scientific decisions

## Phase 4 — Jury presentation (4 Dec onward)
- [ ] Demo script (90 sec), presentation, backup screenshots
- [ ] 15 plausible jury questions and English oral rehearsals
- [ ] Offline dry run and a backup laptop / recording

## Working protocol
One feature = one Git branch = one PR. PR description must include purpose, model assumptions, test command, screenshots if UI changes. Never merge while tests fail.
