@AGENTS.md

## Claude Code specifics
- Reviewer sessions: `claude --permission-mode plan`. Implementer sessions: normal or auto mode (auto mode
  may be used for approved implementation tasks); the project permissions in `.claude/settings.json` apply.
- Raw `git add`, `git commit` and `git push` remain denied. On `g2/adoption` and `g2/configs` only,
  approved implementer work may be staged, committed and pushed using the branch-checked helper in
  AGENTS.md rule 9 without an additional per-command confirmation. On other branches, humans perform
  these operations manually; offer a proposed commit message instead.
- Use plan mode before any class S change.
- Skills in `.claude/skills/` are copies of `.agents/skills/`: edit `.agents/skills/` first, copy, then run
  `diff -r .agents/skills .claude/skills`.
- AGENTS.md and this file override plugin skills (superpowers, ECC and others). In particular: never
  auto-commit plans or design docs, never write `docs/plans/` or `docs/superpowers/` into the repository
  (use the session scratchpad), and never choose the merge or push options offered by "finish branch"
  workflows.
- Subagents inherit these rules. Never delegate a protected operation.
- `.claude/settings.json` is a partial backstop. A command that is not blocked is not thereby allowed.
