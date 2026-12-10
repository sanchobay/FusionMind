# sanzhar/cleanup ↔ feature/judge-mode: merge conflicts

Checked 2026-12-10 without merging. `feature/judge-mode` was fetched read-only at `33814a6`
("wispo/judge: final report"); `sanzhar/cleanup` at the commit that adds this file. Both branches start
from `main` = `a5df440`. Method: `git diff --name-only a5df440 <branch>` for both sides, then
`git merge-tree --write-tree` (an in-memory merge: it writes no branch, ref or working-tree file).

**Re-checked** against the newer judge-mode head `a931cfd` (3 more commits: `.streamlit/config.toml`, the lab
in `dashboard/`, `src/fusionmind_judge/cheats.py`, `wispo/judge/`). They do not touch `README.md` or `TEAM.toml`
and do not overlap with cleanup. The result below is unchanged: 2 conflicting files, the other judge-mode files
merge cleanly.

## Result

| File | Conflict | Why |
|---|---|---|
| `wispo-materials/v4/_tools/TEAM.toml` | **yes**, 1 hunk | both edit Yelzhan's `role` line |
| `README.md` | **yes**, 3 hunks | judge-mode restructures the README for the jury; cleanup edits the status section |

No other file is changed on both sides. The other judge-mode files (34 at `33814a6`, plus `.streamlit/config.toml` at `a931cfd`: `LICENSE`, `src/fusionmind_judge/`,
`dashboard/` lab, `tests/test_judge_*`, `docs/IMPACT.md`, `wispo/judge/`, `build_site.py`, `qr-site/index.html`)
and the cleanup moves to `archive/`, the removed organizer files and the untracked `.claude/` and `.agents/`
merge without conflict. No judge-mode file links to a path that cleanup moved or removed; `wispo/judge/PROGRESS.md:9`
and `wispo/judge/REPORT.md:37` only mention `.claude/settings.json` in prose.

Either order works: the conflicts are the same whichever branch is merged into `main` first.

## How to resolve

### 1. `wispo-materials/v4/_tools/TEAM.toml`

```
<<<<<<< sanzhar/cleanup
role = "product, dashboard, design (with Claude Code)"
=======
role = "product, dashboard, design"
>>>>>>> feature/judge-mode
```

Recommended: keep the **cleanup** line. It is the wording Sanzhar gave on 2026-12-10. The rest of
cleanup's TEAM.toml changes (Sanzhar's role, Akhmad's placeholder, `ai_tools`, comments) merge
automatically. If Yelzhan prefers to keep the role short because Claude Code already appears in
`ai_tools`, keep the judge-mode line instead; nothing else depends on this choice.

### 2. `README.md`

Recommended: take **judge-mode's README as the base** (it adds "In one minute", the "Open" table, "Run the
dashboard", "Reproduce the checks", "Team and contributions", "Use of AI tools", "License"). Then re-apply
cleanup's points as follows:

| Hunk | cleanup side | judge-mode side | Resolution |
|---|---|---|---|
| A (status heading) | `## Project status on 10 December 2026` + "Gate status is unchanged since the latest RESEARCH_LOG entry (8 December)." | "In one minute" section, "Open" table, `## Project status` | Keep judge-mode's block. Add cleanup's sentence right under `## Project status`. |
| B (status table) | "None yet." row, `Current app` row, `Dashboard` row (merged 9 Dec, PRs #15/#11, never runs tune/test, runs labelled illustrative), `Sibling packages` row | "not been published" results row, `Dashboard` row (jury view pages), `Legacy app` row | Keep judge-mode's rows. Merge the two Dashboard rows into one (text below). Add cleanup's `Sibling packages` row (judge-mode's "Open" table does not list `src/fusionmind_devanalysis`). |
| C (checks sentence) | "Run the test suite, which includes the four legacy tests …" | dashboard start paragraph | Keep judge-mode's text. Its "Reproduce the checks" section replaces cleanup's sentence, so drop it. |

Merged Dashboard row:

```
| Dashboard (`dashboard/`) | M6 dashboard with a jury view (the default): Overview, Break the controller, Try to cheat. Merged on 9 December (PRs #15 and #11). It never runs protected (tune/test) work; its runs are labelled illustrative and not evidence (`dashboard/README.md`). |
```

Suggested wording fix in judge-mode's "Experimental results" row and in "In one minute": "The final protected run
has not been published" can be read as "a run exists but is unpublished". No run was made
(`wispo/final-run/RESULT.md` on `sanzhar/final-run`). Clearer: "The final protected run has not been
run." This is Yelzhan's text, so the change is his call.

After resolving: `ruff check .`, `ruff format --check .`, `pytest -q` and `pytest dashboard/tests`.

## Consistency points that merge silently but disagree

These points do not cause a Git conflict, but after the merge the repository will say two different things:

1. **AI tools.** TEAM.toml `ai_tools` (cleanup) lists Claude Code, OpenAI Codex, ChatGPT Work. README "Use of
   AI tools" (judge-mode) names only Claude Code, for Yelzhan, and has `[to confirm with Sanzhar]` for
   Sanzhar and Akhmad. One list is needed. Sanzhar decides; the repository records Codex and ChatGPT Work
   (`docs/ADR-014.md`, RESEARCH_LOG 2026-11-25, 2026-12-08).
2. **Roles.** README: Sanzhar "science (scientific decisions; owner of the repository)", Akhmad "see the
   manuscript". TEAM.toml: Sanzhar "science and protocol", Akhmad `[уточнить у Ахмада]`.
3. **License.** judge-mode adds `LICENSE` (MIT) marked "proposed; Sanzhar confirms it". cleanup's
   `REPORT.md` and `PUBLISH.md` treat the license as open. That stays true until Sanzhar confirms.
4. **Posters.** judge-mode's README links both posters (v4 as "Poster (A0)", Sanzhar's as "team jury set").
   That matches the open question in `wispo/cleanup/POSTERS.md`.
