"""Random what-if cases with the Python backend's answers, for check_app.py --parity.

    .venv\\Scripts\\python.exe dashboard/design/final/parity_cases.py OUT.json [count]

Dev split only. Each case is one dev step sample, one random fader setting and
random "Your own settings" inside the demo range; the answers are the real
simulator's traces and scores and the verdict sentence of every pair of
controllers (backend/bench.run_case). The file is large and is not kept in
the repository: write it to a temporary folder.
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard.backend import bench
from dashboard.backend.episodes import family_episodes


def main() -> None:
    out = Path(sys.argv[1])
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    rng = random.Random(20261206)
    episodes = family_episodes(bench.FAMILY)
    bounds = next(
        c["bounds"] for c in bench.payload()["controllers"] if c["id"] == "you"
    )
    cases = []
    for n in range(count):
        values = {}
        for f in bench.faders():
            steps = round(abs(f.top - f.bottom) / f.step)
            values[f.id] = round(
                f.bottom + (f.top - f.bottom) * rng.randint(0, steps) / steps, 4
            )
        gains = tuple(round(rng.uniform(lo, hi), 2) for lo, hi in bounds)
        index = n % len(episodes)
        ep = episodes[index]
        case = bench.run_case(
            ep, values, gains
        )  # traces, scores and the verdict of every pair
        cases.append({"episode": index, "gains": list(gains), **case})
    out.write_text(json.dumps(cases, allow_nan=False), encoding="utf-8")
    runs = sum(len(c["runs"]) for c in cases)
    lines = sum(len(c["verdicts"]) for c in cases)
    winners = sorted({v["winner"] for c in cases for v in c["verdicts"].values()})
    print(
        f"{len(cases)} cases, {runs} runs, {lines} verdict sentences (outcomes {winners}) -> {out}"
    )


if __name__ == "__main__":
    main()
