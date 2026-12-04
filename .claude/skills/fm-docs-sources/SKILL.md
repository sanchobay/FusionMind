---
name: fm-docs-sources
description: Use when writing or editing FusionMind documentation, ADRs, RESEARCH_LOG entries, approval records or citations. Enforces append-only history, the IMPLEMENTATION_PLAN §1.2 approval forms, Proposed status for new ADRs, and source-driven citation rules based on docs/citations.toml.
---

# fm-docs-sources: documentation, ADRs and sources

Governing sources: IMPLEMENTATION_PLAN §1.1–1.2; ADR-003/004 and TRD §9 (claims); ADR-005 (evidence tags); `docs/citations.toml` and the RESEARCH_LOG citation register; RESEARCH_LOG "Template for future entries".

## History is append-only
- RESEARCH_LOG: add new dated entries (date with time zone, e.g. "2026-12-03 (Asia/Almaty)"). Never rewrite or delete an earlier entry. A correction is a new entry that names the entry it corrects.
- ADRs: keep earlier text; add amendments or revisions with a date. Status changes only when humans decide.
- `protocol/` files, `ATTEMPTS.jsonl` and workflow tags are never edited (IMPLEMENTATION_PLAN §12).

## New ADRs
- Next free number; status **Proposed**; sections: Context, Decision, Consequences.
- State whether the ADR is required by any gate (IMPLEMENTATION_PLAN §1.1). Do not add gate conditions unless humans decide it.
- Leave an empty approval record for the teammates to fill in themselves.

## Approvals (IMPLEMENTATION_PLAN §1.2)
- Never write "Accepted", "approved", "PASS", "signed", "verified" or "supported" unless a human gave that decision **and** asked you to record it in this session.
- Use the exact forms:
  - "written approval": the teammate's own signature, commit, PR approval, or quoted written message with date and channel;
  - "verbal approval, as reported by <reporter>": who approved, which items, channel, reporter, reporting date.
- Unknown dates are written "not specified", never estimated.
- **Never fill approval blanks** (name, decision, date, verified_by, verified_on).
- Passing tests or an agent review are never recorded as an approval.

## Sources (source-driven)
- Cite only IDs registered in `docs/citations.toml`, with their recorded status.
- Never invent a DOI, page, section, equation or locator. If a locator is unknown, say so.
- Sources or locators proposed by an AI tool (including you) are recorded as unverified or proposed and named as AI-proposed; checking them against the source is a human task.
- Every numeric parameter carries its ADR-005 evidence tag ([E]/[S]/[F]); [E] needs a Verified source.

## Wording
- Apply ADR-003/004 and TRD §9 (see `fm-evidence-check` §3).
- Class V documents (README, slides, dashboard text) need no scientific approval, but any displayed result or AI claim follows the claims rules.

## RESEARCH_LOG entry fields
Date · Type (decision / pre-registration / run / deviation / correction) · Research question · Sources (verified IDs only) · Assumptions with tags · Configuration (suite version + hash, config hash, seeds, `run_id`) · Observation with file path · Interpretation · Limitation.
