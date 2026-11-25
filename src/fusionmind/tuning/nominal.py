"""B1 analytical IMC-PID rule from C-05 and accepted ADR-006 U-05."""

from dataclasses import asdict, dataclass, replace
from math import log1p
from typing import ClassVar

from ..parameters import ConfigError, finite_float, nonnegative_int
from ..sim.actuator import clip
from ..sim.inputs import EpisodeInputs
from .common import Gains


@dataclass(frozen=True)
class NominalPlant:
    """The nominal plant inputs shared by B1 and C_nom."""

    alpha: float
    K: float
    d: int

    def __post_init__(self) -> None:
        alpha, gain = (
            finite_float(self.alpha, "nominal alpha"),
            finite_float(self.K, "nominal K"),
        )
        if not 0 < alpha <= 1 or gain <= 0:
            raise ConfigError("nominal plant requires 0 < alpha <= 1 and K > 0")
        object.__setattr__(self, "alpha", alpha)
        object.__setattr__(self, "K", gain)
        nonnegative_int(self.d, "nominal delay")

    def apply(self, inputs: EpisodeInputs, *, equilibrium: bool) -> EpisodeInputs:
        """Replace the plant coordinates while retaining the episode's exogenous streams."""
        plant = replace(inputs.plant_params, **asdict(self))
        u_init = (
            clip(inputs.x0 / plant.K, plant.u_min, plant.u_max)
            if equilibrium
            else inputs.u_init
        )
        return replace(inputs, plant_params=plant, u_init=u_init)


@dataclass(frozen=True)
class NominalResult:
    nominal: NominalPlant
    dt: float
    tau: float
    theta: float
    epsilon: float
    kc: float
    tau_I: float
    tau_D: float
    gains: Gains
    source_id: ClassVar[str] = "C-05"
    budget_used: ClassVar[int] = 0
    episodes_used: ClassVar[int] = 0

    def summary(self) -> dict:
        return {
            "B1": {
                **asdict(self),
                "source_id": self.source_id,
                "claim_ids": ("C-05.1", "C-05.2", "C-05.3", "C-05.4"),
                "budget_used": self.budget_used,
                "episodes_used": self.episodes_used,
                "epsilon_rule": "tau_nom [S]",
                "assumptions": (
                    "Continuous-time nominal FOPDT design applied to a discrete PID without a half-sample correction.",
                    "The delayed rule uses a first-order Padé approximation. The zero-delay case uses Table I PI.",
                    "FusionMind differentiates the measurement and adds the TRD §3.6 filter Tf = Td/10.",
                    "Actuator saturation and back-calculation anti-windup are outside the IMC design.",
                    "The calculation assumes an exact nominal model. The evaluation plant parameters can vary.",
                ),
            }
        }


def nominal_gains(nominal: NominalPlant, *, dt: float) -> NominalResult:
    """Map C-05 Table I/II ideal gains to the TRD §3.6 parallel form."""
    dt = finite_float(dt, "dt")
    if dt != 1:
        raise ConfigError("the Tier 1 nominal rule requires dt = 1")
    if nominal.alpha == 1:
        raise ConfigError("the IMC-PID mapping requires 0 < nominal alpha < 1")
    tau = finite_float(-dt / log1p(-nominal.alpha), "nominal tau")
    theta = finite_float(nominal.d, "nominal delay") * dt
    epsilon = tau
    # C-05 Table II's strict delayed-PID bound also implies epsilon > theta/2
    # and epsilon > theta/3. The epsilon > tau/10 recommendation holds by design.
    if theta > 0 and epsilon <= 0.8 * theta:
        raise ConfigError(
            f"C-05 delayed IMC-PID requires epsilon/theta > 0.8; got {epsilon / theta:.17g}"
        )
    # Under the approved epsilon = tau rule, k*kc is exactly one in either case.
    kc = 1.0 / nominal.K
    tau_I = finite_float(tau + theta / 2, "integral time")
    tau_D = (theta / 2) * (
        tau / tau_I
    )  # Table II, with the Table I PI limit at theta = 0.
    gains = Gains(kc, kc / tau_I, kc * tau_D)
    return NominalResult(nominal, dt, tau, theta, epsilon, kc, tau_I, tau_D, gains)
