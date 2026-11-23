# PRD — Product Requirements Document
**Version:** 0.1 | **Status:** Draft

## Product vision
A clear, interactive research dashboard showing how a toy dynamic system responds to target changes, disturbances, and feedback control.

## Personas and demo story
Judge adjusts a target setpoint, applies a disturbance, sees the response curve, and hears which quantities are simulated and which conclusions are not yet justified.

## MVP functional requirements
| ID | Priority | Requirement | Acceptance test |
|---|---|---|---|
| FR-01 | P0 | Adjustable normalized target (0–100) | Slider changes graph |
| FR-02 | P0 | Switch disturbance on/off | Curves differ under disturbance |
| FR-03 | P0 | Baseline feedback controller | Deterministic response for same inputs |
| FR-04 | P0 | Graph target vs observed response | Both clearly labeled |
| FR-05 | P0 | Show warning that model is illustrative | Visible on first screen |
| FR-06 | P0 | Export simulation table | CSV is downloadable |
| FR-07 | P1 | Second explicitly defined control method | Included only after implemented and tested |
| FR-08 | P1 | Compare methods under identical scenarios | Repeatable metrics and documented conditions |
| FR-09 | P2 | Scientific diagram and polished visuals | Only after validation |

## Nonfunctional requirements
- Local-first, understandable, reproducible, supports Windows/macOS.
- No login, third-party API keys or external network needed for demo.
- Each chart has units or is labeled dimensionless.
- Code and tests committed to version control.

## UX layout
Sidebar: scenario settings. Main: time-response chart, metrics, model caveat, CSV download, explanation.

## Definition of done
A feature is done only if implemented, tested, documented, reproducible and reviewed.
