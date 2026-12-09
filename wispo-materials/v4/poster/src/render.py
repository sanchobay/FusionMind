#!/usr/bin/env python3
"""Render poster HTML files with headless Chrome.

  python -P render.py measure sketch-a          -> prints layout measurements (mm)
  python -P render.py png sketch-a out.png 1    -> PNG at a device scale factor (1 = 96 dpi, 1.5625 = 150 dpi)
  python -P render.py pdf poster out.pdf        -> vector PDF, A0 page from the CSS @page rule

Names are HTML files in this folder without the extension.
"""
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile

SRC = pathlib.Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = pathlib.Path(tempfile.gettempdir()) / "fm-poster-chrome-profile"
WIN = "3179,4494"  # 841 x 1189 mm in CSS px (96 px per inch)


def _base():
    return [CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            f"--user-data-dir={PROFILE}", "--allow-file-access-from-files", "--hide-scrollbars",
            "--disable-extensions", "--virtual-time-budget=12000", f"--window-size={WIN}"]


def url(name):
    return (SRC / f"{name}.html").as_uri()


def measure(name):
    r = subprocess.run(_base() + ["--force-device-scale-factor=1", "--dump-dom", url(name)],
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    m = re.search(r'data-measure="([^"]*)"', r.stdout)
    if not m:
        raise SystemExit("no measurement found; stderr:\n" + r.stderr[-2000:])
    return json.loads(html.unescape(m.group(1)))


def png(name, out, scale=1.0):
    out = pathlib.Path(out).resolve()
    subprocess.run(_base() + [f"--force-device-scale-factor={scale}", f"--screenshot={out}", url(name)],
                   capture_output=True, timeout=300, check=True)
    try:  # record the print resolution (96 dpi x scale; 1.5625 -> 150 dpi) without touching the pixels
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(out) as im:
            im.load()
            im.save(out, dpi=(96 * scale, 96 * scale), optimize=True)
    except ImportError:
        pass
    return out


def pdf(name, out):
    out = pathlib.Path(out).resolve()
    subprocess.run(_base() + ["--no-pdf-header-footer", "--generate-pdf-document-outline",
                              f"--print-to-pdf={out}", url(name)],
                   capture_output=True, timeout=300, check=True)
    return out


if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "measure":
        print(json.dumps(measure(name), indent=1))
    elif cmd == "png":
        print(png(name, sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1.0))
    elif cmd == "pdf":
        print(pdf(name, sys.argv[3]))
