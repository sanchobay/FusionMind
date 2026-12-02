"""Deterministic inline-SVG charts for the A1 HTML mockup.

Every series here is SYNTHETIC (MOCK). The toy loop below only produces
plausible step-response shapes for the mockup; it is not the FusionMind
model and its numbers are never results. The real dashboard will draw its
charts with Altair from live dev-split runs or committed results.

Colours and dash patterns are never written here: SVG elements only carry
CSS classes (``s-you``, ``s-grid`` ...) that components.css maps to tokens.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from html import escape

# ---------------------------------------------------------------------------
# Deterministic noise (no global RNG, no numpy needed)


class Lcg:
    """Tiny linear congruential generator, so the mockup is reproducible."""

    def __init__(self, seed: int) -> None:
        self.state = seed & 0xFFFFFFFF

    def uniform(self) -> float:
        self.state = (1664525 * self.state + 1013904223) & 0xFFFFFFFF
        return self.state / 2**32

    def gauss(self) -> float:
        # Irwin-Hall approximation: sum of 6 uniforms, centred and scaled.
        return (sum(self.uniform() for _ in range(6)) - 3.0) / math.sqrt(0.5)


# ---------------------------------------------------------------------------
# Synthetic loop: first-order lag + transport delay + saturation + PID.


@dataclass(frozen=True)
class ToyLoop:
    alpha: float = 0.2
    gain: float = 1.0
    delay: int = 3
    u_min: float = -1.0
    u_max: float = 1.8
    steps: int = 61
    step_at: int = 5
    noise: float = 0.015
    seed: int = 7


@dataclass
class ToyRun:
    r: list[float] = field(default_factory=list)
    y: list[float] = field(default_factory=list)
    y_meas: list[float] = field(default_factory=list)
    u_cmd: list[float] = field(default_factory=list)
    u_app: list[float] = field(default_factory=list)

    def iae(self, start: int = 5) -> float:
        return sum(abs(a - b) for a, b in zip(self.r[start:], self.y[start:]))


def run_toy(
    kp: float, ki: float, kd: float, loop: ToyLoop = ToyLoop(), *, legacy: bool = False
) -> ToyRun:
    rng = Lcg(loop.seed)
    run = ToyRun()
    x = 0.0
    integ = 0.0
    e_prev = 0.0
    buffer = [0.0] * loop.delay
    for k in range(loop.steps):
        r = 0.0 if k < loop.step_at else 1.0
        ym = x + loop.noise * rng.gauss()
        e = r - ym
        if legacy:
            u = r + kp * (r - ym)
        else:
            u = kp * e + integ + ki * e + kd * (e - e_prev)
        u_app = min(max(u, loop.u_min), loop.u_max)
        if not legacy and u_app == u:
            integ += ki * e  # conditional integration (anti-windup)
        e_prev = e
        run.r.append(r)
        run.y.append(x)
        run.y_meas.append(ym)
        run.u_cmd.append(u)
        run.u_app.append(u_app)
        buffer.append(u_app)
        u_eff = buffer.pop(0)
        x = x + loop.alpha * (loop.gain * u_eff - x)
    return run


# Synthetic gain sets used only to give each mock controller a distinct shape.
TOY_GAINS = {
    "legacy": (0.4, 0.0, 0.0),
    "grid": (1.3, 0.25, 0.3),
    "cem": (1.2, 0.22, 0.8),
    "you": (1.8, 0.40, 0.0),
}


def toy_runs() -> dict[str, ToyRun]:
    runs = {}
    for name, (kp, ki, kd) in TOY_GAINS.items():
        runs[name] = run_toy(kp, ki, kd, legacy=name == "legacy")
    return runs


def legacy_v01(target: float = 70.0, disturbance: bool = True) -> dict[str, list]:
    """Shape of the V0.1 legacy demo (TRD section 1), recomputed here as MOCK."""
    x = 20.0
    out: dict[str, list] = {"r": [], "x": [], "u": [], "d": []}
    for step in range(80):
        r = 20.0 if step < 8 else target
        u = min(max(r + 0.7 * (r - x), 0.0), 100.0)
        d = -1.7 if disturbance and 30 <= step < 44 else 0.0
        x = min(max(x + 0.12 * (u - x) + d, 0.0), 100.0)
        out["r"].append(r)
        out["x"].append(x)
        out["u"].append(u)
        out["d"].append(d)
    return out


# ---------------------------------------------------------------------------
# SVG drawing


@dataclass(frozen=True)
class Series:
    cls: str  # CSS class, e.g. "s-you"
    ys: list[float]
    xs: list[float] | None = None
    step: bool = True
    label: str = ""


@dataclass(frozen=True)
class Frame:
    width: int
    height: int
    x0: float
    x1: float
    y0: float
    y1: float
    left: int = 72
    right: int = 24
    top: int = 24
    bottom: int = 64

    def px(self, x: float) -> float:
        span = self.width - self.left - self.right
        return self.left + (x - self.x0) / (self.x1 - self.x0) * span

    def py(self, y: float) -> float:
        span = self.height - self.top - self.bottom
        return self.top + (1 - (y - self.y0) / (self.y1 - self.y0)) * span


def _f(v: float) -> str:
    return f"{v:.1f}"


def _fmt_tick(v: float) -> str:
    if abs(v - round(v)) < 1e-9:
        return str(round(v)).replace("-", "−")
    return f"{v:g}".replace("-", "−")


def _path(fr: Frame, s: Series) -> str:
    xs = s.xs if s.xs is not None else list(range(len(s.ys)))
    pts = [(fr.px(x), fr.py(min(max(y, fr.y0), fr.y1))) for x, y in zip(xs, s.ys)]
    d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
    for (xa, ya), (xb, yb) in itertools.pairwise(pts):
        if s.step:
            d += f" H{_f(xb)} V{_f(yb)}"
        else:
            d += f" L{_f(xb)} {_f(yb)}"
    return d


def plot(
    series: list[Series],
    *,
    chart_id: str,
    title: str,
    desc: str,
    frame: Frame,
    x_ticks: list[float],
    y_ticks: list[float],
    x_label: str,
    y_label: str,
    bands: list[tuple[float, float, str]] = (),
    hlines: list[tuple[float, str, str]] = (),
    vlines: list[tuple[float, str, str]] = (),
    dots: list[tuple[float, float, str]] = (),
) -> str:
    """Return an inline SVG line chart; every chart is watermarked MOCK DATA."""
    fr = frame
    out = [
        (
            f'<svg class="chart" viewBox="0 0 {fr.width} {fr.height}" role="img" '
            f'aria-labelledby="{chart_id}-t {chart_id}-d" data-fm="chart" '
            f'preserveAspectRatio="xMidYMid meet">'
        ),
        f'<title id="{chart_id}-t">{escape(title)} (MOCK data)</title>',
        f'<desc id="{chart_id}-d">{escape(desc)}</desc>',
    ]
    for xa, xb, label in bands:
        x_a, x_b = fr.px(xa), fr.px(xb)
        out.append(
            f'<rect class="band" x="{_f(x_a)}" y="{fr.top}" width="{_f(x_b - x_a)}" '
            f'height="{fr.height - fr.top - fr.bottom}"/>'
        )
        if label:
            out.append(
                f'<text class="band-label" x="{_f(x_a + 4)}" y="{fr.top + 16}">'
                f"{escape(label)}</text>"
            )
    for y in y_ticks:
        yy = fr.py(y)
        out.append(
            f'<line class="grid" x1="{fr.left}" x2="{fr.width - fr.right}" '
            f'y1="{_f(yy)}" y2="{_f(yy)}"/>'
        )
        out.append(
            f'<text class="tick" x="{fr.left - 8}" y="{_f(yy + 5)}" '
            f'text-anchor="end">{_fmt_tick(y)}</text>'
        )
    for x in x_ticks:
        xx = fr.px(x)
        out.append(
            f'<line class="grid grid-v" x1="{_f(xx)}" x2="{_f(xx)}" y1="{fr.top}" '
            f'y2="{fr.height - fr.bottom}"/>'
        )
        out.append(
            f'<text class="tick" x="{_f(xx)}" y="{fr.height - fr.bottom + 22}" '
            f'text-anchor="middle">{_fmt_tick(x)}</text>'
        )
    out.append(
        f'<line class="axis" x1="{fr.left}" x2="{fr.width - fr.right}" '
        f'y1="{fr.height - fr.bottom}" y2="{fr.height - fr.bottom}"/>'
    )
    out.append(
        f'<line class="axis" x1="{fr.left}" x2="{fr.left}" y1="{fr.top}" '
        f'y2="{fr.height - fr.bottom}"/>'
    )
    for y, cls, label in hlines:
        yy = fr.py(y)
        out.append(
            f'<line class="{cls}" x1="{fr.left}" x2="{fr.width - fr.right}" '
            f'y1="{_f(yy)}" y2="{_f(yy)}"/>'
        )
        if label:
            out.append(
                f'<text class="ref-label" x="{fr.width - fr.right - 4}" '
                f'y="{_f(yy - 6)}" text-anchor="end">{escape(label)}</text>'
            )
    for x, cls, label in vlines:
        xx = fr.px(x)
        out.append(
            f'<line class="{cls}" x1="{_f(xx)}" x2="{_f(xx)}" y1="{fr.top}" '
            f'y2="{fr.height - fr.bottom}"/>'
        )
        if label:
            out.append(
                f'<text class="ref-label" x="{_f(xx + 6)}" y="{fr.top + 16}">'
                f"{escape(label)}</text>"
            )
    for s in series:
        out.append(f'<path class="ln {s.cls}" d="{_path(fr, s)}"/>')
    for x, y, cls in dots:
        out.append(
            f'<circle class="{cls}" cx="{_f(fr.px(x))}" cy="{_f(fr.py(y))}" r="5"/>'
        )
    out.append(
        f'<text class="wm" x="{fr.width - fr.right - 8}" y="{fr.top + 20}" '
        f'text-anchor="end">MOCK DATA</text>'
    )
    out.append(
        f'<text class="ax-title" x="{_f((fr.left + fr.width - fr.right) / 2)}" '
        f'y="{fr.height - 12}" text-anchor="middle">{escape(x_label)}</text>'
    )
    cy = (fr.top + fr.height - fr.bottom) / 2
    out.append(
        f'<text class="ax-title" transform="translate(18 {_f(cy)}) rotate(-90)" '
        f'text-anchor="middle">{escape(y_label)}</text>'
    )
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Ready-made charts for the pages


def _sat_bands(run: ToyRun) -> list[tuple[float, float, str]]:
    bands, start = [], None
    for k, (a, b) in enumerate(zip(run.u_cmd, run.u_app)):
        sat = abs(a - b) > 1e-12
        if sat and start is None:
            start = k
        if not sat and start is not None:
            bands.append((start, k, "saturated"))
            start = None
    if start is not None:
        bands.append((start, len(run.u_cmd), "saturated"))
    merged: list[tuple[float, float, str]] = []
    for a, b, _ in bands:  # merge bands separated by at most two steps
        if merged and a - merged[-1][1] <= 2:
            merged[-1] = (merged[-1][0], b, "")
        else:
            merged.append((a, b, ""))
    if merged:
        merged[0] = (merged[0][0], merged[0][1], "saturated")
    return merged


Y_OUT = "Normalized output (dimensionless)"
X_STEP = "Time (step)"


def response_chart(
    chart_id: str,
    names: list[str],
    *,
    measured: str | None = None,
    width: int = 960,
    height: int = 360,
) -> str:
    runs = toy_runs()
    first = runs[names[0]]
    series = [Series("s-setpoint", first.r)]
    if measured:
        series.append(Series("s-measured s-" + measured, runs[measured].y_meas))
    series += [Series("s-" + n, runs[n].y) for n in names]
    return plot(
        series,
        chart_id=chart_id,
        title="Step response on one dev episode",
        desc="Setpoint and true response of each controller over 60 steps. "
        "Synthetic shapes for the mockup.",
        frame=Frame(width, height, 0, 60, -0.1, 1.5),
        x_ticks=[0, 10, 20, 30, 40, 50, 60],
        y_ticks=[0, 0.5, 1.0, 1.5],
        x_label=X_STEP,
        y_label=Y_OUT,
    )


def command_chart(
    chart_id: str, name: str, *, width: int = 960, height: int = 300
) -> str:
    run = toy_runs()[name]
    loop = ToyLoop()
    return plot(
        [
            Series("s-cmd", run.u_cmd),
            Series("s-" + name, run.u_app),
        ],
        chart_id=chart_id,
        title="Commanded and applied command",
        desc="Commanded command (thin) and applied command after the actuator "
        "limit; shaded steps are saturated. Synthetic.",
        frame=Frame(width, height, 0, 60, -0.5, 2.5),
        x_ticks=[0, 10, 20, 30, 40, 50, 60],
        y_ticks=[0, 1, 2],
        x_label=X_STEP,
        y_label="Command (dimensionless)",
        bands=_sat_bands(run),
        hlines=[(loop.u_max, "ref", "actuator limit")],
    )


def legacy_charts() -> tuple[str, str]:
    data = legacy_v01()
    a = plot(
        [Series("s-setpoint", data["r"]), Series("s-legacy", data["x"])],
        chart_id="legacy-response",
        title="System response (legacy toy demo)",
        desc="Target and response of the V0.1 toy demo over 80 steps. Synthetic.",
        frame=Frame(960, 320, 0, 80, 0, 100),
        x_ticks=[0, 20, 40, 60, 80],
        y_ticks=[0, 25, 50, 75, 100],
        x_label="Simulation step",
        y_label="Normalized signal (0–100)",
    )
    b = plot(
        [Series("s-cmd", data["u"]), Series("s-dist", data["d"])],
        chart_id="legacy-command",
        title="Control signal and disturbance (legacy toy demo)",
        desc="Command and disturbance pulse of the V0.1 toy demo. Synthetic.",
        frame=Frame(960, 280, 0, 80, -10, 110),
        x_ticks=[0, 20, 40, 60, 80],
        y_ticks=[0, 50, 100],
        x_label="Simulation step",
        y_label="Normalized signals",
    )
    return a, b


def sensitivity_chart() -> str:
    gains = [0.6 + 0.05 * i for i in range(17)]
    series = []
    for name in ("legacy", "grid", "cem", "you"):
        kp, ki, kd = TOY_GAINS[name]
        ys = [
            run_toy(kp, ki, kd, ToyLoop(gain=g), legacy=name == "legacy").iae()
            for g in gains
        ]
        series.append(Series("s-" + name, ys, xs=gains, step=False))
    return plot(
        series,
        chart_id="sens",
        title="IAE versus plant gain K on one dev episode",
        desc="Integrated absolute error of each controller as the plant gain "
        "is varied around the episode value. Synthetic.",
        frame=Frame(960, 340, 0.6, 1.4, 0, 32),
        x_ticks=[0.6, 0.8, 1.0, 1.2, 1.4],
        y_ticks=[0, 8, 16, 24, 32],
        x_label="Plant gain K (dimensionless) · varied input",
        y_label="IAE (dimensionless)",
        vlines=[(1.0, "ref", "episode value")],
    )


def _tuning_trace() -> tuple[
    list[float], list[float], list[tuple[float, float]], list[tuple[float, float]]
]:
    """Best-so-far curves and evaluated (Kp, Ki) points for grid and CEM."""
    levels_kp = [0.4, 1.2, 2.0, 2.8]
    levels_ki = [0.05, 0.2, 0.35, 0.5]
    levels_kd = [0.0, 0.4, 0.8, 1.2]
    grid_pts, grid_best, best = [], [], math.inf
    for kp in levels_kp:
        for ki in levels_ki:
            for kd in levels_kd:
                j = run_toy(kp, ki, kd).iae()
                best = min(best, j)
                grid_best.append(best)
                grid_pts.append((kp, ki))
    rng = Lcg(2026)
    mean, sd = [1.6, 0.27, 0.6], [0.8, 0.15, 0.4]
    cem_pts, cem_best, best = [], [], math.inf
    for _gen in range(4):
        cands = []
        for _ in range(16):
            g = [max(0.05, m + s * rng.gauss()) for m, s in zip(mean, sd)]
            j = run_toy(*g).iae()
            best = min(best, j)
            cem_best.append(best)
            cem_pts.append((g[0], g[1]))
            cands.append((j, g))
        elites = [g for _, g in sorted(cands)[:4]]
        mean = [sum(e[i] for e in elites) / 4 for i in range(3)]
        sd = [
            max(0.03, math.sqrt(sum((e[i] - mean[i]) ** 2 for e in elites) / 4))
            for i in range(3)
        ]
    return grid_best, cem_best, grid_pts, cem_pts


def convergence_chart() -> str:
    grid_best, cem_best, _, _ = _tuning_trace()
    xs = list(range(1, 65))
    return plot(
        [Series("s-grid", grid_best, xs=xs), Series("s-cem", cem_best, xs=xs)],
        chart_id="conv",
        title="Best objective so far versus candidate evaluations",
        desc="Lowest mean dev IAE found after each candidate evaluation, for grid "
        "search and CEM at the same budget of 64. Synthetic.",
        frame=Frame(480, 340, 0, 64, 0, 12),
        x_ticks=[0, 16, 32, 48, 64],
        y_ticks=[0, 4, 8, 12],
        x_label="Candidate evaluations (budget used)",
        y_label="Best mean dev IAE (dimensionless)",
    )


def gains_scatter() -> str:
    _, _, grid_pts, cem_pts = _tuning_trace()
    fr = Frame(480, 340, 0, 3.2, 0, 0.6)
    out = plot(
        [],
        chart_id="gains",
        title="Evaluated gains in the Kp–Ki plane",
        desc="Grid points (squares) and CEM samples (circles) projected onto "
        "Kp and Ki. Synthetic.",
        frame=fr,
        x_ticks=[0, 0.8, 1.6, 2.4, 3.2],
        y_ticks=[0, 0.2, 0.4, 0.6],
        x_label="Kp (dimensionless)",
        y_label="Ki (dimensionless)",
    )
    marks = []
    for kp, ki in sorted(set(grid_pts)):
        marks.append(
            f'<rect class="pt-grid" x="{_f(fr.px(kp) - 6)}" y="{_f(fr.py(ki) - 6)}" '
            f'width="12" height="12"/>'
        )
    for kp, ki in cem_pts:
        if 0 <= kp <= 3.2 and 0 <= ki <= 0.6:
            marks.append(
                f'<circle class="pt-cem" cx="{_f(fr.px(kp))}" cy="{_f(fr.py(ki))}" '
                f'r="4"/>'
            )
    return out.replace("</svg>", "\n".join(marks) + "\n</svg>")


def forest_chart() -> str:
    """Contrast intervals for the EVIDENCE mock. Repeating digits on purpose."""
    rows = [
        ("C − B2 (primary)", -0.222, -0.333, -0.111, "s-cem"),
        ("C − B1", -0.444, -0.555, -0.333, "s-b1"),
        ("B2 − B1", -0.222, -0.333, -0.111, "s-grid"),
    ]
    fr = Frame(640, 260, -0.6, 0.2, 0, 3, left=168, bottom=64, top=24)
    out = [
        (
            f'<svg class="chart" viewBox="0 0 {fr.width} {fr.height}" role="img" '
            'aria-labelledby="forest-t forest-d" data-fm="chart">'
        ),
        (
            '<title id="forest-t">Median paired difference with 95% interval '
            "(MOCK, synthetic)</title>"
        ),
        (
            '<desc id="forest-d">Three synthetic contrasts drawn as points with '
            "interval bars; values are placeholders made of repeating digits.</desc>"
        ),
    ]
    for x in (-0.6, -0.4, -0.2, 0.0, 0.2):
        xx = fr.px(x)
        cls = "ref" if x == 0 else "grid grid-v"
        out.append(
            f'<line class="{cls}" x1="{_f(xx)}" x2="{_f(xx)}" y1="{fr.top}" '
            f'y2="{fr.height - fr.bottom}"/>'
        )
        out.append(
            f'<text class="tick" x="{_f(xx)}" y="{fr.height - fr.bottom + 22}" '
            f'text-anchor="middle">{_fmt_tick(x)}</text>'
        )
    for i, (label, mid, lo, hi, cls) in enumerate(rows):
        y = fr.top + 28 + i * 56
        out.append(
            f'<text class="row-label" x="{fr.left - 16}" y="{y + 5}" '
            f'text-anchor="end">{escape(label)}</text>'
        )
        out.append(
            f'<line class="ci {cls}" x1="{_f(fr.px(lo))}" x2="{_f(fr.px(hi))}" '
            f'y1="{y}" y2="{y}"/>'
        )
        out.append(f'<circle class="ci-dot" cx="{_f(fr.px(mid))}" cy="{y}" r="7"/>')
    out.append(
        f'<text class="wm" x="{fr.width - fr.right - 8}" y="{fr.top + 16}" '
        'text-anchor="end">MOCK DATA</text>'
    )
    out.append(
        f'<text class="ax-title" x="{_f((fr.left + fr.width - fr.right) / 2)}" '
        f'y="{fr.height - 12}" text-anchor="middle">Paired ΔIAE, lower median '
        "(dimensionless) · negative = left controller better</text>"
    )
    out.append("</svg>")
    return "\n".join(out)


def loop_diagram() -> str:
    """Abstract block diagram of the feedback loop. No vehicle or device."""
    boxes = [
        (16, "Setpoint", "r(k)"),
        (200, "Controller", "PID or legacy law"),
        (456, "Actuator", "limit + delay"),
        (712, "Plant", "first-order lag"),
    ]
    out = [
        (
            '<svg class="chart diagram" viewBox="0 0 1000 248" role="img" '
            'aria-labelledby="loop-t loop-d" data-fm="diagram">'
        ),
        '<title id="loop-t">Feedback loop (schematic)</title>',
        (
            '<desc id="loop-d">Setpoint to controller to actuator with limit and '
            "delay to an abstract plant; the measured output, with sensor noise, is "
            "fed back to the controller.</desc>"
        ),
        (
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            '<path class="arrow-head" d="M0 0 L10 5 L0 10 z"/></marker></defs>'
        ),
    ]
    for x, name, sub in boxes:
        w = 136 if name == "Setpoint" else 208
        out.append(f'<rect class="blk" x="{x}" y="40" width="{w}" height="88" rx="8"/>')
        out.append(
            f'<text class="blk-t" x="{x + w / 2}" y="78" text-anchor="middle">'
            f"{name}</text>"
        )
        out.append(
            f'<text class="blk-s" x="{x + w / 2}" y="104" text-anchor="middle">'
            f"{escape(sub)}</text>"
        )
    for x1, x2 in ((152, 196), (408, 452), (664, 708)):
        out.append(
            f'<line class="wire" x1="{x1}" y1="84" x2="{x2}" y2="84" '
            'marker-end="url(#arrow)"/>'
        )
    out.append(
        '<path class="wire" d="M920 84 H968 V196 H304 V132" fill="none" '
        'marker-end="url(#arrow)"/>'
    )
    out.append(
        '<text class="blk-s" x="636" y="230" text-anchor="middle">measured '
        "output y(k) + sensor noise (dimensionless)</text>"
    )
    out.append("</svg>")
    return "\n".join(out)
