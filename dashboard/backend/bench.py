"""Payload for the "Break the controller" bench (scope, output gauge, Mars example, faders).

The bench runs in the browser (``dashboard/ui/assets/bench.*`` and ``sim.js``)
so that the vertical faders need no custom Streamlit component. The browser code is a line-by-line
port of the core recurrence (``sim.runner.run_episode``, ``controllers.pid``,
``controllers.legacy_ffp``, ``sim.actuator``), of :mod:`whatif` and of
:mod:`verdict`.

Everything the port needs comes from here, from the real backend:

- the dev step episodes (inputs sampled by the core, split 0 only);
- the controllers with their real gains. A visitor gets two (the jury view,
  :mod:`mode`): the legacy law with its Kp from the committed config, and a
  PID with the visitor's own gains. The developer view adds the two PIDs that
  :func:`tuning.run_demo_tuning` tunes on the practice cases; the jury view
  never runs that tuning and never sends those gains to the page;
- ``reference``: runs made by :func:`whatif.run_whatif` for a fixed list of
  fader settings, with the sentence of every controller (:func:`verdict.story`)
  and, in the developer view, of every pair (:func:`verdict.verdict`). The
  browser repeats them on load and shows numbers only if its traces, scores
  and sentences are identical, so the screen never shows an unchecked port.

No Streamlit here. Dev split only. Read-only.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations

from . import mode, tuning, verdict, whatif
from .claims import CEM, GRID, LEGACY, YOU
from .episodes import ControllerSpec, DevEpisode, family_episodes, legacy_kp, suite

FAMILY = tuning.TUNING_FAMILY  # the primary family: a setpoint step


@dataclass(frozen=True)
class Fader:
    """One stress control. ``top`` is the harder end (the fader's upper stop)."""

    id: str
    label: tuple[str, ...]  # one or two words, printed under the slot
    bottom: float
    top: float
    step: float
    default: float
    unit: str  # how the readout above the slot is written
    hint: str  # one plain line, shown while the fader is pointed at or focused


def faders() -> tuple[Fader, ...]:
    """The five stress controls, bounded by the ranges :mod:`whatif` accepts."""
    u_low, u_high = whatif.U_MAX_RANGE
    return (
        Fader(
            "delay",
            ("delay",),
            0,
            whatif.EXTRA_DELAY_RANGE[1],
            1,
            0,
            "steps",
            "Delay: extra steps before the output responds.",
        ),
        # From "as the controller expects" (x1) upward only, so that "up is harder"
        # holds on this fader too. The what-if accepts factors below 1 as well.
        Fader(
            "mismatch",
            ("model", "mismatch"),
            1.0,
            whatif.GAIN_FACTOR_RANGE[1],
            0.05,
            1.0,
            "x",
            "Model mismatch: the output reacts more strongly than the controller expects.",
        ),
        Fader(
            "disturbance",
            ("disturbance", "size"),
            0.0,
            0.6,
            0.05,
            0.3,
            "level",
            "Disturbance size: how hard the outside push is.",
        ),
        Fader(
            "noise",
            ("sensor", "noise"),
            0.0,
            whatif.NOISE_FACTOR_RANGE[1],
            0.25,
            1.0,
            "x",
            "Sensor noise: how shaky the output reading is.",
        ),
        # Upper stop = tightest limit, so "up" is harder on all five.
        Fader(
            "limit",
            ("power", "limit"),
            u_high,
            u_low,
            0.5,
            u_high,
            "level",
            "Power limit: the most power allowed. Up is tighter.",
        ),
    )


def defaults() -> dict[str, float]:
    return {f.id: f.default for f in faders()}


def change_for(values: Mapping[str, float], base_u_max: float) -> whatif.WhatIf:
    """Fader positions -> the what-if the backend runs (the port mirrors this)."""
    limit = float(values["limit"])
    return whatif.WhatIf(
        gain_factor=float(values["mismatch"]),
        extra_delay=int(values["delay"]),
        u_max=None if limit >= base_u_max else limit,
        pulse_level=float(values["disturbance"]),
        noise_factor=float(values["noise"]),
    )


def specs(
    your_gains: tuple[float, float, float] | None = None,
    *,
    solo: bool = False,
) -> dict[str, ControllerSpec]:
    """The controllers of the bench.

    ``solo`` (the jury view): the legacy controller and the visitor's own
    settings, nothing else; the demo tuning is not run. Otherwise the two
    search-tuned PIDs of the practice cases follow (DECISIONS D-016).
    """
    table = {
        "legacy": ControllerSpec(LEGACY, "legacy"),
        "you": ControllerSpec(YOU, "pid", your_gains or tuning.SETTINGS.start),
    }
    if not solo:
        demo = tuning.run_demo_tuning()
        table["grid"] = ControllerSpec(GRID, "pid", tuning.gains_tuple(demo.grid))
        table["cem"] = ControllerSpec(CEM, "pid", tuning.gains_tuple(demo.cem))
    return table


def _controller_rows(solo: bool) -> list[dict]:
    s = tuning.SETTINGS
    rows = []
    for cid, spec in specs(solo=solo).items():
        row: dict = {"id": cid, "label": spec.label, "kind": spec.kind}
        if spec.kind == "legacy":
            row["kp"] = legacy_kp()
        else:
            row["gains"] = list(spec.gains)
        if cid == "you":
            row["bounds"] = [list(s.kp_bounds), list(s.ki_bounds), list(s.kd_bounds)]
        rows.append(row)
    return rows


def _episode_row(ep: DevEpisode) -> dict:
    i, p = ep.inputs, ep.inputs.plant_params
    return {
        "label": ep.plain,
        "letter": ep.letter,
        "key": {
            "suite_version": i.key.suite_version,
            "split_id": i.key.split_id,
            "scenario_index": i.key.scenario_index,
            "sample_index": i.key.sample_index,
        },
        "plant": {
            "alpha": p.alpha,
            "K": p.K,
            "d": p.d,
            "u_min": p.u_min,
            "u_max": p.u_max,
            "state_bounds": p.state_bounds,
        },
        "x0": i.x0,
        "u_init": i.u_init,
        "dt": i.dt,
        "setpoint": i.setpoint.tolist(),
        "disturbance": i.disturbance.tolist(),
        "meas_noise": i.meas_noise.tolist(),
        "window": list(ep.window) if ep.window else None,
        "ratio": ep.ratio,
        "sha256": i.sha256,
    }


def score(run: Mapping) -> verdict.RunScore:
    """One run of :func:`run_case` as the verdict reads it."""
    return verdict.RunScore(
        total_error=run["iae"],
        overshoot=run["overshoot"],
        settle_steps=run["settle"],
        settled=run["settled"],
        failed=run["failure"] is not None,
    )


def story_for(run: Mapping, pushed: bool = False) -> str:
    """The sentence the bench prints for one controller's run of one case."""
    return verdict.story(score(run), pushed)


def verdict_for(a: Mapping, b: Mapping, pushed: bool = False) -> dict:
    """The sentences the developer view prints for controllers ``a`` and ``b`` of one case."""
    v = verdict.verdict(score(a), score(b), pushed)
    return {
        "winner": v.winner,
        "lead": v.lead,
        "rest": v.rest,
        "wasted": verdict.wasted(score(a), score(b)),
    }


def pushed(inputs, window) -> bool:
    """True when the measured stretch ended because a disturbance arrived (ADR-008).

    The window's end is then the first step with a disturbance; the verdict says
    "Before the disturbance" for what was measured inside it.
    """
    if window is None:
        return False
    end, d = int(window[1]), inputs.disturbance
    return end < d.size and bool(d[end] != 0)


def run_case(
    ep: DevEpisode,
    values: Mapping[str, float],
    your_gains: tuple[float, float, float] | None = None,
    *,
    solo: bool = False,
) -> dict:
    """One reference case: every controller of the view on the same what-if inputs.

    ``solo`` (the jury view): two controllers, one sentence each, and no
    sentence that compares them.
    """
    change = change_for(values, ep.inputs.plant_params.u_max)
    table = specs(your_gains, solo=solo)
    inputs, window, runs = whatif.run_whatif(tuple(table.values()), ep, change)
    was_pushed = pushed(inputs, window)
    out: dict = {
        "values": dict(values),
        "sha256": inputs.sha256,
        "window": list(window) if window else None,
        "pushed": was_pushed,
        "runs": {},
    }
    for cid, run in zip(table, runs, strict=True):
        m = run.metrics
        out["runs"][cid] = {
            "y": run.trace.y_true.tolist(),
            "u": run.trace.u_applied.tolist(),
            "iae": m.iae,
            "overshoot": m.overshoot,
            # the core's settling time, in steps of the run
            "settle": None
            if m.settling_time is None
            else round(m.settling_time / inputs.dt),
            "settled": None if m.not_settled is None else not m.not_settled,
            "sat": int(run.trace.sat.sum()),
            "failure": m.failure,
        }
    out["stories"] = {
        cid: story_for(run, was_pushed) for cid, run in out["runs"].items()
    }
    if not solo:
        out["verdicts"] = {
            f"{a}>{b}": verdict_for(out["runs"][a], out["runs"][b], was_pushed)
            for a, b in permutations(table, 2)
        }
    return out


def reference_settings() -> tuple[dict[str, float], ...]:
    """Fader settings the browser port is checked against on every load."""
    base = defaults()
    calm = dict(base, disturbance=0.0)  # the unchanged dev episode
    hard = dict(base, delay=3, mismatch=1.5, disturbance=0.6, noise=2.5, limit=4.5)
    worst = {f.id: f.top for f in faders()}
    return (base, calm, hard, worst)


def payload(solo: bool | None = None, *, pending: bool = True) -> dict:
    """Everything the bench needs, JSON-ready. Cached for the process, per view.

    ``solo``: one controller at a time and no comparison (the jury view). Left
    out, the view comes from the one switch in :mod:`mode`.
    ``pending``: no verified final result is loaded, so the bench says
    "Experiments pending" next to its display. The caller knows (the loader).
    """
    data = _payload(mode.jury() if solo is None else solo)
    return data if pending else {**data, "pending": False}


@lru_cache(maxsize=2)
def _payload(solo: bool) -> dict:
    s = suite()
    eps = family_episodes(FAMILY)
    reference = []
    for index, ep in enumerate(eps):
        # Every setting on the first sample; the default setting on the others.
        settings = reference_settings() if index == 0 else reference_settings()[:1]
        for values in settings:
            reference.append({"episode": index, **run_case(ep, values, solo=solo)})
    start = whatif.WhatIf()
    return {
        "suite": s.version,
        "split": "dev",
        "solo": solo,
        "pending": True,
        "family": FAMILY,
        "epsilon": s.epsilon.value,
        "l_min": s.l_min.value,
        "pulse": {"start": start.pulse_start, "length": start.pulse_length},
        "controllers": _controller_rows(solo),
        "episodes": [_episode_row(ep) for ep in eps],
        "faders": [
            {
                "id": f.id,
                "label": list(f.label),
                "bottom": f.bottom,
                "top": f.top,
                "step": f.step,
                "value": f.default,
                "unit": f.unit,
                "hint": f.hint,
            }
            for f in faders()
        ],
        "reference": reference,
    }
