"""Assumptions table for the Methodology page, generated from the typed config.

Every parameter carries an evidence tag ([E] established, [S] simplifying
assumption, [F] future) and a unit in ``configs/parameters/tier1.toml``;
the table is built from that file, never typed by hand (FR-T1-09).
"""

from __future__ import annotations

from dataclasses import dataclass

from fusionmind.config import load_config

from .paths import PARAMETERS_PATH


@dataclass(frozen=True)
class AssumptionRow:
    name: str
    value: str
    unit: str
    tag: str
    source: str
    note: str


def _fmt(v: float) -> str:
    if isinstance(v, int) or float(v).is_integer():
        return str(int(v))
    return f"{v:g}"


def assumption_rows() -> list[AssumptionRow]:
    config = load_config(PARAMETERS_PATH)
    rows = []
    for p in config.parameters:
        if p.range is not None:
            value = f"{_fmt(p.range[0])} – {_fmt(p.range[1])}"
        elif p.value is not None:
            value = _fmt(p.value)
        else:
            value = "—"
        rows.append(
            AssumptionRow(
                name=p.name,
                value=value,
                unit=p.unit,
                tag=str(p.tag),
                source=p.source_id or "assumed",
                note=p.note,
            )
        )
    return rows
