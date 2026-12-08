"""Team data of kit v4, read from TEAM.toml (standard library only).

Every builder of v4 (slides, handout, texts, QR site) takes the team from here, so the names,
roles and the QR link are written in one place.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

TEAM_FILE = Path(__file__).with_name("TEAM.toml")
QR_PNG = Path(__file__).resolve().parents[1] / "qr" / "fusionmind-qr.png"

TITLE = (
    "FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
    "Propulsion Systems for Deep Space Exploration"
)
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
STATUS_LINE = "Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending"
# The team's main line, word for word (science owner's package of 8 December, Manuscript.md:19)
MAIN_LINE = "A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model."
QUESTION = (
    "Can cross-entropy search find PID settings with lower tracking error than a grid search with the "
    "same budget, when both are judged on simulated cases they have not seen?"
)


@dataclass(frozen=True)
class Member:
    name: str
    school: str
    city: str
    role: str

    @property
    def place(self) -> str:
        return f"{self.school}, {self.city}"


@dataclass(frozen=True)
class Team:
    name: str
    team_id: str
    country: str
    event: str
    members: tuple[Member, ...]
    qr: str
    ai_tools: str

    @property
    def names(self) -> str:
        return " · ".join(m.name for m in self.members)

    @property
    def qr_ready(self) -> bool:
        """True when TEAM.toml holds a real address and the QR picture for it exists."""
        return self.qr.startswith("https://") and QR_PNG.exists()

    def tokens(self) -> dict[str, str]:
        """Values for {{...}} in the text templates."""
        out = {
            "team_name": self.name,
            "team_id": self.team_id,
            "country": self.country,
            "event": self.event,
            "names": self.names,
            "qr": self.qr,
            "ai_tools": self.ai_tools or "[AI tools: the team writes this sentence in TEAM.toml]",
        }
        for i, m in enumerate(self.members, start=1):
            out[f"m{i}"] = m.name
            out[f"m{i}_place"] = m.place
            out[f"m{i}_role"] = m.role
        return out


def load(path: Path = TEAM_FILE) -> Team:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    members = tuple(Member(m["name"], m["school"], m["city"], m.get("role", "[role]")) for m in data["member"])
    if len(members) != 3:
        raise SystemExit(f"TEAM.toml: the team has 3 members, the file lists {len(members)}")
    return Team(
        name=data["team_name"],
        team_id=data["team_id"],
        country=data["country"],
        event=data["event"],
        members=members,
        qr=data.get("links", {}).get("qr", "[QR link]").strip(),
        ai_tools=data.get("disclosure", {}).get("ai_tools", "").strip(),
    )
