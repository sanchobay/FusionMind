# How to open the repository without organizer files and `.claude/` in history

Written 2026-12-10. **Nothing here was executed.** The repository stays private. Every step below is for a
human: AGENTS.md rule 9 forbids agents to force-push, rewrite history or change repository settings, and
publishing is the team's decision (U-12 "Licence, and judge access to the code", `docs/RESEARCH_LOG.md:493`).

## What has to disappear

A scan of all 21 branches (78 commits) on 2026-12-10, using a blobless read-only clone, found these paths in
history. No `.env`, key or credential file has ever been committed.

| Group | Paths |
|---|---|
| Organizer files (7) | `wispo-materials/v4/poster-brief/inputs/01-elzhan-3-pdfs/03-Organizer-Regulations-and-Layout-Booth.pdf`; `wispo-materials/v4/poster-brief/inputs/03-organizer/WISPO_2026_Final_Round_Guideline.pdf`, `…/guideline-p14-recommended-poster-structure-14.png`, `…/guideline-p16-exhibition-rubric-16.png`; `wispo-materials/v4/poster/src/assets/iss-organizer-logo.png`, `…/wispo-2026-event-logo.png`; `…/assets/logos/README.md` (instructions only, no logo; can stay) |
| Agent config (15) | `.claude/settings.json`, `.claude/skills/*/SKILL.md` (7), `.agents/skills/*/SKILL.md` (7) |

**Still in the current tree, for both methods:** `wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf`
contains two embedded 340 × 145 px images (the size of the ISS logo) and the organizer's name. The v4 poster
(`wispo-materials/v4/poster/…-A0.pdf`) has empty logo slots and no organizer image. Before publishing,
Sanzhar should replace the jury-set PDF with a logo-free version (then regenerate `jury-set/SHA256SUMS`) or
leave it out. In method B it also has to be removed from history.

Also decide before publishing (both methods): whether `archive/` goes public (it holds the v3 paper with 12
unverified references and the working briefs), and whether `.claude/settings.json` should stay private at all.
It is a permission file for agents, not a secret.

## Method A: clean snapshot (new public repository, one commit)

Take the final cleaned tree, after `sanzhar/cleanup`, `feature/judge-mode` and the jury-set decision are merged
into `main`, and publish it as the first commit of a **new** public repository. The private repository stays
as it is, with full history.

Sketch (illustrative, run by a human):

```bash
git clone https://github.com/sanchobay/FusionMind fm-public && cd fm-public
git checkout --orphan public && git rm -r -q --cached . && git checkout main -- .
# delete anything that must not be public (archive/?, the jury-set poster), check `git status`
git add -A && git commit -m "FusionMind public snapshot of private main <sha>"
git remote set-url origin https://github.com/<owner>/<new-public-repo>   # a NEW repository
git push -u origin public:main
```

| Pros | Risks / costs |
|---|---|
| Simple. Nothing from old history can leak: the public repo has only one commit. | The public repo cannot prove dates or order (for example, prereg before results). Anyone who wants that evidence has to ask for access to the private repo. |
| The private repo keeps its full audit trail, its tags and its PR history. The TRD §7.6 workflow (tags, `verify --ancestry`) keeps working there. | Two repositories. A later fix has to be copied to the public one by hand, or a new snapshot published. |
| No commit hashes change. "331 tests at revision 6de9fde" (poster, manuscript, slides) stays verifiable in the private repo. | Links to PR numbers (#8–#15) and commit hashes in the docs do not resolve in the public repo. Add a note saying they refer to the private repository. |
| Commit author emails of the team members are not exposed. The snapshot can use a GitHub noreply address. | You must check the snapshot tree itself before the push (same checklist as above). |
| Reversible: deleting the new repository removes it. Nothing in the private repo changes. | |

## Method B: rewrite history (filter-repo), keep one repository

Rewrite every branch and tag without the listed paths, then publish the rewritten history.

Sketch (illustrative, run by a human; `git filter-repo` is a third-party tool that would need installing,
ADR-010):

```bash
git clone --mirror https://github.com/sanchobay/FusionMind fm-rewrite.git && cd fm-rewrite.git
git filter-repo --invert-paths \
  --path .claude/ --path .agents/ \
  --path wispo-materials/v4/poster-brief/inputs/01-elzhan-3-pdfs/03-Organizer-Regulations-and-Layout-Booth.pdf \
  --path wispo-materials/v4/poster-brief/inputs/03-organizer/ \
  --path wispo-materials/v4/poster/src/assets/iss-organizer-logo.png \
  --path wispo-materials/v4/poster/src/assets/wispo-2026-event-logo.png
  # plus the jury-set poster PDF, or a --blob-callback that swaps in the logo-free version
git push --mirror https://github.com/<owner>/<NEW-repo>    # see the PR-ref risk below
```

| Pros | Risks / costs |
|---|---|
| History, dates and commit messages survive, so the order of work stays visible. | **Every commit hash changes.** Hashes quoted in printed and committed materials stop matching: "331 tests at revision 6de9fde" (poster, manuscript, `v4/slides/slide-sources.md`), `results/tier1-v1/dev/…/manifest.json` (`code_commit` `216a84c…`), RESEARCH_LOG and report entries. You cannot edit `results/` (AGENTS.md rule 3), so the dev manifest would point to a commit that no longer exists. |
| One repository to maintain. | **GitHub PR refs cannot be rewritten.** The repo has 15 `refs/pull/*`. A force-push to the same repository leaves the old commits, organizer files included, reachable through the PR pages. Removing them needs GitHub Support. In practice, push the rewritten history to a **new** repository, which costs one-repo simplicity anyway. |
| | Every teammate's clone and every open branch (for example `feature/judge-mode`) keeps the old history. Everyone must re-clone; open work must be re-applied. If someone pushes an old branch, the files come back. |
| | Every author's email in commit metadata becomes public with the history. |
| | Easy to get wrong: a missed path or branch leaks. Check afterwards with `git log --all --name-only` on the result. Hard to undo once public: forks and caches keep copies. |
| | If done after G2, a rewrite breaks the tag-based ancestry checks of TRD §7.6 (tags `tier1-v1-*`). Today no tags exist, so this matters only if the rewrite is done later. |

## Recommendation (for Sanzhar to decide)

Method A, a clean snapshot in a new public repository. It needs no third-party tool, leaves the private repo
and its audit trail untouched, keeps every quoted hash valid, and can be undone by deleting the new repo.
Method B pays off only if public, verifiable history is itself a goal. Even then it should go into a new
repository because of the PR refs.

Open decisions before either method: the license (judge-mode adds an MIT `LICENSE` marked "proposed"), the
jury-set poster with logos, whether `archive/` goes public, and the U-12 record in RESEARCH_LOG.
