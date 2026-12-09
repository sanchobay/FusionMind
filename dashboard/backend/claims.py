"""Claims banner, gate rows and controller labels (ADR-003/004, TRD §9).

One place for every sentence that makes a claim about the project, so the
wording can be reviewed and changed in one file.
"""

from __future__ import annotations

TITLE = (
    "FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
    "Propulsion Systems for Deep Space Exploration"
)
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."

# Status line (UI_RULES R-07). The third item is a marked placeholder: grid search
# and CEM are in the code but not evaluated on held-out data. The final wording
# is the science owner's (GAPS_FOR_SANZHAR.md item 7); change it only here.
STATUS = (
    "Research prototype",
    "no fusion or plasma simulation",
    "tuning methods implemented; not yet evaluated on held-out data",
    "finals deliverable: Tier 1 only",
)
STATUS_PENDING_INDEX = 2
STATUS_PENDING = "[wording pending Sanzhar]"
STATUS_LINE = " · ".join(STATUS)

# Shown with the thrust gauge and wherever the example quantity is named
# (UI_RULES R-09 as amended in round 4). The wording is the owner's.
HONEST_CAPTION = "Simplified model: no plasma or engine is simulated."
# Always visible on the Mars example (round 4 brief, section 1b).
MISSION_CAPTION = "Illustrative example. The mission is not simulated; only the controller's response is real."
# The tag on every number that is not verified evidence (UI_RULES R-10), in plain words.
MOCK_TAG = "MOCK · practice data, not the final result"
# Every screen opens with its name and one sentence that starts with these words
# (round 4 brief, section 3). The bench frame prints the same words (assets/bench.html).
LOOKING = "What you're looking at:"

# Project gates on the Overview, in plain words. Hand-maintained: update a row
# when its gate passes. In the project's own terms the rows are: Core merged,
# Protocol freeze (G2), Gains freeze (G2b). The final-test row is NOT here; it
# comes from the results loader.
GATES = (
    ("Simulator and scoring code", "done", "on"),
    ("Test rules fixed in advance", "not yet", "half"),
    ("Controller settings fixed in advance", "not yet", "half"),
)

# Controller names in plain words (round 4; DECISIONS D-042). Only these four may
# be shown before G2b (D-016). pid_fixed is never shown as a baseline (FR-T1-02).
# In the project's own terms: Legacy FFP (feedforward plus proportional law with
# one fixed gain), a PID with the visitor's gains, a PID tuned by grid search and
# a PID tuned by CEM. The two searches ran on the practice runs themselves.
# "(unchanged)", not "(fixed)": on a screen called "Break the controller" a
# controller marked "fixed" reads as "repaired" (critique pass 2).
LEGACY = "Legacy controller (unchanged)"
YOU = "Your own settings"
GRID = "Computer search (grid)"
CEM = "Computer search (CEM)"
# The analytical PID rule (B1). Named on the Overview and on Results, not on the bench.
CLASSIC = "Classic formula"

# Phrases that must not appear in dashboard text (TRD §9.2 / T-UI-04). The
# registered TITLE is exempt because it is always shown with SUBTITLE and
# the status line.
FORBIDDEN_PHRASES = (
    "ai-powered",
    "ai controller",
    "validated",
    "fusion engine simulator",
    "breakthrough",
    "machine learning",
    "neural",
    "final tracking error",
)
# Single words banned by UI_RULES R-08 (matched as whole words). "thrust" left
# this list in round 4: the owner's brief names the example quantity "engine
# thrust" (gauge and Mars example), always next to HONEST_CAPTION.
FORBIDDEN_WORDS = (
    "rocket",
    "spacecraft",
    "satellite",
    "isp",
    "realistic",
    "learns",
    "flight-ready",
)


def plain_reason(raw: str, check: str | None = None) -> str:
    """A verifier's message in plain words.

    The core speaks in its own terms ("payload hash mismatch: episodes.csv").
    The screen says the same thing without them. A message with no plain form
    is not printed (it would put the core's terms on the screen): the screen
    names the check that failed, by its plain label ``check`` when it is known.
    """
    text = raw.strip()
    low = text.lower()
    if "hash mismatch" in low:
        name = text.rsplit(":", 1)[-1].strip() if ":" in text else "a file"
        return (
            f"The fingerprint of {name} does not match the one recorded with the run."
        )
    if "summary" in low and "does not match" in low:
        return "The summary does not match the single runs it was computed from."
    if "runs found" in low:
        return "More than one final-test run was found; exactly one is allowed."
    if not text:
        return ""
    return f"Failed check: {check}." if check else "The check failed."
