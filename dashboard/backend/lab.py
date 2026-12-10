"""The lab's logic, for the screens in views/lab.py. No Streamlit here.

The lab tells one story in three steps:

1. rig a comparison (``fusionmind_judge.cheats``, made-up data, fixed seed);
2. the judge checks the set-up and runs its own comparison by the rules;
3. a check certificate for a practice run of a plugged-in tuner
   (``fusionmind_judge.certificate``), and what one changed byte does to it;
4. check your own comparison: a CSV of per-case errors (backend/lab_check.py).

Every file of step 3 lives in a temporary folder that is deleted when the
demonstration closes. Nothing in the project's results folder is read or written here.
"""

from __future__ import annotations

import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from fusionmind_judge import DEMO_LABEL, certificate, cheats

# The label on everything made from the made-up world (steps 1 and 2).
DEMO_NOTICE = (
    "Demonstration on made-up data. "
    "This is not a result of the project's comparison of its two tuning methods."
)
SAME_SEARCH = (
    "Method A and Method B are the same search, so a fair judge finds no real "
    "difference. Any lead comes from how the comparison was run."
)

STEPS = (
    ("rig", "Rig it"),
    ("judge", "The judge"),
    ("cert", "Certificate"),
    ("check", "Check your own"),
)
STEP_SLUGS = tuple(slug for slug, _ in STEPS)
STEP_LABELS = dict(STEPS)
QUESTIONS = {
    "rig": "Can you make one method look better?",
    "judge": "What does a fair test say?",
    "cert": "Can a changed file go unnoticed?",
    "check": "Is your comparison fair?",
}
LOOKING = {
    "rig": "two copies of one search. Any gap between them is made by the cheat.",
    "judge": "both methods run again, this time by the judge's rules.",
    "cert": "one practice run, sealed. Change one byte and the check fails.",
    "check": "your own file of per-case errors, checked by the same three rules.",
}

# Step 3: the tuners a visitor can certify (open bench names) and how they are called.
TUNERS = (
    ("random_search", "Random search (the bench's example)"),
    ("exploratory_bayes", "Bayesian search (exploratory)"),
)
TUNER_NAMES = dict(TUNERS)
CERT_BUDGET = 12
CERT_SEED = 1


def cheat(key: str) -> cheats.Cheat:
    return cheats.CHEAT[key]


def knob_range(key: str) -> tuple[int, int, int]:
    """(lowest, highest, start) of the one knob of a cheat; a yes/no knob is 0..1."""
    return {"budget": (5, 100, 50), "peek": (0, 1, 1), "seeds": (1, 30, 20)}[key]


def setup_for(key: str, value: int) -> cheats.Setup:
    """The set-up a cheat's knob makes. The knob at its fair end is a fair set-up."""
    rigged = cheat(key).rigged
    if key == "budget":
        return cheats.Setup(budget_a=int(value), budget_b=rigged.budget_b)
    if key == "peek":
        return cheats.Setup(a_scored_on_tuning_cases=bool(value))
    if key == "seeds":
        return cheats.Setup(
            budget_a=rigged.budget_a, budget_b=rigged.budget_b, seeds_tried_a=int(value)
        )
    raise KeyError(key)


def trial(key: str, value: int) -> cheats.Trial:
    return cheats.trial(setup_for(key, value), cheat(key))


def claim_sentence(claim: cheats.Claim) -> str:
    """What the rigged comparison reports, in one sentence."""
    gap = claim.gap_percent
    if abs(gap) < 0.5:
        return "Both methods show the same error."
    who, other = ("Method A", "Method B") if gap > 0 else ("Method B", "Method A")
    return f"{who} shows {abs(gap):.0f}% lower error than {other}."


def verdict_sentence(t: cheats.Trial) -> str:
    if t.caught:
        return "Caught. " + " ".join(b.why for b in t.broken)
    return "Fair set-up. Every rule holds."


def protocol_sentence(v: cheats.Verdict) -> str:
    return f"Fair re-run: {v.words}."


def fair_terms(v: cheats.Verdict) -> str:
    """The judge's rules for its own run, in one short line."""
    return f"{v.budget} tries each · {v.cases} new cases · seed fixed in advance"


def rule_rows(t: cheats.Trial) -> list[tuple[str, str, str]]:
    """Lamp rows (kind, rule, status) for the rules of the judge."""
    broken = {b.rule.key for b in t.broken}
    return [
        ("bad", r.name, "broken") if r.key in broken else ("on", r.name, "holds")
        for r in cheats.RULES
    ]


# ---- step 3: the certificate ---------------------------------------------------------


@dataclass(frozen=True)
class CertState:
    method: str
    seal: str
    body: dict
    check: certificate.Check
    changed: str | None  # the file one byte of which was changed, if any


class CertDemo:
    """One certified practice run in a temporary folder, a changed byte, an undo."""

    def __init__(
        self, method: str, *, code: str | None = None, env: dict | None = None
    ):
        if method not in TUNER_NAMES:
            raise KeyError(method)
        self.method = method
        self._tmp = Path(tempfile.mkdtemp(prefix="fusionmind-lab-"))
        self.folder, self.body = certificate.certify(
            method,
            budget=CERT_BUDGET,
            seed=CERT_SEED,
            out=self._tmp / "run",
            code=code,
            env=env,
        )
        self._original = {
            p.name: p.read_bytes() for p in self.folder.iterdir() if p.is_file()
        }
        self.changed: str | None = None

    @property
    def seal(self) -> str:
        return self.body["certificate_sha256"]

    def run_files(self) -> list[str]:
        return sorted(self.body["files"])

    def change_one_byte(self, name: str | None = None) -> str:
        """Change one byte of one run file (the summary table by default)."""
        name = name or "openbench-diagnostics.csv"
        if name not in self.body["files"]:
            raise KeyError(name)
        self.restore()
        certificate.flip_one_byte(self.folder / name)
        self.changed = name
        return name

    def restore(self) -> None:
        for name, data in self._original.items():
            (self.folder / name).write_bytes(data)
        self.changed = None

    def state(self) -> CertState:
        check = certificate.verify(self.folder, expected=self.seal)
        return CertState(self.method, self.seal, self.body, check, self.changed)

    def printable(self) -> str:
        return self._original[certificate.PRINTABLE].decode("utf-8")

    def close(self) -> None:
        shutil.rmtree(self._tmp, ignore_errors=True)

    @property
    def closed(self) -> bool:
        return not self._tmp.exists()


__all__ = [
    "DEMO_LABEL",
    "DEMO_NOTICE",
    "SAME_SEARCH",
    "CertDemo",
    "CertState",
    "claim_sentence",
    "fair_terms",
    "knob_range",
    "protocol_sentence",
    "rule_rows",
    "setup_for",
    "trial",
    "verdict_sentence",
]
