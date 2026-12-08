"""Open bench: run your own tuner on the FusionMind practice cases.

Exploratory. Practice (dev split) cases only. Nothing produced here is evidence,
and nothing here can reach the cases held back for the planned final comparison.
"""

LABEL = "exploratory · dev split · not evidence"

# The imports follow the label because the modules below import it from here.
from .api import (
    CandidateBudget,
    GainBounds,
    Gains,
    Objective,
    TunerPlugin,
    TuningResult,
)
from .cases import PRACTICE_BOUNDS, PracticeObjective, practice_objective
from .examples.random_search import RandomSearch
from .registry import REGISTRY, Registry, create, names, register
from .runner import BenchReport, run_bench

__all__ = [
    "LABEL",
    "PRACTICE_BOUNDS",
    "REGISTRY",
    "BenchReport",
    "CandidateBudget",
    "GainBounds",
    "Gains",
    "Objective",
    "PracticeObjective",
    "RandomSearch",
    "Registry",
    "TunerPlugin",
    "TuningResult",
    "create",
    "names",
    "practice_objective",
    "register",
    "run_bench",
]
