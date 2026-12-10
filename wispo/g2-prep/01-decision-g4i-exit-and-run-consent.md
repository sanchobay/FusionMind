# DRAFT — Team decision: leave the G4-I path and run the tier-1 held-out comparison

Prepared 2026-12-10 by Claude Code at Sanzhar's request. **Not a decision and not an approval.** Every blank
below is for the teammates to fill in themselves (AGENTS.md rule 6; IMPLEMENTATION_PLAN §1.2). When
signed, the text goes into RESEARCH_LOG as a new dated entry (append-only); this file stays a draft.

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

## Approval record (§1.2) — for the teammates to fill in

Use exactly one form per person. A verbal approval is never written as a signature.

**Sanzhar Kuralbay**
- Form: ☐ written approval ☐ verbal approval, as reported by ______
- Items approved: ☐ withdraw G4-I selection ☐ plan G4-E for tier 1 ☐ run steps 1–5 as above ☐ operator as named
- Written: own message quoted with date and channel, or PR approval from own account: ______
- Verbal: channel ______; conversation date ______ (or "not specified"); reported by ______ on ______

**Turatbek Yelzhan**
- Form: ☐ written approval ☐ verbal approval, as reported by ______
- Items approved: ☐ withdraw G4-I selection ☐ plan G4-E for tier 1 ☐ run steps 1–5 as above ☐ operator as named
- Written: own message quoted with date and channel, or PR approval from own account: ______
- Verbal: channel ______; conversation date ______ (or "not specified"); reported by ______ on ______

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
