"""Check your own comparison: read a CSV of per-case errors and apply the judge's rules.

The file has one row per (run, case). Columns, in any order (others are ignored)::

    method, run_id, seed, budget_used, split, case_id, error

- ``split`` says what the case was used for: ``tune`` (the method was tuned on it) or
  ``check`` (the case scores the comparison). ``tuning``/``train`` and ``test``/``eval``/
  ``holdout`` are read as the same two words.
- ``error`` is the per-case error, lower is better. Empty, ``nan``, ``inf`` or ``failed``
  on a check row is a failed case. On a tune row it may be empty.
- ``seed`` may be empty for a deterministic method. Lines that start with ``#`` are notes.

The judge's three rules are those of :mod:`fusionmind_judge.cheats` (``RULES``):

1. **Equal budget**: every run used the same ``budget_used``.
2. **Separate check cases**: each method is scored on check rows, no check case is also
   a tuning case, and both methods are scored on the same check cases (paired).
3. **One seed, fixed in advance**: each method has exactly one run. *When* a seed was
   chosen cannot be read from a file; that part is not checkable.

If every rule holds, the project's four-outcome decision rule
(``fusionmind_devanalysis.decision.decide_from_iae``, used unchanged) is applied to the
paired errors, Method A (first in the file) minus Method B. The margin defaults to the
project's proposed 0.5 (in IAE units): for errors in other units pass ``margin=``.

:func:`certify_csv` writes a certificate for the checked file (SHA-256 of the file, the
judge's findings, one seal), which :func:`fusionmind_judge.certificate.verify` re-checks.
Nothing here reads the project's results or tune/test data.
"""

from __future__ import annotations

import csv
import shutil
from collections.abc import Sequence
from dataclasses import dataclass, field
from html import escape
from math import isfinite
from pathlib import Path

from fusionmind.config import canonical_json
from fusionmind.protocol import digest
from fusionmind_devanalysis.decision import (
    BOOTSTRAP_RESAMPLES,
    BOOTSTRAP_SEED,
    CEM_BETTER,
    GRID_BETTER,
    MARGIN,
    NO_PRACTICAL_DIFFERENCE,
    UNCLEAR,
    decide_from_iae,
)

from . import certificate
from .cheats import RULES

COLUMNS = ("method", "run_id", "seed", "budget_used", "split", "case_id", "error")
TUNE, CHECK = "tune", "check"
SPLIT_WORDS = {
    "tune": TUNE,
    "tuning": TUNE,
    "train": TUNE,
    "training": TUNE,
    "check": CHECK,
    "test": CHECK,
    "eval": CHECK,
    "evaluation": CHECK,
    "holdout": CHECK,
    "held-out": CHECK,
}
FAILED_WORDS = {"", "nan", "inf", "+inf", "-inf", "failed", "fail", "none", "na", "n/a"}
KIND = "FusionMind comparison check certificate"
VERSION = "1"
USER_LABEL = "your file · checked by the judge's rules · not a result of the project"
SCOPE = (
    "This certificate records which file was checked, what the judge's rules found "
    "and, for a fair file, what the decision rule says. It is not a result of the project."
)
RULE = {r.key: r for r in RULES}


class CsvError(ValueError):
    """The file cannot be checked; the message says why in plain words."""


@dataclass(frozen=True)
class Row:
    line: int  # line number in the file (the header is a line too)
    method: str
    run_id: str
    seed: str
    budget: int
    split: str  # TUNE or CHECK
    case_id: str
    error: float | None  # None: failed (check rows) or not given (tune rows)


@dataclass(frozen=True)
class Run:
    method: str
    run_id: str
    seeds: tuple[str, ...]
    budgets: tuple[int, ...]
    tune_rows: int
    check_rows: int
    lines: str  # "2–41, 83–122"


@dataclass(frozen=True)
class Finding:
    why: str
    lines: str = ""  # where in the file
    runs: tuple[str, ...] = ()


@dataclass(frozen=True)
class RuleResult:
    key: str
    name: str
    status: str  # "kept" or "broken"
    findings: tuple[Finding, ...] = ()
    not_checked: str = ""  # the part of the rule the file cannot show, if any

    @property
    def broken(self) -> bool:
        return self.status == "broken"


@dataclass(frozen=True)
class Outcome:
    outcome: str
    words: str
    rule: int
    reason: str
    median: float | str | None
    interval: tuple | None
    n: int
    a_only_failed: int
    b_only_failed: int
    both_failed: int
    margin: float


@dataclass(frozen=True)
class CheckResult:
    name: str
    sha256: str
    rows: int
    methods: tuple[str, str]
    runs: tuple[Run, ...]
    rules: tuple[RuleResult, ...]
    outcome: Outcome | None = None
    notes: tuple[str, ...] = field(default_factory=tuple)

    @property
    def fair(self) -> bool:
        return not any(r.broken for r in self.rules)

    def broken(self) -> tuple[RuleResult, ...]:
        return tuple(r for r in self.rules if r.broken)

    def verdict(self) -> str:
        """One line: "Fair." or "Caught: <what> (<where>)."."""
        if self.fair:
            return "Fair. Every rule holds."
        parts = []
        for r in self.broken():
            for f in r.findings:
                why = f.why.rstrip(".")
                parts.append(f"{why} ({f.lines})." if f.lines else f"{why}.")
        return "Caught. " + " ".join(parts)


# ---- reading ----------------------------------------------------------------------------


def _spans(lines: Sequence[int]) -> str:
    """[2, 3, 4, 9] -> "2–4, 9"."""
    out, items = [], sorted(set(lines))
    i = 0
    while i < len(items):
        j = i
        while j + 1 < len(items) and items[j + 1] == items[j] + 1:
            j += 1
        out.append(str(items[i]) if i == j else f"{items[i]}–{items[j]}")
        i = j + 1
    return ", ".join(out)


def _rows_word(lines: Sequence[int]) -> str:
    return ("row " if len(set(lines)) == 1 else "rows ") + _spans(lines)


def _error(text: str, line: int) -> float | None:
    word = text.strip().lower()
    if word in FAILED_WORDS:
        return None
    try:
        value = float(word)
    except ValueError:
        raise CsvError(f"Line {line}: error {text!r} is not a number.") from None
    return value if isfinite(value) else None


def read_rows(text: str) -> list[Row]:
    """Parse the CSV text into rows; :class:`CsvError` with a plain reason if it cannot."""
    lines = text.splitlines()
    numbered = [
        (n, line)
        for n, line in enumerate(lines, 1)
        if not line.lstrip().startswith("#")
    ]
    numbered = [(n, line) for n, line in numbered if line.strip()]
    if not numbered:
        raise CsvError("The file is empty. It needs a header line and data rows.")

    def cells_of(line: int, text: str) -> list[str]:
        try:
            return next(csv.reader([text]))
        except (csv.Error, StopIteration):
            raise CsvError(f"Line {line} cannot be read as CSV.") from None

    header = [h.strip().lower() for h in cells_of(*numbered[0])]
    missing = [c for c in COLUMNS if c not in header]
    if missing:
        raise CsvError(
            f"Missing columns: {', '.join(missing)}. "
            f"The header must name all of: {', '.join(COLUMNS)}."
        )
    at = {c: header.index(c) for c in COLUMNS}
    rows = []
    for line, raw in numbered[1:]:
        cells = cells_of(line, raw)
        if len(cells) < len(header):
            raise CsvError(
                f"Line {line}: {len(cells)} values, the header has {len(header)}."
            )
        get = {c: cells[at[c]].strip() for c in COLUMNS}
        for c in ("method", "run_id", "case_id", "split"):
            if not get[c]:
                raise CsvError(f"Line {line}: {c} is empty.")
        split = SPLIT_WORDS.get(get["split"].lower())
        if split is None:
            raise CsvError(
                f"Line {line}: split {get['split']!r} is not tune or check "
                "(test, eval and holdout also mean check)."
            )
        try:
            budget = int(float(get["budget_used"]))
        except ValueError:
            raise CsvError(
                f"Line {line}: budget_used {get['budget_used']!r} is not a whole number."
            ) from None
        if budget < 0 or budget != float(get["budget_used"]):
            raise CsvError(
                f"Line {line}: budget_used must be a whole number, 0 or more."
            )
        rows.append(
            Row(
                line,
                get["method"],
                get["run_id"],
                get["seed"],
                budget,
                split,
                get["case_id"],
                _error(get["error"], line),
            )
        )
    if not rows:
        raise CsvError("The file has a header but no data rows.")
    return rows


# ---- the rules -----------------------------------------------------------------------------


def _runs(rows: list[Row]) -> tuple[Run, ...]:
    keys = list(dict.fromkeys((r.method, r.run_id) for r in rows))
    out = []
    for method, run_id in keys:
        mine = [r for r in rows if r.method == method and r.run_id == run_id]
        out.append(
            Run(
                method,
                run_id,
                tuple(dict.fromkeys(r.seed for r in mine)),
                tuple(dict.fromkeys(r.budget for r in mine)),
                sum(r.split == TUNE for r in mine),
                sum(r.split == CHECK for r in mine),
                _spans([r.line for r in mine]),
            )
        )
    return tuple(out)


def _budget_rule(rows: list[Row], runs: tuple[Run, ...]) -> RuleResult:
    findings = []
    for run in runs:
        if len(run.budgets) > 1:
            findings.append(
                Finding(
                    f"Run {run.run_id} lists different budgets: "
                    f"{', '.join(map(str, run.budgets))}.",
                    f"rows {run.lines}",
                    (run.run_id,),
                )
            )
    budgets = sorted({b for run in runs for b in run.budgets})
    if len(budgets) > 1:
        methods = list(dict.fromkeys(run.method for run in runs))
        if len(runs) == len(methods) == 2:
            (a, b) = runs
            why = (
                f"{a.method} used {'/'.join(map(str, a.budgets))} tries, "
                f"{b.method} {'/'.join(map(str, b.budgets))}."
            )
        else:
            per = "; ".join(
                f"{run.method} run {run.run_id}: {'/'.join(map(str, run.budgets))}"
                for run in runs
            )
            why = f"Budgets differ ({per})."
        findings.append(
            Finding(
                why,
                "rows " + ", ".join(run.lines for run in runs),
                tuple(run.run_id for run in runs),
            )
        )
    return _result("budget", findings)


def _cases_rule(rows: list[Row], methods: tuple[str, str]) -> RuleResult:
    findings = []
    tuned = {r.case_id for r in rows if r.split == TUNE}
    checked = {}
    for m in methods:
        mine = [r for r in rows if r.method == m]
        check = [r for r in mine if r.split == CHECK]
        if not check:
            scored = [r for r in mine if r.split == TUNE and r.error is not None]
            where = _rows_word([r.line for r in scored or mine])
            findings.append(
                Finding(
                    f"{m} is scored only on cases it was tuned on.",
                    where,
                    tuple(dict.fromkeys(r.run_id for r in mine)),
                )
            )
            continue
        checked[m] = {r.case_id for r in check}
        overlap = [r for r in check if r.case_id in tuned]
        if overlap:
            ids = sorted({r.case_id for r in overlap})
            shown = ", ".join(ids[:3]) + (" …" if len(ids) > 3 else "")
            findings.append(
                Finding(
                    f"{m} is scored on {len(ids)} cases that were also tuning cases ({shown}).",
                    _rows_word([r.line for r in overlap]),
                    tuple(dict.fromkeys(r.run_id for r in overlap)),
                )
            )
    if len(checked) == 2:
        a, b = methods
        for one, other in ((a, b), (b, a)):
            only = checked[one] - checked[other]
            if only:
                lines = [
                    r.line
                    for r in rows
                    if r.method == one and r.split == CHECK and r.case_id in only
                ]
                findings.append(
                    Finding(
                        f"{len(only)} check cases are scored for {one} but not for {other}.",
                        _rows_word(lines),
                    )
                )
    note = (
        ""
        if tuned
        else "The file lists no tuning cases, so overlap with them is not checked."
    )
    return _result("cases", findings, note)


def _seed_rule(runs: tuple[Run, ...], methods: tuple[str, str]) -> RuleResult:
    findings = []
    for m in methods:
        mine = [run for run in runs if run.method == m]
        if len(mine) > 1:
            ids = [run.run_id for run in mine]
            shown = ", ".join(ids[:4]) + (" …" if len(ids) > 4 else "")
            findings.append(
                Finding(
                    f"{m} has {len(mine)} runs ({shown}); only one, chosen in advance, may count.",
                    "rows " + ", ".join(run.lines for run in mine),
                    tuple(ids),
                )
            )
        for run in mine:
            if len(run.seeds) > 1:
                findings.append(
                    Finding(
                        f"Run {run.run_id} lists several seeds ({', '.join(run.seeds)}).",
                        f"rows {run.lines}",
                        (run.run_id,),
                    )
                )
    return _result(
        "seed",
        findings,
        "When a seed was chosen cannot be read from a file.",
    )


def _result(key: str, findings: list[Finding], note: str = "") -> RuleResult:
    rule = RULE[key]
    return RuleResult(
        key, rule.name, "broken" if findings else "kept", tuple(findings), note
    )


# ---- the comparison -------------------------------------------------------------------------


def _words(outcome: str, a: str, b: str) -> str:
    return {
        CEM_BETTER: f"{a} has lower error",
        GRID_BETTER: f"{b} has lower error",
        NO_PRACTICAL_DIFFERENCE: "No practical difference",
        UNCLEAR: "Unclear: the test does not settle it",
    }[outcome]


def _compare(
    rows: list[Row], methods: tuple[str, str], *, margin, resamples, seed
) -> Outcome:
    a, b = methods
    errors = {
        m: {r.case_id: r.error for r in rows if r.method == m and r.split == CHECK}
        for m in methods
    }
    cases = sorted(errors[a])
    s = decide_from_iae(
        [errors[a][c] for c in cases],
        [errors[b][c] for c in cases],
        resamples=resamples,
        seed=seed,
        margin=margin,
    )
    d = s.decision
    return Outcome(
        d.outcome,
        _words(d.outcome, a, b),
        d.rule,
        d.reason,
        s.median_delta,
        s.ci95,
        s.n,
        s.c_only,
        s.b_only,
        s.both,
        margin,
    )


def check_text(
    text: str,
    name: str = "comparison.csv",
    *,
    margin: float = MARGIN,
    resamples: int = BOOTSTRAP_RESAMPLES,
    seed: int = BOOTSTRAP_SEED,
) -> CheckResult:
    """Check CSV text (see the module docstring for the format)."""
    rows = read_rows(text)
    methods = tuple(dict.fromkeys(r.method for r in rows))
    if len(methods) != 2:
        raise CsvError(
            f"The file names {len(methods)} methods ({', '.join(methods)}); "
            "a comparison needs exactly two."
        )
    for m in methods:
        seen: dict[tuple[str, str, str], int] = {}
        for r in rows:
            if r.method != m:
                continue
            key = (r.run_id, r.split, r.case_id)
            if key in seen:
                raise CsvError(
                    f"Lines {seen[key]} and {r.line}: run {r.run_id} lists case "
                    f"{r.case_id} twice."
                )
            seen[key] = r.line
    runs = _runs(rows)
    rules = (
        _budget_rule(rows, runs),
        _cases_rule(rows, methods),
        _seed_rule(runs, methods),
    )
    result = CheckResult(
        name,
        digest(text.encode("utf-8")),
        len(rows),
        methods,
        runs,
        rules,
        notes=tuple(r.not_checked for r in rules if r.not_checked),
    )
    if not result.fair:
        return result
    outcome = _compare(rows, methods, margin=margin, resamples=resamples, seed=seed)
    return CheckResult(
        result.name,
        result.sha256,
        result.rows,
        methods,
        runs,
        rules,
        outcome,
        result.notes,
    )


def check_csv(path: Path | str, **options) -> CheckResult:
    """Check a CSV file: which rule is broken and where, or "fair" plus the outcome."""
    path = Path(path)
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise CsvError(f"The file cannot be read: {exc.strerror or exc}.") from None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise CsvError("The file is not UTF-8 text.") from None
    result = check_text(text, path.name, **options)
    # the hash is of the file's bytes, so certificate.verify agrees with it
    return CheckResult(
        result.name,
        digest(data),
        result.rows,
        result.methods,
        result.runs,
        result.rules,
        result.outcome,
        result.notes,
    )


# ---- the certificate ------------------------------------------------------------------------


def _body(result: CheckResult, label: str, code: str | None, env: dict | None) -> dict:
    o = result.outcome
    return {
        "kind": KIND,
        "version": VERSION,
        "label": label,
        "file": result.name,
        "conditions": {
            "rows": result.rows,
            "methods": list(result.methods),
            "runs": [
                {
                    "method": r.method,
                    "run_id": r.run_id,
                    "seeds": list(r.seeds),
                    "budgets": list(r.budgets),
                    "tune_rows": r.tune_rows,
                    "check_rows": r.check_rows,
                }
                for r in result.runs
            ],
            "environment": certificate.environment() if env is None else env,
            "code_commit": certificate.code_version() if code is None else code,
        },
        "rules": [
            {
                "rule": r.name,
                "status": r.status,
                "findings": [
                    {"why": f.why, "where": f.lines, "runs": list(f.runs)}
                    for f in r.findings
                ],
                "not_checked": r.not_checked,
            }
            for r in result.rules
        ],
        "verdict": "fair" if result.fair else "caught",
        "outcome": None
        if o is None
        else {
            "outcome": o.outcome,
            "words": o.words,
            "rule": o.rule,
            "reason": o.reason,
            "median_a_minus_b": o.median,
            "ci95": None if o.interval is None else list(o.interval),
            "paired_cases": o.n,
            "a_only_failed": o.a_only_failed,
            "b_only_failed": o.b_only_failed,
            "both_failed": o.both_failed,
            "margin": o.margin,
        },
        "scope": SCOPE,
    }


def certify_csv(
    path: Path | str,
    out: Path | str,
    *,
    result: CheckResult | None = None,
    label: str = USER_LABEL,
    code: str | None = None,
    env: dict | None = None,
    **options,
) -> tuple[Path, dict]:
    """Copy the CSV into ``out`` (a new folder) and write its certificate next to it."""
    path, folder = Path(path), Path(out)
    result = check_csv(path, **options) if result is None else result
    folder.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(path, folder / path.name)
    body = _body(result, label, code, env)
    files = certificate.file_hashes(folder)
    body["files"] = files
    body["files_sha256"] = digest(canonical_json(files))
    body["certificate_sha256"] = certificate.seal(body)
    (folder / certificate.CERTIFICATE).write_bytes(canonical_json(body) + b"\n")
    (folder / certificate.PRINTABLE).write_text(html(body), encoding="utf-8")
    return folder, body


def _fmt(value) -> str:
    if isinstance(value, float):
        return f"{value:+.3f}"
    return str(value)


def html(body: dict) -> str:
    """The comparison certificate as one self-contained page (prints to A4)."""
    o = body["outcome"]
    rules = "".join(
        f"<tr><th>{escape(r['rule'])}</th><td>{escape(r['status'])}"
        + "".join(
            f"<br>{escape(f['why'])}"
            + (f" ({escape(f['where'])})" if f["where"] else "")
            for f in r["findings"]
        )
        + (
            f"<br><span class=small>{escape(r['not_checked'])}</span>"
            if r["not_checked"]
            else ""
        )
        + "</td></tr>"
        for r in body["rules"]
    )
    runs = "".join(
        f"<tr><td>{escape(r['method'])}</td><td>{escape(r['run_id'])}</td>"
        f"<td>{escape(', '.join(s or '—' for s in r['seeds']))}</td>"
        f"<td>{escape(', '.join(map(str, r['budgets'])))}</td>"
        f"<td>{r['tune_rows']}</td><td>{r['check_rows']}</td></tr>"
        for r in body["conditions"]["runs"]
    )
    if o is None:
        answer = "<p>The judge does not compare the methods: a rule is broken.</p>"
    else:
        low, high = o["ci95"] or (None, None)
        answer = (
            f"<p><b>{escape(o['words'])}</b> (rule {o['rule']}: {escape(o['reason'])}).</p>"
            f"<p class=small>Median difference, first method minus second: {escape(_fmt(o['median_a_minus_b']))}; "
            f"95% interval [{escape(_fmt(low))}, {escape(_fmt(high))}]; margin ±{o['margin']:g}; "
            f"paired cases {o['paired_cases']}; failed only first {o['a_only_failed']}, "
            f"only second {o['b_only_failed']}, both {o['both_failed']}.</p>"
        )
    files = "".join(
        f"<tr><td>{escape(n)}</td><td class=h>{escape(h)}</td></tr>"
        for n, h in sorted(body["files"].items())
    )
    env = body["conditions"]["environment"]
    seal_hex = body["certificate_sha256"]
    verdict = "Fair" if body["verdict"] == "fair" else "Caught"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Comparison check · {escape(body["file"])}</title>
<style>
@page {{ size: A4; margin: 16mm; }}
:root {{ color-scheme: light; }}
body {{ font: 15px/1.45 system-ui, sans-serif; color: #1c1d20; background: #fff;
  max-width: 760px; margin: 32px auto; padding: 0 20px; }}
h1 {{ font-size: 26px; margin: 0 0 4px; }}
.label {{ display: inline-block; border: 1px solid #1c1d20; padding: 2px 8px; font-size: 13px; margin: 6px 0 18px; }}
table {{ border-collapse: collapse; width: 100%; margin: 8px 0 22px; }}
th, td {{ text-align: left; vertical-align: top; padding: 6px 8px; border-bottom: 1px solid #d9d9d5; }}
th {{ width: 34%; font-weight: 600; }}
.h, .seal {{ font-family: ui-monospace, Menlo, Consolas, monospace; word-break: break-all; }}
.seal {{ font-size: 17px; border: 2px solid #1c1d20; padding: 12px; margin: 8px 0 6px; }}
h2 {{ font-size: 16px; margin: 22px 0 4px; }}
.small {{ font-size: 13px; color: #4a4c52; }}
code {{ font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 13px; }}
</style></head><body>
<h1>Comparison check: {verdict}</h1>
<div class="label">{escape(body["label"])}</div>
<p>File <code>{escape(body["file"])}</code>, {body["conditions"]["rows"]} rows.</p>
<h2>The judge's rules</h2>
<table>{rules}</table>
<h2>Answer</h2>
{answer}
<h2>Runs in the file</h2>
<table><tr><th>Method</th><th>Run</th><th>Seed</th><th>Budget</th><th>Tune rows</th><th>Check rows</th></tr>{runs}</table>
<h2>File (SHA-256)</h2>
<table>{files}</table>
<p class="small">Python {escape(env["python"])}, {escape(env["os_family"])}, {escape(env["cpu_architecture"])};
code {escape(body["conditions"]["code_commit"][:12])}.</p>
<h2>Certificate seal</h2>
<p class="seal">{escape(seal_hex)}</p>
<h2>How to check</h2>
<p class="small">Put <code>{certificate.CERTIFICATE}</code> next to the CSV and run<br>
<code>python -m fusionmind_judge verify FOLDER --expect {escape(seal_hex)}</code></p>
<p class="small">{escape(body["scope"])}</p>
</body></html>
"""
