import pytest

from fusionmind.model import simulate


def test_reproducible():
    assert simulate(70).equals(simulate(70))


def test_bounds():
    frame = simulate(100, disturbance=True)
    assert frame["response"].between(0, 100).all()
    assert frame["command"].between(0, 100).all()


def test_disturbance_changes_curve():
    a, b = simulate(70, False), simulate(70, True)
    assert not a["response"].equals(b["response"])


def test_invalid_inputs():
    with pytest.raises(ValueError):
        simulate(101)
    with pytest.raises(ValueError):
        simulate(50, steps=0)
