"""Claims banner, progress rows, labels and outcome sentences (ADR-003/004, TRD §9).

One place for every sentence that makes a claim about the project, so the
wording can be reviewed and changed in one file. Several lines here are also
on the slides and the handout (the status line, the progress rows, the four
outcome sentences): change them in all three places or in none.
"""

from __future__ import annotations

TITLE = (
    "FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
    "Propulsion Systems for Deep Space Exploration"
)
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
# The team's main line, word for word (the science owner's canon of 8 December
# 2026). The Overview opens with it.
MAIN_LINE = (
    "A fair, checkable way to compare two methods of tuning a controller, "
    "shown on a one-equation model."
)

# Status line (UI_RULES R-07). Two states, chosen by the results loader alone:
# the second one is shown when, and only when, one final-test run is loaded and
# passes every check of backend/results.py.
STATUS_PENDING = (
    "Research prototype",
    "no fusion or plasma simulation",
    "controller tuners implemented",
    "experiments pending",
)
STATUS_EVALUATED = (
    "Research prototype",
    "no fusion or plasma simulation",
    "controller tuners implemented and evaluated on unseen cases",
)


def status(evaluated: bool = False) -> tuple[str, ...]:
    """The items of the status line. ``evaluated``: a verified final result is loaded."""
    return STATUS_EVALUATED if evaluated else STATUS_PENDING


def status_line(evaluated: bool = False) -> str:
    return " · ".join(status(evaluated))


# Shown with the output gauge and wherever the example quantity is named
# (UI_RULES R-09). The wording is the owner's.
HONEST_CAPTION = "Simplified model: no plasma or engine is simulated."
# Always visible on the Mars example.
MISSION_CAPTION = "Illustrative example. The mission is not simulated; only the controller's response is real."
# The label next to every chart or number made from practice data, and the one
# on the sliders that change the conditions (the science owner's wording; his
# wording sheet of 8 December 2026 says "dev" as "development practice run").
PRACTICE_RUN = "development practice run"
PRACTICE_TAG = f"{PRACTICE_RUN} · illustrative · not evidence"
WHATIF_TAG = "what-if · illustrative · not evidence"

# Try to cheat: the file check of the science owner's live-demo checklist ("File
# integrity demonstration review") and his wording sheet for the offline demo,
# both of 8 December 2026. CHECK_SAY is the checklist's "Say:" sentence, word
# for word. CHECK_SCOPE is its scope, word for word but for the first words
# ("Its scope is" stands alone as "Scope:"). The heading and the two status
# sentences are the wording sheet's, word for word.
CHECKER = (
    "This checker compares the file’s SHA-256 fingerprint with a value in a "
    "trusted manifest."
)
CHECK_SAY = f"{CHECKER} The edited copy has a different fingerprint."
CHECK_SCOPE = (
    "Scope: the listed files and the chosen manifest. The check cannot establish "
    "who changed the file, authenticate an untrusted manifest or prevent edits. "
    "The example is practice data and provides no comparison result."
)
CHANGE_DETECTED = "Change detected in a practice file"
COPY_MATCHES = "Unchanged practice copy: matches the reference."
COPY_MISMATCH = "Edited practice copy: episode file fingerprint mismatch."
# Every screen opens with its name and one sentence that starts with these words.
# The bench frame prints the same words (assets/bench.html).
LOOKING = "What you're looking at:"

# Where the study stands, on the Overview: (words, lamp). Hand-maintained. The
# rules are written and NOT signed: nothing here may say that anybody accepted
# or signed anything. The row of the final comparison is chosen by the results
# loader (FINAL_* below).
PROGRESS = (
    ("Test bench built", "on"),
    ("Rules written, not signed", "half"),
)
FINAL_NOT_RUN = ("Final comparison not run", "off")
FINAL_RUN = ("Final comparison run, once, on unseen cases", "on")
# A final-test folder exists and fails a file check: "not run" would be untrue.
FINAL_REJECTED = ("Final comparison: the saved record failed a file check", "bad")

# The small panel on the Overview: what the model assumes, what is claimed and
# what is not, and the two limits of the checks (exact repeats on one computer;
# safeguards of the unseen cases that rest on procedure). The science owner's
# scope section in plain words: no codes, no number, true in every state the
# loader can find (it names no result and no outcome).
LIMITS_TITLE = "Assumptions and claims"
LIMITS = (
    (
        "Assumed:",
        "one dimensionless quantity, one equation. No plasma, reactor or engine is simulated.",
    ),
    ("Claimed:", "the bench and its checks work as shown."),
    (
        "Not claimed:",
        "which tuning method leaves less error, or how a real engine would behave.",
    ),
    (
        "Limits:",
        (
            "exact repeats were checked on one computer only; anyone with the files "
            "could get round the safeguards on the unseen cases."
        ),
    ),
)

# Controller names in plain words. A visitor is offered the first two only
# (backend/mode.py). In the project's own terms: Legacy FFP (feedforward plus
# proportional law with one fixed gain) and a PID with the visitor's gains.
# "(unchanged)", not "(fixed)": on a screen called "Break the controller" a
# controller marked "fixed" reads as "repaired".
LEGACY = "Legacy controller (unchanged)"
YOU = "Your own settings"
# Developer view only: a PID tuned by grid search and one tuned by cross-entropy
# search, both on the practice cases themselves. pid_fixed is never shown.
GRID = "Grid search"
CEM = "Cross-entropy search"
# The analytical PID rule (B1). Developer view only.
CLASSIC = "Classic formula"

# The result of the final comparison, in one sentence. Chosen by
# ``results.decide`` from the numbers of the verified run; never typed in.
# The same four sentences are on the slides: keep them word for word.
OUTCOME_CROSS_ENTROPY = (
    "Cross-entropy search gave lower tracking error than the equal-budget grid search."
)
OUTCOME_GRID = (
    "The equal-budget grid search gave lower tracking error than cross-entropy search."
)
OUTCOME_NO_DIFFERENCE = (
    "No practical difference in tracking error between the two searches."
)
OUTCOME_UNCLEAR = "The test does not settle the question."
# Under the outcome sentence, always.
RESULT_SCOPE = "One final test, on unseen cases. Tracking error only."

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
    "tamper-proof",
    "pre-registered",
    "preregistered",
)
# Single words banned by UI_RULES R-08 (matched as whole words). "thrust" is
# back on the list: the example quantity is called "output" everywhere.
FORBIDDEN_WORDS = (
    "rocket",
    "spacecraft",
    "satellite",
    "isp",
    "realistic",
    "learns",
    "flight-ready",
    "thrust",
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
    if "no primary comparison" in low:
        return "The summary holds no main comparison of the two searches."
    if "folder name" in low:
        return "The folder's name does not match the name recorded with the run."
    if "not a practice run" in low:
        return "The record is not marked as a practice run."
    if "lock fields" in low:
        return "The record does not fit the kind of run it says it is."
    if "unsaved code" in low:
        return "The record was made from code with unsaved changes."
    if "schema" in low:
        return "The record is not in the current format."
    if not text:
        return ""
    return f"Failed check: {check}." if check else "The check failed."
