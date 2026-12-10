# DRAFT — PR text: adopt the 7–8 December proposals before G2

Prepared 2026-12-10 by Claude Code. A human opens this PR, makes the edits and merges after the teammate's
review. Nothing here changes `docs/`. Branch name suggestion: `docs/g2-adoption`.

## Title

docs: adopt the December 8 proposals (C-20 in ADR-008 §5(d), TRD §7.3 same-host runtime rule, ADR-007 Part B)

## Body

**Change class:** S (scientific; governing documents). **Implemented by:** ______. **Independent review by:** ______.

This PR explicitly adopts the changes agreed in the December 8 §1.2 record
(RESEARCH_LOG, "2026-12-08 (Asia/Almaty) — In-person confirmation and delivery selection"), as required by
ADR-008 §5(d) and TRD §7.3 ("Repository adoption takes effect when a reviewed PR that explicitly adopts the
change and cites the December 8 §1.2 record is merged").

Edits (proposed; the exact wording is the team's):
1. `docs/ADR-008.md`, §5(d) note: add a dated line "Adopted <date> by PR #<n>, citing the December 8 §1.2
   record: C-20 is the G2 source for the scoped bootstrap method; C-09 becomes optional unverified
   background." Keep the earlier text (append-only).
2. `docs/TRD.md` §7.3: mark "Proposed replacement for Runtime changes" as adopted on <date> by PR #<n>. Under
   the replacement, the canonical environment is the recorded MacBook and its recorded macOS build. Before G2,
   preserve the CPython 3.11 distribution, wheels, `requirements-lock.txt` and the source revision, record
   SHA-256 hashes, rebuild offline and match the full fingerprint.
3. `docs/ADR-007.md`: add a dated line under the Part B proposal recording which decisions in
   `wispo/g2-prep/02-adr007-partB-and-dev-questions.md` (P1–P9) the team took. Part B status changes to
   Accepted only with the G2 sign-off, never in this PR.
4. `docs/RESEARCH_LOG.md`: append an entry "Repository adoption of the December 8 proposals" with the PR number.
   Do not edit earlier entries.

Not in this PR: configs, `protocol/`, tags, any code. ADR-003 items 2–5 and ADR-004 "become effective at G2
after formal sign-off" (README documentation map). They are signed with G2, not here.

**Verification:** `ruff check .`, `ruff format --check .`, `pytest -q`, `verify --frozen` (no-op before the tag).

**Human decisions:** unchanged — pending human sign-off.
