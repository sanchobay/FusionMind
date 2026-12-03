---
name: fm-git-pr
description: Use for any Git or pull-request action in FusionMind. Agents never stage, commit or push; humans do that manually. No tags, merges, rebases, force-pushes or branch deletion by agents. Agents prepare a proposed commit message and a PR description that records the change class, implementer, reviewer independence and verification evidence.
---

# fm-git-pr: Git workflow and versioning

Governing sources: CONTRIBUTING; ADR-012 (feature branch per task, PR into `main`, teammate review, no merge on red CI); IMPLEMENTATION_PLAN §12; TRD §7.6 (workflow tags).

## Allowed without asking (read-only)
`git status`, `git diff`, `git log`, `git show`, `git branch --show-current`, `git rev-parse`.

## Only when a human asks in the current session
- `git switch`, `git checkout`, `git restore`, `git stash`, `git fetch`, `git pull`.
- Before any branch switch: `git status --porcelain --untracked-files=all` must be empty, or ask.

## Humans only: staging, commits and pushes
- Agents **never** run `git add`, `git commit` or `git push`, even when asked. These are denied in the project
  permissions. Humans stage, commit and push manually through GitHub Desktop or their own terminal.
- Instead, the agent ends its work with: the list of changed files, a proposed commit message (with a
  `Co-Authored-By` trailer naming the implementing agent), and the proposed PR description below.
- Auto mode may be used for approved implementation tasks; it does not change these rules.

## Never (humans only)
- **Push to `main`** in any form, or work while on `main`.
- `git tag` (workflow tags such as `tier1-v1-prereg`, `tier1-v1-gains`, `tier1-v1-results`, `evidence-v1` and `infra-v1` are created only by the human operator).
- `git merge`, `git rebase`, `git reset --hard`, `git clean`, force-push, `git branch -d/-D`, deleting remote branches, `git update-ref`, history rewriting, `gh pr merge`, releases.
- Touching branches or PRs you were not assigned (for example a teammate's dashboard branch or an open PR under review).

## Branches and commits
- One task = one branch from `main` = one PR (IMPLEMENTATION_PLAN §12). Name: `feature/...`, `fix/...`, `docs/...` or `chore/...`.
- Proposed commits are small with descriptive messages; never leave secrets, `.venv`, caches, scratch files, plans or logs in the working tree for the human to stage.
- The proposed commit message records the implementing agent with a `Co-Authored-By` trailer.
- Keep the working tree clean: protected runs refuse a tree with untracked, non-ignored files.

## PR description
```
Task / issue: <link or summary>     Change class: S | E | V
Spec and acceptance criteria: <from fm-task-spec>
Implemented by: <human / agent>     Independent review by: <agent or human> (independence: full | limited — reason)
Engineering verification: <commands and actual results>
Assumption changes: <none | list>   Governing ADR/TRD sections: <list>
Human decisions: unchanged — pending human review and sign-off
```
- If both agents contributed, write "Independence limited: both agents contributed to this change".
- Merging requires green CI and the teammate's review (ADR-012); a human merges.
