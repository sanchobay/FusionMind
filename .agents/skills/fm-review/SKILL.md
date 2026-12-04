---
name: fm-review
description: Use only in a read-only reviewer session to independently review a FusionMind branch or PR that you did not implement. Checks reviewer independence, change class, immutability and protected paths, claims, fabricated approvals or citations, tests, and skill-copy sync. Produces findings and a blocking verdict; never an approval.
---

# fm-review: independent read-only review

Governing sources: AGENTS.md (roles, hard rules); ADR-012 (teammate review, no merge on red CI); IMPLEMENTATION_PLAN §1.2 (sign-offs are human); TRD §7.5–7.6; ADR-003/004/009.

## 0. Preconditions (stop if any fails)
- **Read-only conduct** is required in every review: never write, stage, commit or run a state-changing command, whatever the tools would allow.
- **Technically enforced read-only** is a separate, partial safeguard: the Codex `-s read-only` sandbox is meant to block writes; Claude Code `--permission-mode plan` is a permission mode, not an operating-system sandbox. Neither is guaranteed isolation. Report which applied; never present conduct alone as enforcement.
- **Independence:** you did not author any commit in the reviewed range. Check `git log --format='%h %an %s%n%b' <base>..<branch>` for `Co-Authored-By` trailers and the PR's "Implemented by" line. Uncommitted changes carry no author: take the implementer from the human or the PR text.
  - If you implemented any of it, do not review those commits; say so.
  - If both agents contributed to the change, state **"Independence limited: both agents contributed to this change"** in the output. Do not claim fully independent review.

## 1. Scope (all four parts; `<base>` is the base the human assigned, default `main`)
1. **Committed:** `git log <base>..<branch>`, `git diff --stat <base>...<branch>`, `git diff <base>...<branch>`.
2. **Staged:** `git diff --cached --stat`, `git diff --cached`.
3. **Unstaged:** `git diff --stat`, `git diff`.
4. **Untracked:** `git status --porcelain --untracked-files=all`; read every untracked file within the assigned scope (no `git diff` shows them).
- Parts 2–4 apply when reviewing a local working tree; for a remote PR, state them as "not applicable".
- Compare the changed files with the task's spec (change class, files expected and forbidden).

## 2. Checklist
1. **Correctness:** logic, edge cases, error handling, determinism.
2. **Tests:** new behaviour has tests with TEST_PLAN IDs; no existing test, tolerance or `tests/data` fixture was edited, skipped or deleted without recorded approval.
3. **Change class:** S, E or V is correct; class S changes cite their ADR/TRD section.
4. **Immutability (TRD §7.5):** no G2-immutable item changed after G2; `protocol/**`, `results/**`, `ATTEMPTS.jsonl` and tags untouched.
5. **Guards:** no weakening of CLI guards, the environment pin, CI steps, or added `continue-on-error`.
6. **Layering (ADR-009):** model and evaluation code never import Streamlit; `app.py` has no model equations.
7. **Claims (ADR-003/004, TRD §9):** forbidden wording, unsupported "AI" or result statements, dev or tune numbers shown as evidence.
8. **Approvals and sources:** no fabricated sign-off, "Accepted", "PASS" or "verified"; approval blanks untouched; citations use `docs/citations.toml` IDs; no invented DOIs or locators.
9. **Dependencies:** no change to `requirements-lock.txt` or `pyproject.toml` without recorded approval (ADR-010).
10. **Hygiene:** no scratch files, plans or logs committed; skill copies match (`diff -r .agents/skills .claude/skills` is empty).
11. **Evidence:** the PR's verification claims are backed by commands and outputs. Re-run only the safe commands listed in AGENTS.md, and only if the session allows it.

## 3. Output (text only; do not write files)
```
Reviewed: <branch> <base>..<head>   Reviewer: <agent>   Implemented by: <as recorded>
Independence: full | limited (<reason>)
Coverage: committed | staged | unstaged | untracked (<n> files) — each reviewed, empty or not applicable
Read-only: conduct only | conduct + <sandbox or permission mode>
| Sev | File:line | Finding | Evidence | Suggested fix |
|-----|-----------|---------|----------|---------------|
Verdict: blocking findings | no blocking findings
Not checked: <list>
Human decisions: unchanged — pending human review and sign-off
```
Severity: HIGH = scientific integrity, protected data, safeguards or correctness; MED = missing tests, docs or wording; LOW = style.

**Never write "approved", "LGTM" or any equivalent.** Agent review is additional; it does not replace the teammate review (ADR-012) or any sign-off.
