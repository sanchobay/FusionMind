"""Check certificate for a practice run of any tuner plugged in through the open bench.

A certificate states who was run and under which conditions, lists the SHA-256 of
every file the run wrote, and seals itself with one more SHA-256. :func:`verify`
re-checks all of it and names every file that changed, went missing or was added.

The hashing is the project's own: ``fusionmind.protocol.digest`` (SHA-256 of the
bytes) over ``fusionmind.config.canonical_json`` (ADR-011), as in the run manifests
of the core package. The core is only imported, never changed.

A certificate is made from practice (dev split) cases only, through
``fusionmind_openbench.run_bench``. It holds no comparison of tuners and no number
of the project's planned comparison. Its label is the open bench's label.

The certificate seal (``certificate_sha256``) protects the certificate against an
edit. Someone who rewrites a file *and* every hash in the certificate makes a new,
self-consistent certificate with a different seal. So the seal must be compared
with the one you were given (printed, or shown when the run was made):
``verify(folder, expected=...)``.
"""

from __future__ import annotations

import json
import platform
import subprocess
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from html import escape
from pathlib import Path

from fusionmind.config import canonical_json
from fusionmind.protocol import digest
from fusionmind.runtime import POLICY, verification_environment
from fusionmind_openbench import LABEL as BENCH_LABEL
from fusionmind_openbench import REGISTRY, run_bench
from fusionmind_openbench.runner import BenchReport, output_folder

KIND = "FusionMind check certificate"
VERSION = "1"
CERTIFICATE = "certificate.json"
PRINTABLE = "certificate.html"
OWN_FILES = (CERTIFICATE, PRINTABLE)
SPLIT = "dev (practice cases only)"
SCOPE = (
    "This certificate shows which files a practice run produced and under which "
    "conditions. It does not rank tuners and it is not a result of the project."
)
EXPLORATORY = {
    "exploratory_bayes": "exploratory · dev · not evidence",
}


def ensure_examples() -> None:
    """Register the exploratory Bayesian tuner with the open bench, once.

    It is the example of a method plugged in from outside the bench.
    """
    from fusionmind_exploratory.bayes import BayesSearch

    if BayesSearch.name not in REGISTRY.names():
        REGISTRY.register(BayesSearch)


def environment() -> dict:
    """The fingerprint of the numerical environment (core function, read only)."""
    full = verification_environment()
    return {
        "policy": full.get("policy", POLICY),
        "fingerprint_sha256": digest(canonical_json(full)),
        "python": platform.python_version(),
        "os_family": full.get("os_family", platform.system()),
        "cpu_architecture": full.get("cpu_architecture", platform.machine().lower()),
    }


def code_version(root: Path | None = None) -> str:
    """The checked-out commit, or "unknown" outside a Git checkout (read-only Git)."""
    root = Path(__file__).resolve().parents[2] if root is None else Path(root)
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            check=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return out.stdout.strip() or "unknown"


def file_hashes(folder: Path, names: Sequence[str] | None = None) -> dict[str, str]:
    """SHA-256 of every run file in ``folder`` (the certificate's own files left out)."""
    folder = Path(folder)
    if names is None:
        names = sorted(
            p.name for p in folder.iterdir() if p.is_file() and p.name not in OWN_FILES
        )
    return {name: digest((folder / name).read_bytes()) for name in sorted(names)}


def seal(body: dict) -> str:
    """The certificate's own hash: SHA-256 of its canonical JSON without the seal."""
    rest = {key: value for key, value in body.items() if key != "certificate_sha256"}
    return digest(canonical_json(rest))


def label_for(method: str) -> str:
    return EXPLORATORY.get(method, BENCH_LABEL)


def issue(
    folder: Path,
    report: BenchReport,
    method: str,
    *,
    code: str | None = None,
    env: dict | None = None,
) -> dict:
    """Write ``certificate.json`` and ``certificate.html`` for a written bench run."""
    folder = Path(folder)
    files = file_hashes(folder)
    body = {
        "kind": KIND,
        "version": VERSION,
        "label": label_for(method),
        "method": method,
        "conditions": {
            "split": SPLIT,
            "budget_candidates": report.budget,
            "seed": report.seed,
            "practice_cases": len(report.input_hashes),
            "practice_cases_sha256": digest(canonical_json(list(report.input_hashes))),
            "bounds": asdict(report.bounds),
            "verification_policy": POLICY,
            "environment": environment() if env is None else env,
            "code_commit": code_version() if code is None else code,
        },
        "files": files,
        "files_sha256": digest(canonical_json(files)),
        "scope": SCOPE,
    }
    body["certificate_sha256"] = seal(body)
    (folder / CERTIFICATE).write_bytes(canonical_json(body) + b"\n")
    (folder / PRINTABLE).write_text(html(body), encoding="utf-8")
    return body


def certify(
    method: str,
    *,
    budget: int,
    seed: int,
    out: Path | None = None,
    code: str | None = None,
    env: dict | None = None,
) -> tuple[Path, dict]:
    """Run one tuner on the practice cases, write its files and its certificate."""
    ensure_examples()
    report = run_bench([method], budget=budget, seed=seed)
    folder = report.write(output_folder(out) if out is not None else None)
    return folder, issue(folder, report, method, code=code, env=env)


@dataclass(frozen=True)
class FileCheck:
    name: str
    state: str  # "ok", "changed", "missing" or "added"


@dataclass(frozen=True)
class Check:
    """The answer of :func:`verify`."""

    readable: bool
    seal_ok: bool
    expected_ok: bool | None  # None when no expected seal was given
    files: tuple[FileCheck, ...]
    problem: str = ""

    @property
    def ok(self) -> bool:
        return (
            self.readable
            and self.seal_ok
            and self.expected_ok is not False
            and all(f.state == "ok" for f in self.files)
        )

    def wrong(self) -> tuple[FileCheck, ...]:
        return tuple(f for f in self.files if f.state != "ok")

    def lines(self) -> list[str]:
        """The answer in plain words, one line per finding."""
        if not self.readable:
            return [f"The certificate cannot be read: {self.problem}"]
        out = []
        if not self.seal_ok:
            out.append(
                "The certificate was edited: its seal does not match its contents."
            )
        if self.expected_ok is False:
            out.append(
                "The certificate is not the one you were given: a different seal."
            )
        words = {
            "changed": "changed since the certificate was made",
            "missing": "missing",
            "added": "not listed in the certificate",
        }
        out += [f"{f.name}: {words[f.state]}." for f in self.wrong()]
        return out or ["Every file matches the certificate."]


def verify(folder: Path, *, expected: str | None = None) -> Check:
    """Re-check a certified folder; name every file that does not match."""
    folder = Path(folder)
    try:
        body = json.loads((folder / CERTIFICATE).read_bytes())
        listed = body["files"]
        if not isinstance(listed, dict):
            raise TypeError("files is not a table")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return Check(False, False, None, (), f"{type(exc).__name__}: {exc}")
    seal_ok = body.get("certificate_sha256") == seal(body) and body.get(
        "files_sha256"
    ) == digest(canonical_json(listed))
    expected_ok = None
    if expected is not None:
        expected_ok = body.get("certificate_sha256") == expected.strip().lower()
    checks = []
    for name in sorted(listed):
        path = folder / name
        if not path.is_file():
            checks.append(FileCheck(name, "missing"))
        elif digest(path.read_bytes()) != listed[name]:
            checks.append(FileCheck(name, "changed"))
        else:
            checks.append(FileCheck(name, "ok"))
    for path in sorted(folder.iterdir()):
        if path.name not in listed and path.name not in OWN_FILES:
            checks.append(FileCheck(path.name, "added"))
    return Check(True, seal_ok, expected_ok, tuple(checks))


def flip_one_byte(path: Path, position: int = -2) -> None:
    """Change one byte of a file (for the demonstration): its case flips, or a digit moves."""
    data = bytearray(Path(path).read_bytes())
    if not data:
        raise ValueError("cannot change a byte of an empty file")
    i = position % len(data)
    b = data[i]
    if 65 <= b <= 90 or 97 <= b <= 122:
        data[i] = b ^ 0x20
    elif 48 <= b <= 57:
        data[i] = 48 + (b - 48 + 1) % 10
    else:
        data[i] = b ^ 0x01
    Path(path).write_bytes(bytes(data))


def short(digest_hex: str) -> str:
    return f"{digest_hex[:8]}…{digest_hex[-8:]}"


def html(body: dict) -> str:
    """The certificate as one self-contained page; it prints to A4 from any browser."""
    c = body["conditions"]
    env = c["environment"]
    bounds = c["bounds"]
    lower, upper = bounds["lower"], bounds["upper"]
    box = ", ".join(
        f"{k} {lower[k]:g}–{upper[k]:g}" for k in ("Kp", "Ki", "Kd") if k in lower
    )
    rows = [
        ("Method", body["method"]),
        ("Cases", f"{c['practice_cases']} practice cases ({c['split']})"),
        ("Budget", f"{c['budget_candidates']} candidates"),
        ("Seed", str(c["seed"])),
        ("Search box", box),
        ("Verification policy", c["verification_policy"]),
        (
            "Environment",
            (
                f"Python {env['python']}, {env['os_family']}, {env['cpu_architecture']}; "
                f"fingerprint {short(env['fingerprint_sha256'])}"
            ),
        ),
        ("Code version", c["code_commit"]),
        ("Practice cases hash", short(c["practice_cases_sha256"])),
    ]
    facts = "".join(
        f"<tr><th>{escape(k)}</th><td>{escape(str(v))}</td></tr>" for k, v in rows
    )
    files = "".join(
        f"<tr><td>{escape(name)}</td><td class=h>{escape(h)}</td></tr>"
        for name, h in sorted(body["files"].items())
    )
    seal_hex = body["certificate_sha256"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Check certificate · {escape(body["method"])}</title>
<style>
@page {{ size: A4; margin: 16mm; }}
:root {{ color-scheme: light; }}
body {{ font: 15px/1.45 system-ui, sans-serif; color: #1c1d20; background: #fff;
  max-width: 760px; margin: 32px auto; padding: 0 20px; }}
h1 {{ font-size: 26px; margin: 0 0 4px; letter-spacing: -0.01em; }}
.label {{ display: inline-block; border: 1px solid #1c1d20; padding: 2px 8px;
  font-size: 13px; margin: 6px 0 18px; }}
table {{ border-collapse: collapse; width: 100%; margin: 8px 0 22px; }}
th, td {{ text-align: left; vertical-align: top; padding: 6px 8px;
  border-bottom: 1px solid #d9d9d5; }}
th {{ width: 34%; font-weight: 600; }}
.h, .seal {{ font-family: ui-monospace, Menlo, Consolas, monospace; word-break: break-all; }}
.seal {{ font-size: 17px; border: 2px solid #1c1d20; padding: 12px; margin: 8px 0 6px; }}
h2 {{ font-size: 16px; margin: 22px 0 4px; }}
.small {{ font-size: 13px; color: #4a4c52; }}
code {{ font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 13px; }}
</style></head><body>
<h1>Check certificate</h1>
<div class="label">{escape(body["label"])}</div>
<table>{facts}</table>
<h2>Files of the run (SHA-256)</h2>
<table>{files}</table>
<p class="small">All files together: <span class="h">{escape(body["files_sha256"])}</span></p>
<h2>Certificate seal</h2>
<p class="seal">{escape(seal_hex)}</p>
<p class="small">Keep this seal. A certificate whose seal differs is not this one.</p>
<h2>How to check</h2>
<p class="small">Put this page's <code>{CERTIFICATE}</code> next to the run's files and run<br>
<code>python -m fusionmind_judge verify FOLDER --expect {escape(seal_hex)}</code><br>
Any changed, missing or added file, or any edit of the certificate, is named.</p>
<p class="small">{escape(body["scope"])}</p>
</body></html>
"""
