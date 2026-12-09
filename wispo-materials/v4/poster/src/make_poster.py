#!/usr/bin/env python3
"""One command: rebuild poster.html, render the A0 PDF and the 150 dpi PNG, check the fit, run all checks.

    python -P make_poster.py            (from v4\\poster\\src)
"""
import pathlib
import subprocess
import sys

SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import render  # noqa: E402


def run(*args, cwd=SRC):
    subprocess.run([sys.executable, "-P", *args], cwd=cwd, check=True)


run("poster_final.py", *sys.argv[1:])
m = render.measure("poster")["main"]
if m["need"] > m["h"] + 0.5:
    raise SystemExit(f"STOP: content overflows the A0 page by {m['need'] - m['h']:.1f} mm")
print(f"fit OK: {m['need']:.1f} of {m['h']:.1f} mm")
run("render.py", "pdf", "poster", "../FusionMind-WISPO2026-poster-A0.pdf")
run("render.py", "png", "poster", "../FusionMind-WISPO2026-poster-A0-150dpi.png", "1.5625")
run("run_checks.py", cwd=SRC.parent / "checks")
