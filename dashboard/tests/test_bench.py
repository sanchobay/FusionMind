"""The bench payload: dev only, reference runs from the real simulator, sane faders."""

from __future__ import annotations

import json
import math

import numpy as np

from dashboard.backend import bench, whatif
from dashboard.backend import episodes as E


def test_payload_is_dev_only_and_serialisable():
    data = bench.payload()
    assert data["split"] == "dev" and data["family"] == "step"
    assert [e["letter"] for e in data["episodes"]] == ["A", "B", "C", "D"]
    # numbered on screen: on the bench the letters A and B are the two controllers
    assert [e["label"] for e in data["episodes"]] == [
        f"practice run {n}" for n in (1, 2, 3, 4)
    ]
    assert len({e["key"]["split_id"] for e in data["episodes"]}) == 1  # one split: dev
    text = json.dumps(data, allow_nan=False)  # raises on NaN or infinity
    assert len(text) < 200_000
    assert [c["id"] for c in data["controllers"]] == ["legacy", "you", "grid", "cem"]
    assert all("pid_fixed" not in json.dumps(c) for c in data["controllers"])


def test_faders_stay_inside_the_whatif_ranges():
    by_id = {f.id: f for f in bench.faders()}
    assert list(by_id) == ["delay", "mismatch", "disturbance", "noise", "limit"]
    lo, hi = whatif.EXTRA_DELAY_RANGE
    assert lo <= by_id["delay"].bottom and by_id["delay"].top <= hi
    lo, hi = whatif.GAIN_FACTOR_RANGE
    assert lo <= by_id["mismatch"].bottom and by_id["mismatch"].top <= hi
    lo, hi = whatif.PULSE_LEVEL_RANGE
    assert lo <= by_id["disturbance"].bottom and by_id["disturbance"].top <= hi
    lo, hi = whatif.NOISE_FACTOR_RANGE
    assert lo <= by_id["noise"].bottom and by_id["noise"].top <= hi
    lo, hi = whatif.U_MAX_RANGE
    assert lo <= by_id["limit"].top and by_id["limit"].bottom <= hi  # up is tighter
    for f in by_id.values():
        steps = abs(f.top - f.bottom) / f.step
        assert math.isclose(steps, round(steps)), f.id
        assert min(f.bottom, f.top) <= f.default <= max(f.bottom, f.top)


def test_up_is_harder_on_every_fader():
    """The hint under the bank says "Up is harder", so no fader may start above its easy end."""
    by_id = {f.id: f for f in bench.faders()}
    # the easy end is the bottom stop: no extra delay, no mismatch, no push, no noise, the widest limit
    assert by_id["delay"].bottom == 0 == by_id["delay"].default
    assert by_id["mismatch"].bottom == 1.0 == by_id["mismatch"].default
    assert by_id["disturbance"].bottom == 0.0 and by_id["noise"].bottom == 0.0
    assert by_id["limit"].bottom == by_id["limit"].default == whatif.U_MAX_RANGE[1]
    for f in by_id.values():
        assert f.hint.endswith(".") and len(f.hint) < 90, f.id


def test_default_setting_is_the_plain_episode_plus_one_push():
    """With every fader at its start, only the disturbance pulse is added."""
    change = bench.change_for(bench.defaults(), base_u_max=8.0)
    assert change.gain_factor == 1.0 and change.extra_delay == 0
    assert change.u_max is None and change.noise_factor == 1.0
    assert change.pulse_level == bench.defaults()["disturbance"] > 0


def test_reference_runs_are_what_the_backend_computes():
    """The numbers the browser must reproduce are run_whatif's, bit for bit."""
    data = bench.payload()
    specs = bench.specs()
    assert len(data["reference"]) == 7
    for case in data["reference"]:
        ep = E.family_episodes("step")[case["episode"]]
        change = bench.change_for(case["values"], ep.inputs.plant_params.u_max)
        inputs, window, runs = whatif.run_whatif(tuple(specs.values()), ep, change)
        assert case["sha256"] == inputs.sha256
        assert tuple(case["window"]) == tuple(window)
        for cid, run in zip(specs, runs, strict=True):
            ref = case["runs"][cid]
            assert ref["y"] == [float(v) for v in np.asarray(run.trace.y_true)]
            assert ref["u"] == [float(v) for v in np.asarray(run.trace.u_applied)]
            assert ref["iae"] == run.metrics.iae


def test_hard_settings_break_the_untuned_gains_more_than_the_tuned():
    """The demo has a point: under the default push, hand-set gains score worse than CEM."""
    data = bench.payload()
    base = data["reference"][0]["runs"]
    assert base["you"]["iae"] > base["cem"]["iae"]


def test_without_a_disturbance_the_bench_gives_the_saved_practice_runs():
    """Tamper check shows the saved total error of the legacy controller in practice run 1.

    The bench must give that very number once its one addition, the disturbance, is
    set to zero; otherwise two screens would show two different "practice run 1".
    """
    from dashboard.backend import tamper

    calm = dict(bench.defaults(), disturbance=0.0)
    rows = [
        (row, label)
        for row, label in tamper.row_choices()
        if f" {bench.FAMILY} " in label
    ]
    eps = bench.family_episodes(bench.FAMILY)
    assert len(rows) == len(eps) == 4
    assert (
        rows[0] == tamper.row_choices()[0]
    )  # the cell Tamper check alters is practice run 1
    for (row, label), ep in zip(rows, eps, strict=True):
        assert label.endswith("legacy_ffp") and f"dev sample {ep.letter}" in label
        saved = float(tamper.cell(row, "iae"))
        live = bench.run_case(ep, calm)["runs"]["legacy"]["iae"]
        # close, not identical: the saved run was made on another platform (1 ULP in one sampled gain)
        assert math.isclose(live, saved, rel_tol=1e-9), (ep.plain, live, saved)
