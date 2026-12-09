"""Static guards: no protected calls, layering, tokens-only colour, claims wording."""

from __future__ import annotations

import re
from pathlib import Path

from dashboard.backend.claims import FORBIDDEN_PHRASES, FORBIDDEN_WORDS
from dashboard.ui import theme, tokens

DASH = Path(__file__).resolve().parents[1]
CODE = [
    p for p in DASH.rglob("*.py") if "tests" not in p.parts and "design" not in p.parts
]
ASSETS = sorted((DASH / "ui" / "assets").iterdir())
# Everything a visitor can read: views, UI code and the bench's own files.
UI_TEXT = [
    *(DASH / "views").glob("*.py"),
    *(DASH / "ui").glob("*.py"),
    *ASSETS,
    DASH / "app.py",
]
# Core entry points that run or record protected work. ``page.evaluate(`` in a
# Playwright tool is a browser call, hence the "not after a dot" rule.
PROTECTED = re.compile(
    r"(?<![.\w])(evaluate|write_run|verify_ancestry)\s*\("
    r"|import[^\n]*\b(evaluate|write_run|verify_ancestry)\b"
    r"|split\s*=\s*['\"](tune|test)['\"]"
)
# Only the results loader may build a path into a tune/test folder.
TEST_PATH = re.compile(r"/\s*['\"](tune|test)['\"]|['\"](tune|test)['\"]\s*/")
HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
COLOUR_FN = re.compile(r"\b(rgb|rgba|hsl|hsla|oklch)\(")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_no_protected_operations():
    hits = [
        f"{p.name}: {m.group(0)}" for p in CODE for m in PROTECTED.finditer(_read(p))
    ]
    assert hits == []


def test_only_the_loader_builds_tune_or_test_paths():
    hits = [
        p.name for p in CODE if p.name != "results.py" and TEST_PATH.search(_read(p))
    ]
    assert hits == []
    assert TEST_PATH.search(_read(DASH / "backend" / "results.py"))


def test_backend_has_no_streamlit():
    for p in (DASH / "backend").glob("*.py"):
        assert "streamlit" not in _read(p), p.name


def test_colours_live_in_the_tokens_only():
    """R-02: no raw colour outside ui/tokens.py (CSS, HTML, JS and Python alike)."""
    files = [p for p in [*UI_TEXT, DASH / "run.py"] if p.name != "tokens.py"]
    for p in files:
        text = _read(p)
        assert not HEX.search(text), (p.name, HEX.search(text).group(0))
        assert not COLOUR_FN.search(text), p.name
    assert HEX.search(_read(DASH / "ui" / "tokens.py"))


def test_both_themes_define_the_same_tokens():
    assert set(tokens.LIGHT) == set(tokens.DARK)
    for name in tokens.THEMES:
        css = tokens.root_css(name)
        for key in tokens.LIGHT:
            assert f"--{key}:" in css
    used = set(re.findall(r"var\(--([a-z0-9-]+)", "".join(_read(p) for p in ASSETS)))
    # not tokens: "art-ground" is set where a drawing is placed, "strip" by bench.js (the Mars legend's own strip, in px)
    defined = set(re.findall(r"--([a-z0-9-]+):", tokens.root_css("light"))) | {
        "art-ground",
        "strip",
    }
    assert used <= defined, used - defined


def test_favicon_and_fonts_come_from_the_tokens():
    assert _read(DASH / "static" / "favicon.svg") == tokens.favicon_svg()
    for name in re.findall(r"fonts/([\w.-]+\.woff2)", tokens.font_css()):
        assert (DASH / "static" / "fonts" / name).is_file(), name
    licences = {p.name for p in (DASH / "static" / "fonts").glob("OFL-*.txt")}
    assert licences == {"OFL-Barlow.txt", "OFL-MartianMono.txt"}


def test_nothing_is_fetched_from_another_host():
    """Offline: no absolute address in anything the browser receives."""
    allowed = {"http://www.w3.org/2000/svg"}
    for p in [*UI_TEXT, DASH / "static" / "favicon.svg"]:
        found = set(re.findall(r"https?://[^\s\"')]+", _read(p)))
        assert found <= allowed, (p.name, found - allowed)
    assert "@import" not in theme.page_css("light")


def test_no_forbidden_wording_in_ui_text():
    """R-08: the banned phrases and words appear nowhere a visitor can read."""
    for p in UI_TEXT:
        text = _read(p).lower()
        for phrase in FORBIDDEN_PHRASES:
            assert phrase not in text, (p.name, phrase)
        for word in FORBIDDEN_WORDS:
            assert not re.search(rf"\b{re.escape(word)}\b", text), (p.name, word)
        assert "pid_fixed" not in text, p.name


def test_page_css_is_one_style_element_with_nested_kit():
    css = theme.page_css("dark")
    assert css.startswith("<style>") and css.rstrip().endswith("</style>")
    assert css.count("<style>") == 1
    assert f"{theme.SCOPE} {{" in css
    assert "color-scheme:dark" in css
    assert css.count("{") == css.count("}")


# ---- round 4: plain words, no vehicle ----------------------------------------

# Study jargon a visitor must not have to read (round 4 brief, sections 2 and 6).
JARGON = re.compile(
    r"\b(IAE|ITAE|saturat\w*|in-sample|dev|splits?|manifest\w*|payload|setpoint|settling|overshoot\w*|Python)\b",
    re.IGNORECASE,
)
GAINS = re.compile(r"\bK[pid]\b")
SENTENCE = re.compile(r"[A-Za-z]{2,} [A-Za-z]{2,}")


def _js_strings(src: str) -> list[str]:
    """Every string literal of a script (comments skipped)."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            i = src.find("\n", i)
            i = n if i < 0 else i
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
        elif c in "\"'":
            j, buf = i + 1, []
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                buf.append(src[j])
                j += 1
            out.append("".join(buf))
            i = j + 1
        else:
            i += 1
    return out


def test_the_sentences_the_bench_prints_are_plain():
    """What bench.js and sim.js can write on the screen carries no study jargon."""
    seen = 0
    for name in ("bench.js", "sim.js"):
        for text in _js_strings(_read(DASH / "ui" / "assets" / name)):
            if "<" in text or not SENTENCE.search(text):
                continue  # markup, a selector, an identifier or a number
            seen += 1
            assert not JARGON.search(text), (name, text)
            assert not GAINS.search(text), (name, text)
            assert "!" not in text, (name, text)
    assert seen > 40  # the scan really reads the sentences


def test_no_vehicle_drawing_is_left():
    """UI_RULES R-09 as amended in round 4: no drawn vehicle and no flight view."""
    from dashboard.ui import art

    assert not hasattr(art, "vehicle")
    for p in ASSETS:
        if p.suffix not in (".css", ".js", ".html"):
            continue
        text = _read(p).lower()
        for word in ("vehicle", "flight", "nozzle", "exhaust", "lander", "launch"):
            assert word not in text, (p.name, word)
    # the one craft left is the small mark in the Mars example (developer view only)
    assert "data-mission" in _read(DASH / "ui" / "assets" / "bench.html")
