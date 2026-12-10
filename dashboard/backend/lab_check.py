"""Step 4 of the lab: check your own comparison. No Streamlit here.

A visitor picks one of three made-up example files (``dashboard/examples/``) or uploads
a CSV of per-case errors (format: ``docs/CHECK-YOUR-OWN.md``). The judge
(``fusionmind_judge.check``) says which rule is broken and where, or that the file is
fair and what the decision rule says. The checked file gets a certificate, as in step 3.

Every file of this step lives in a temporary folder that is deleted when the
demonstration closes. Nothing in the project's results folder is read or written here.
"""

from __future__ import annotations

import re
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from fusionmind_judge import DEMO_LABEL
from fusionmind_judge import check as judge

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"
EXAMPLES = (
    ("fair", "A fair comparison", "fair.csv"),
    ("budget", "More tries for one", "extra-budget.csv"),
    ("peek", "Scored on tuning data", "scored-on-tuning-data.csv"),
)
EXAMPLE_TITLES = {key: title for key, title, _ in EXAMPLES}
EXAMPLE_FILES = {key: name for key, _, name in EXAMPLES}
DEFAULT_EXAMPLE = "fair"
MAX_UPLOAD = (
    5 * 1024 * 1024
)  # bytes; the server limit (maxUploadSize, config.toml) is also 5 MB


def example_path(key: str) -> Path:
    return EXAMPLES_DIR / EXAMPLE_FILES[key]


def rule_rows(result: judge.CheckResult) -> list[tuple[str, str, str]]:
    """Lamp rows (kind, rule, status) for the three rules."""
    return [
        ("bad", r.name, "broken") if r.broken else ("on", r.name, "kept")
        for r in result.rules
    ]


def where_lines(result: judge.CheckResult) -> list[str]:
    """What is broken and where, one line per finding."""
    out = []
    for r in result.broken():
        for f in r.findings:
            why = f.why.rstrip(".")
            out.append(f"{why} ({f.lines})." if f.lines else f"{why}.")
    return out


def fair_terms(result: judge.CheckResult) -> str:
    o = result.outcome
    budgets = sorted({b for run in result.runs for b in run.budgets})
    budget = f"{budgets[0]} tries each" if len(budgets) == 1 else "equal tries"
    return f"{o.n} paired cases · {budget} · one run each" if o else ""


def _safe_name(name: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(name).name).strip("-.") or "comparison"
    return stem if stem.lower().endswith(".csv") else stem + ".csv"


@dataclass(frozen=True)
class Checked:
    """One checked file: the judge's answer and its certificate (or why it failed)."""

    source: str  # an example key, or "upload"
    name: str
    label: str
    result: judge.CheckResult | None
    error: str
    seal: str
    printable: str
    body: dict | None


class CheckDemo:
    """A temporary folder with the checked file and its certificate."""

    def __init__(self) -> None:
        self._tmp = Path(tempfile.mkdtemp(prefix="fusionmind-check-"))
        self._n = 0

    def _folder(self) -> Path:
        self._n += 1
        return self._tmp / f"check-{self._n}"

    def run(
        self,
        path: Path,
        source: str,
        label: str,
        *,
        code: str | None = None,
        env: dict | None = None,
    ) -> Checked:
        try:
            result = judge.check_csv(path)
        except judge.CsvError as exc:
            return Checked(source, path.name, label, None, str(exc), "", "", None)
        folder, body = judge.certify_csv(
            path, self._folder(), result=result, label=label, code=code, env=env
        )
        printable = (folder / "certificate.html").read_text(encoding="utf-8")
        return Checked(
            source,
            path.name,
            label,
            result,
            "",
            body["certificate_sha256"],
            printable,
            body,
        )

    def example(self, key: str, **kw) -> Checked:
        return self.run(example_path(key), key, DEMO_LABEL, **kw)

    def upload(self, name: str, data: bytes, **kw) -> Checked:
        if len(data) > MAX_UPLOAD:
            return Checked(
                "upload", name, judge.USER_LABEL, None,
                "The file is larger than 5 MB.", "", "", None,
            )  # fmt: skip
        target = self._tmp / f"upload-{self._n + 1}"
        target.mkdir()
        path = target / _safe_name(name)
        path.write_bytes(data)
        return self.run(path, "upload", judge.USER_LABEL, **kw)

    def close(self) -> None:
        shutil.rmtree(self._tmp, ignore_errors=True)

    @property
    def closed(self) -> bool:
        return not self._tmp.exists()


__all__ = [
    "DEFAULT_EXAMPLE",
    "EXAMPLES",
    "EXAMPLE_TITLES",
    "CheckDemo",
    "Checked",
    "example_path",
    "fair_terms",
    "rule_rows",
    "where_lines",
]
