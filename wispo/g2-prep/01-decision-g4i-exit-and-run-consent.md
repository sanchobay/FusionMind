# Team decision: leave the G4-I path and run the tier-1 held-out comparison

Prepared 2026-12-10 by Claude Code at Sanzhar's request as a draft. **Consent recorded 2026-12-10** (section
"Recorded team consent" below), at the instruction given in the Claude Code session on the recorded Mac. The
decision is recorded in RESEARCH_LOG as a new dated entry (append-only). This file does not sign G2, G2b or
G4-E: each still needs its own §1.2 sign-off by the teammates themselves (AGENTS.md rule 6).

## Recorded team consent (2026-12-10)

- **Yelzhan — written approval, channel not specified.** Message dated 2026-12-10, transmitted to Claude Code
  in the session instructions on the recorded Mac on 2026-12-10:

  > мы на все согласны и даем разрешение

  Earlier the same day, in the same transmitted correspondence:

  > Санжар разрешил все

- **Sanzhar Kuralbay — approval as reported in writing by Yelzhan** (quote above, 2026-12-10). Sanzhar's own
  signature line or PR approval is not part of this record; under §1.2 he may add written confirmation later
  as a new log entry.
- **Scope, as stated in the session instructions:** consent to the decisions in this file and in
  `02-adr007-partB-and-dev-questions.md` (P1–P9, each per its recommendation) and to **one** official run of
  TRD §7.6 steps 1–5 under the protocol. It is **not** a sign-off of G2, G2b or G4-E.
- **Operator and reviewer:** not named. The session instructions say not to assign them; the team names them
  before G2 (TRD §7.6).

## Background (sources)

- 2026-12-08: Sanzhar and Yelzhan jointly selected the infrastructure-only path G4-I (RESEARCH_LOG,
  "In-person confirmation and delivery selection"). G4-I means "no tune- or test-split numbers anywhere"
  (`docs/IMPLEMENTATION_PLAN.md:30`).
- `docs/IMPLEMENTATION_PLAN.md:32`: "Exactly one of G4-E / G4-I is signed. No switch from one to the other
  during the protected period." The protected period was 2026-12-07 to 2026-12-09, so it is over. G4-I
  has not been formally signed ("G2, G2b and G4-I remain pending").
- The proposed Part B settings are in `docs/ADR-007.md` ("2026-12-08 — Part B proposal for a future G2 freeze").

## Decision text (proposed wording)

> **Decision (Both).** The team withdraws the selection of the infrastructure-only path G4-I made on
> 2026-12-08 and plans the evidence path G4-E for tier 1. The team will carry out TRD §7.6 steps 1–5
> for suite `tier1-v1`: protocol freeze (G2), controller tuning, gains freeze (G2b), **one** held-out
> evaluation attempt with all test blocks E-P, E-S, E-A and E-X in one invocation, and the results
> commit.
>
> **Operator.** ______ (the developer, IMPLEMENTATION_PLAN:8: "one developer, who is also the single operator
> for tuning and held-out runs") runs steps 2 and 4 on the recorded Mac (TRD §7.6). ______ (the second
> teammate) reviews each step's PR. The repository does not name the operator or the owner of the recorded Mac;
> the team fills both in.
>
> **Materials.** WISPO materials frozen before this decision keep saying "experiments pending". No
> result is added to any material until the step-5 results commit exists and the claims checklist
> (TEST_PLAN) is done. Any attempt other than one `started` → `completed` pair is disclosed
> (TRD §7.6, disclosure rules).
>
> **What this decision does not do.** It does not sign G2, G2b or G4-E. Each of these needs its own
> sign-off under §1.2. It does not fix the Part B values; see `02-adr007-partB-and-dev-questions.md`.

## Approval record (§1.2) — consent transmitted 2026-12-10

Recorded from the transmitted messages quoted above. A verbal approval is never written as a signature, and
this record is not a gate sign-off.

**Sanzhar Kuralbay**
- Form: approval as reported in writing by Yelzhan (2026-12-10); no own signature in this record.
- Items: withdraw G4-I selection; plan G4-E for tier 1; run steps 1–5 as above (one official attempt).
  Operator: not named.
- Record: Yelzhan's message of 2026-12-10, «Санжар разрешил все»; channel not specified.

**Turatbek Yelzhan**
- Form: written approval, channel not specified.
- Items: withdraw G4-I selection; plan G4-E for tier 1; run steps 1–5 as above (one official attempt).
  Operator: not named.
- Record: own message of 2026-12-10, «мы на все согласны и даем разрешение»; transmitted to Claude Code in
  the session instructions on the recorded Mac on 2026-12-10.

## Draft RESEARCH_LOG entry (to append after both approvals exist)

```
## <YYYY-MM-DD> (Asia/Almaty) — Withdrawal of the G4-I selection and plan for the tier-1 held-out comparison

- **Type** — Decision record.
- **Sanzhar Kuralbay — <written approval | verbal approval, as reported by …>.** <date, channel, quote or record>.
- **Turatbek Yelzhan — <written approval | verbal approval, as reported by …>.** <date, channel, quote or record>.
- **Decision** — The team withdraws the 2026-12-08 G4-I selection and plans G4-E for tier 1. TRD §7.6 steps 1–5
  for `tier1-v1`, one held-out attempt, operator <name> on the recorded Mac, reviewer <name>.
- **Gate status** — G2, G2b and G4-E pending. This entry signs no gate.
- **Experiment configuration, hashes, seeds and run ID for this entry** — Inapplicable.
```
