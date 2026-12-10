# FusionMind — rules for AI coding agents (Claude Code and Codex)

Governance status: **Proposed** (docs/ADR-014.md). This file grants no approval of any kind and adds
no gate condition, dependency or scientific requirement.

## Precedence
Accepted ADRs → TRD (§7.6 is the single source for the experimental workflow) → IMPLEMENTATION_PLAN →
TEST_PLAN → CONTRIBUTING → this file → any agent skill or plugin. If this file conflicts with those
documents, they win: stop and report the conflict. Before work, read the latest RESEARCH_LOG entry for
the current gate status.

## Roles (the human states one at session start; if none is stated, work read-only and ask)
- **Implementer:** only a task a human approved separately. Claude Code (normal or auto mode; auto mode
  may be used for approved implementation tasks), or Codex with `-s workspace-write -a on-request`.
  Implementers edit files in the working tree. Claude Code may stage, commit and push only under rule 9;
  all other Git write operations remain human-only.
- **Reviewer:** strictly read-only. Claude Code with `--permission-mode plan`, or Codex with
  `-s read-only -a on-request`.
- **Independence:** never review changes you implemented. PRs record "Implemented by" and
  "Independent review by". If both agents contributed to the same change, state
  "Independence limited: both agents contributed to this change" and do not claim fully independent review.
- Plan mode, sandboxes and permission patterns are partial safeguards, not guaranteed isolation.
- Agent review is additional. It never replaces the teammate review (ADR-012) or any gate sign-off
  (IMPLEMENTATION_PLAN §1.2).
- Humans own every scientific decision, approval, gate sign-off, protected run, merge and tag.
  Staging, commits and pushes have only the narrow Claude Code exception in rule 9.
- Never use `--dangerously-bypass-approvals-and-sandbox`, `-s danger-full-access`, `-a never`,
  `--approve-for-me`, or Claude Code's bypass-permissions mode.

## Hard rules
1. **Protected operations are human-only:** `python -m fusionmind.cli evaluate --split tune|test`, `--rerun`,
   `verify --replay-tuning`, `verify --gains-lock`, `verify --ancestry`, and TRD §7.6 steps 1–5. Never
   sample tune or test keys from Python and never derive them from seeds. Agents may prepare drafts or
   checklists when asked.
2. **Protected data:** read `results/tier1-v1/tune/**` only after the step-2 tuning results are committed,
   and `results/tier1-v1/test/**` only after the step-5 results commit, and in both cases only when a human
   authorizes it in the session. Read-only, never edited.
3. Never edit `protocol/**`, `results/**`, any `ATTEMPTS.jsonl`, or Git tags.
4. G2-immutable items (TRD §7.5) change only inside an approved task before G2. After G2 a change needs a
   new protocol version and a deviation entry, which is a human decision.
5. Do not modify, delete, skip or loosen existing tests, tolerances or `tests/data` fixtures without
   approval naming the test. New tests are fine.
6. Never write or imply a human approval, sign-off, "Accepted", "PASS" or "verified" source, and never
   fill an approval blank, unless a human gave it and asked you to record it in the §1.2 form.
7. Sources: cite only IDs in `docs/citations.toml`; never invent DOIs or locators; AI-proposed sources
   stay "unverified".
8. Claims follow ADR-003, ADR-004 and TRD §9. Dev, tune or unrun numbers are never evidence.
9. Git: Claude Code implementers may stage explicit files, commit and push approved implementation work
   without a separate manual confirmation **only** on `g2/adoption` and `g2/configs`, using
   `python3 .claude/agent_git.py add <paths>`, `python3 .claude/agent_git.py commit <message>` and
   `python3 .claude/agent_git.py push`. The helper checks the current branch and pushes only to the
   identically named branch on `origin`. Raw Git write commands remain denied for Claude Code; other
   agents and other branches remain human-only. No protected files may be staged or committed via the helper.
   Work only on the task branch the human prepared, never on `main`. Never tag, merge, rebase, force-push,
   `reset --hard`, `clean`, delete branches, or touch branches or PRs you were not assigned.
   Read-only Git (`status`, `diff`, `log`, `show`) is always fine. This exception grants no scientific
   approval and does not authorize protected operations, gate sign-offs or PR merges.
10. No installs and no changes to `requirements-lock.txt` or `pyproject.toml` without approval (ADR-010).
    Never download or run third-party scripts.
11. RESEARCH_LOG and ADR history are append-only; corrections are new entries.
12. Keep the working tree clean: no scratch files in the repository. Protected runs require
    `git status --porcelain --untracked-files=all` to be empty.
13. Protected period 2026-12-07 to 2026-12-09: only the IMPLEMENTATION_PLAN §8 "Allowed" list.
14. Change classes (`fm-task-spec`): **S** scientific needs what the governing documents require;
    **E** engineering and **V** visual (UI, dashboard, styling) need only the normal PR review. Class V keeps
    ADR-009 layering and ADR-003/004 wording, and needs no scientific approval.

## Safe verification commands (no protected data, no protected operations)
```
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m pytest -q                        # tune/test splits only inside disposable fixture repos
.venv/bin/python -m fusionmind.cli verify --frozen   # no-op without a *-prereg tag; afterwards hash checks only
.venv/bin/python -m fusionmind.cli verify --environment
.venv/bin/python -m fusionmind.cli verify --summary results/tier1-v1/dev/<run_id>   # dev runs only
diff -r .agents/skills .claude/skills                # must print nothing
```
`verify --summary` on a tune run replays tuning, so it is a protected operation.

## Reporting (always two separate parts)
- **Engineering verification:** each command run, with its actual result (for example "pytest: N passed").
- **Human decisions:** "unchanged — pending human sign-off" unless a human recorded otherwise. Passing
  tests are never a gate approval.

## Skills (`.agents/skills/`, mirrored byte-for-byte in `.claude/skills/`)
`fm-task-spec` · `fm-tdd` · `fm-debug` · `fm-evidence-check` · `fm-review` · `fm-docs-sources` · `fm-git-pr`

Edit `.agents/skills/` first, copy to `.claude/skills/`, then run the `diff -r` check.
