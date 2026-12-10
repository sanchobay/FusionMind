# Archive

Files kept for history. They no longer describe the current `main` and are not used by the
project code, the dashboard or the current WISPO kit. Each file keeps its original path under
`archive/` (for example `wispo-materials/v4/COMMITS.md` → `archive/wispo-materials/v4/COMMITS.md`),
so `git log --follow` shows its full history.

Moved on 2026-12-10 (branch `sanzhar/cleanup`):

| File | Why it is archived |
|---|---|
| `wispo-materials/v3/COMMITS.md`, `wispo-materials/v4/COMMITS.md` | Commit instructions for `feature/exploratory-tuners`, `feature/open-benchmark` and `feature/jury-mode`. All three are merged into `main` (PRs #8, #9, #11). The v3 kit's old `v3/_tools/final_check.ps1` still names `v3/COMMITS.md`; the v3 kit is retired (`wispo-materials/v4/PAPER-RETIRED.md`). |
| `wispo-materials/v4/DEV-STATUS.md` | Status of the uncommitted `feature/dev-analysis` worktree on 9 December. Merged into `main` (PR #12); the analysis itself is in `docs/dev-analysis/`. |
| `wispo-materials/v3/STATUS.md` | Status of the v3 kit on 8 December ("nothing committed", `main` at `6de9fde`); superseded by the v4 kit. |
| `wispo-materials/reports/MSG-SANZHAR-RU.md` | Draft message with tasks before the 9 December freeze; the deadline has passed and the requested branch `wispo/sanzhar-materials` is merged (PR #13). |
| `wispo-materials/v3/paper/` | The v3 paper, retired on 9 December (`wispo-materials/v4/PAPER-RETIRED.md`): 12 references were not checked by a person. The old v3 build scripts (`v3/_tools/make_kit.ps1`, `final_check.ps1`) still point at `v3/paper/`. |
| `wispo-materials/v3/_tools/briefs/`, `wispo-materials/v4/_tools/briefs/`, `wispo-materials/v4/poster-brief/` | Working briefs for agents and designers. The organizer documents inside `poster-brief/inputs/` were removed, not archived (see `wispo-materials/README.md`). |
