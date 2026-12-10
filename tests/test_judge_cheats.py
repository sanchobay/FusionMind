"""The judge demonstration: three rigged comparisons on made-up data, and the protocol.

Made-up data with a fixed seed only. Method A and Method B are the same search, so
every lead in a rigged comparison is made by the set-up, and the protocol's own
comparison must not report one.
"""

from __future__ import annotations

import inspect
import re

import pytest

import fusionmind_judge
from fusionmind_devanalysis.decision import CEM_BETTER, GRID_BETTER
from fusionmind_judge import DEMO_LABEL, cheats


def test_the_demonstration_is_labelled():
    assert DEMO_LABEL == "demonstration · made-up data · not evidence"
    t = cheats.trial(cheats.Setup())
    assert t.label == DEMO_LABEL


def test_same_seed_same_answer():
    for cheat in cheats.CHEATS:
        assert cheats.rigged(cheat.rigged) == cheats.rigged(cheat.rigged)
    cheats.honest.cache_clear()
    first = cheats.honest()
    cheats.honest.cache_clear()
    assert cheats.honest() == first


def test_another_seed_gives_other_numbers():
    rigged = cheats.CHEATS[0].rigged
    assert cheats.rigged(rigged, seed=1) != cheats.rigged(rigged, seed=2)


@pytest.mark.parametrize("cheat", cheats.CHEATS, ids=lambda c: c.key)
def test_every_rigged_comparison_gives_a_false_lead(cheat):
    """The two methods are the same search, yet the rigged set-up puts Method A ahead."""
    claim = cheats.rigged(cheat.rigged)
    assert claim.a_ahead
    assert claim.gap_percent > 5.0


@pytest.mark.parametrize("cheat", cheats.CHEATS, ids=lambda c: c.key)
def test_the_judge_names_the_broken_rule(cheat):
    broken = cheats.judge(cheat.rigged)
    assert [b.rule.key for b in broken] == [
        {"budget": "budget", "peek": "cases", "seeds": "seed"}[cheat.key]
    ]
    assert cheats.trial(cheat.rigged, cheat).caught


def test_a_fair_set_up_breaks_no_rule():
    assert cheats.judge(cheats.Setup()) == ()
    assert not cheats.trial(cheats.Setup()).caught


def test_a_fair_comparison_shows_no_lead_worth_a_claim():
    """Equal budget, separate cases, one seed: the gap is small next to the rigged ones."""
    fair = cheats.rigged(cheats.Setup())
    assert abs(fair.gap_percent) < 5.0


def test_the_protocol_finds_no_practical_difference_at_the_fixed_seed():
    verdict = cheats.honest()
    assert verdict.outcome == "no practical difference"
    assert verdict.budget == cheats.FAIR_BUDGET
    assert verdict.cases == cheats.CHECK_CASES


@pytest.mark.parametrize("seed", range(1, 9))
def test_the_protocol_never_ranks_two_copies_of_one_search(seed):
    assert cheats.honest(seed).outcome not in (CEM_BETTER, GRID_BETTER)


def test_tuning_cases_and_check_cases_do_not_overlap():
    assert cheats.TUNING.stop <= cheats.CHECK.start
    assert cheats.CHECK.stop - cheats.CHECK.start == cheats.CHECK_CASES


def test_a_set_up_needs_positive_counts():
    with pytest.raises(ValueError):
        cheats.Setup(budget_a=0)
    with pytest.raises(ValueError):
        cheats.Setup(seeds_tried_a=True)


def test_outcome_words_name_the_made_up_methods_only():
    words = " ".join(cheats.OUTCOME_WORDS.values()).lower()
    assert "cross-entropy" not in words and "grid" not in words


def test_the_demonstration_touches_no_project_data():
    """No case keys, no results folder, no protected split: made-up numbers only."""
    source = inspect.getsource(cheats) + inspect.getsource(fusionmind_judge)
    assert "results/" not in source and "RESULTS_DIR" not in source
    assert (
        "open(" not in source and "Path(" not in source and "read_bytes" not in source
    )
    assert not re.search(r"['\"](tune|test)['\"]", source)
    assert "fusionmind.scenarios" not in source and "sample_episode" not in source
