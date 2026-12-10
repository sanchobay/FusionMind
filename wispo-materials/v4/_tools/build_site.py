"""Build the one-page QR site of kit v4 (dark style of poster concept A) into a folder ready for Vercel.

Usage: python build_site.py --site <folder> [--handout <pdf>] [--steps-film <mp4>] [--check-film <mp4>]

Files: index.html, fonts (with their OFL licences), media (two silent films of the lab and their first frames),
the handout PDF. Nothing is fetched from the network by the page. The folder's .vercel link is kept.
Result box: RESULT = None shows no result box (the owner asked to remove the "not run yet" box, 10 December).
After the results commit, fill RESULT from summary.json (wispo/results/RESULT-PAGE.md); the outcome is recomputed
with the project's decision rule before the page is written, and the box appears.
Code button: until CODE_OPEN is True (the repository is public) the button is not a link.
Lab button: the lab on Streamlit Cloud (LAB_URL).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import team as tm

V4 = Path(__file__).resolve().parents[1]
# canon b: Sanzhar's package of 8 December, version b (read-only); the fonts come from it. The same font files
# are in the repository (wispo-materials/sanzhar/editorial-sources/_shared-assets/fonts), used when the package is absent.
PKG = Path(r"C:\Projects\FusionMind-presentation\sanzhar-2026-12-08b\big\FusionMind-Final-Team-Review")
REPO_FONT_DIR = V4.parent / "sanzhar" / "editorial-sources" / "_shared-assets" / "fonts"
FONT_DIR = PKG / "_shared-assets" / "fonts" if (PKG / "_shared-assets" / "fonts").is_dir() else REPO_FONT_DIR
FONTS = (
    "BigShoulders-Bold.ttf", "BigShoulders-Regular.ttf", "Outfit-Regular.ttf", "Outfit-Bold.ttf",
    "GeistMono-Regular.ttf", "BigShoulders-OFL.txt", "Outfit-OFL.txt", "GeistMono-OFL.txt",
)
# the lab (dashboard/lab_app.py, light theme), recorded on 10 December: steps 1-3, and step 4 with the examples
# in dashboard/examples (v4/demo/README.md)
STEPS_FILM = V4 / "demo" / "Lab-steps-1-3.mp4"
CHECK_FILM = V4 / "demo" / "Lab-check-your-own.mp4"
HANDOUT = V4 / "handout" / "Handout-A4.pdf"
HANDOUT_NAME = "FusionMind-WISPO-handout-A4.pdf"

CODE_OPEN = False  # set True once https://github.com/sanchobay/FusionMind is public, then rebuild and redeploy
CODE_URL = "https://github.com/sanchobay/FusionMind"
LAB_URL = "https://fusionmind-lab.streamlit.app"
STATUS = ("Research prototype", "no fusion or plasma simulation", "controller tuners implemented", "experiments pending")
STANDS = (
    "Built: the simulator, the PID controller, both searches and the paired test harness. "
    "The engineering checks are recorded.",
    # canon b (Jury-Q29-Q30-EN-RU.md line 21): no claim about attempts until the operator's Form 04
    "Not yet: the rules are drafted, not frozen, and the final comparison is pending. "
    "We present no comparative result. The outcome will be reported whatever it shows.",
)
# The final comparison. None until the results commit (TRD 7.6 step 5); then copy the numbers from
# results/tier1-v1/test/<run_id>/summary.json, comparisons[block "E-P", contrast ["C", "B2"]].metrics.iae
# (wispo/results/RESULT-PAGE.md, section 1). Example of the fields, NOT a result:
# RESULT = {"outcome": "<decide(...).outcome>", "low": L, "high": U, "c": left_only_failed, "b": right_only_failed,
#           "j": both_failed, "n": n, "run_id": "<run_id>", "date": "YYYY-MM-DD", "commit": "<sha of the results commit>"}
# Filled from results/tier1-v1/test/tier1-v1__test__3b51bc7492686c36/summary.json (results commit on main, 10 December 2026):
# comparisons[block "E-P", contrast ["C", "B2"]].metrics.iae; rules frozen 10 December 2026.
RESULT: dict | None = {
    "outcome": "no practical difference",
    "low": -0.05664967950696642,
    "high": -0.02961011700048033,
    "c": 0,
    "b": 0,
    "j": 0,
    "n": 400,
    "run_id": "tier1-v1__test__3b51bc7492686c36",
    "date": "2026-12-10",
    "commit": "79662483f901cc08d9f1888605a125e11e2d45e7",
    # shown only when present
    "median": -0.04119219285418563,
    "method_medians": (("C", 4.927794265544528), ("B2", 4.965577126885637), ("B1", 6.246164876868111),
                       ("legacy_ffp", 11.701598337593575)),
}
REPO_SRC = V4.parents[1] / "src"  # the repository's src folder, for the decision rule
# headline and sentence per rule (and per reason for rule 6), the same English as RESULT-PAGE.md section 3
OUTCOME_TEXT = {
    3: (
        "C is practically superior in tracking.",
        (
            "The cross-entropy search (C) gave lower tracking error than the equal-budget grid search (B2) by more "
            "than the practical margin, and C had no more exclusive failures than B2."
        ),
    ),
    4: (
        "B2 is practically superior in tracking.",
        (
            "The equal-budget grid search (B2) gave lower tracking error than the cross-entropy search (C) by more "
            "than the practical margin, and B2 had no more exclusive failures than C. The hypothesis that C improves "
            "tracking is not supported."
        ),
    ),
    5: (
        "Practical equivalence in tracking.",
        (
            "The whole 95% interval lies inside \u00b10.5 IAE: under the preregistered rule the difference between C "
            "and B2 is too small to matter. The hypothesis that C improves tracking by a practically important amount "
            "is not supported."
        ),
    ),
    1: (
        "Inconclusive for tracking: {controllers} exceeded the 5% failure cap.",
        (
            "More than 20 of 400 cases failed for {controllers}, so by the preregistered rule no tracking claim is "
            "made. All outputs and failure diagnostics are kept."
        ),
    ),
    2: (
        "Inconclusive for tracking: the interval is not bounded.",
        (
            "An end of the 95% interval is missing or unbounded (failures push it to infinity), so the rule cannot "
            "place it against the margin."
        ),
    ),
    "6-margin": (
        "Inconclusive for tracking.",
        (
            "The 95% interval reaches or crosses the \u00b10.5 margin, so the data neither show a practically "
            "important difference nor rule one out."
        ),
    ),
    "6-failures": (
        "Inconclusive for tracking: the method ahead on error failed more often.",
        (
            "The interval is beyond the margin, but the method it favours had more cases where only it failed "
            "({c} for C, {b} for B2). The rule does not let lower error outweigh more failures."
        ),
    ),
}
GENERATED = ("index.html", HANDOUT_NAME, "fonts", "media")
# words and marks that must not appear in the visible text of the page
BANNED = re.compile(
    r"thrust|\bG[0-4]b?\b|G4-I|\bM2\b|M6-I|\bC-\d\d\b|\[S\]|\[F\]|\bT-[A-Z]{3}-\d\d\b|\bTier [12]\b|\bTRD\b|\bADR\b|"
    r"\bCEM\b|held-out|three pairs|winner|replay|both teammates|\[date|\[IAE|!|\bbetter\b|\bwins?\b",
    re.IGNORECASE,
)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def ffmpeg(tool: str = "ffmpeg") -> str | None:
    return shutil.which(tool)


def film_seconds(path: Path) -> int | None:
    probe = ffmpeg("ffprobe")
    if not probe:
        return None
    out = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return round(float(json.loads(out)["format"]["duration"]))


def copy_film(source: Path, target: Path, frame: Path) -> None:
    """Copy a film for the web (moov atom first, no metadata, same picture) and save its first second as a still."""
    tool = ffmpeg()
    if not tool:
        shutil.copyfile(source, target)
        return
    subprocess.run(
        [tool, "-v", "error", "-y", "-i", str(source), "-map", "0", "-c", "copy", "-map_metadata", "-1",
         "-movflags", "+faststart", str(target)],
        check=True,
    )
    subprocess.run(
        [tool, "-v", "error", "-y", "-ss", "1", "-i", str(source), "-frames:v", "1", "-q:v", "3", str(frame)],
        check=True,
    )


def _decide(result: dict):
    """The project's decision rule (fusionmind_devanalysis.decision, read only) applied to the result's numbers."""
    if str(REPO_SRC) not in sys.path:
        sys.path.insert(0, str(REPO_SRC))
    from fusionmind_devanalysis.decision import decide

    return decide(result["low"], result["high"], c_only=result["c"], b_only=result["b"], both=result["j"], n=result["n"])


def _bound(value) -> str:
    if isinstance(value, str):  # "-unbounded" / "+unbounded" as written by the core
        return value.replace("-", "\u2212")
    return f"{value:+.3f}".replace("-", "\u2212")


def result_section(result: dict | None) -> str:
    """The result box: nothing while RESULT is None, else the outcome with its interval, failures, run ID, date and commit."""
    if result is None:
        return ""
    need = ("outcome", "low", "high", "c", "b", "j", "n", "run_id", "date", "commit")
    missing = [k for k in need if k not in result]
    if missing:
        raise SystemExit(f"STOPPED: RESULT lacks {', '.join(missing)}")
    decision = _decide(result)
    if decision.outcome != result["outcome"]:
        raise SystemExit(f"STOPPED: RESULT says {result['outcome']!r}, the rule gives {decision.outcome!r}")
    key = decision.rule
    if key == 6:
        key = "6-failures" if "more failures" in decision.reason else "6-margin"
    names = {"cross-entropy": "C", "grid": "B2"}
    controllers = " and ".join(names[x] for x in decision.over_cap)
    head, text = (t.format(controllers=controllers, c=result["c"], b=result["b"]) for t in OUTCOME_TEXT[key])
    sha = str(result["commit"])
    commit = (f'<a href="{esc(CODE_URL)}/commit/{esc(sha)}" rel="noopener">{esc(sha[:12])}</a>' if CODE_OPEN
              else f'<span class="nw">{esc(sha[:12])}</span> (private repository)')
    median = (f"Median paired difference in IAE (C minus B2): {_bound(result['median'])}; "
              if "median" in result else "")
    methods = ""
    if result.get("method_medians"):
        methods = ("<br>Descriptive median IAE per method: "
                   + ", ".join(f"{esc(str(name))} {value:.2f}" for name, value in result["method_medians"]) + ".")
    facts = (
        median
        + f"95% interval of the median difference in IAE (C minus B2): [{_bound(result['low'])}, {_bound(result['high'])}]; "
        f"practical margin \u00b10.5."
    )
    fails = f"Failures: C only {result['c']}, B2 only {result['b']}, both {result['j']} (of {result['n']} paired cases; cap 20 per method)."
    return (
        '<section class="result" id="result" aria-label="Result">'
        f'<p class="rk">Final comparison (tracking, C \u2212 B2): {esc(head)}</p><p>{esc(text)}</p>'
        f'<p class="rf">{esc(facts)}<br>{esc(fails)}{methods}<br>Run {esc(str(result["run_id"]))}, {esc(str(result["date"]))}. '
        f"Results commit: {commit}.</p>"
        "<p class=\"rf\">One protected run on a dimensionless one-equation test bench; it says nothing about fusion hardware.</p>"
        "</section>"
    )


CSS = """
@font-face { font-family: "Display"; font-weight: 400; src: url("fonts/BigShoulders-Regular.ttf") format("truetype"); font-display: swap; }
@font-face { font-family: "Display"; font-weight: 700; src: url("fonts/BigShoulders-Bold.ttf") format("truetype"); font-display: swap; }
@font-face { font-family: "Text"; font-weight: 400; src: url("fonts/Outfit-Regular.ttf") format("truetype"); font-display: swap; }
@font-face { font-family: "Text"; font-weight: 700; src: url("fonts/Outfit-Bold.ttf") format("truetype"); font-display: swap; }
@font-face { font-family: "Mono"; font-weight: 400; src: url("fonts/GeistMono-Regular.ttf") format("truetype"); font-display: swap; }
:root { --void: #060B13; --deep: #0B1726; --line: #22384E; --text: #E9EFF5; --dim: #A6B6C6; --cyan: #4FCBDC; --orange: #F29A4E; }
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--void); color: var(--text); font: 400 17px/1.5 "Text", system-ui, sans-serif; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 18px 20px 36px; }
.strip { margin: 0; padding-bottom: 10px; border-bottom: 1px solid var(--line); font: 400 12px/1.5 "Mono", ui-monospace, monospace;
         color: var(--dim); }
.nw { white-space: nowrap; }
h1 { font: 700 clamp(68px, 18vw, 150px)/0.86 "Display", sans-serif; margin: 22px 0 8px; }
.title { font: 400 clamp(25px, 6.2vw, 42px)/1.06 "Display", sans-serif; margin: 0 0 12px; max-width: 900px; }
.sub { color: var(--dim); margin: 0 0 14px; }
.main { font-weight: 700; font-size: clamp(19px, 4.8vw, 25px); line-height: 1.28; margin: 0 0 18px; max-width: 900px; }
.status { list-style: none; margin: 0; padding: 10px 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line);
          display: flex; flex-wrap: wrap; gap: 6px 20px; font: 400 13px/1.4 "Mono", ui-monospace, monospace; }
.status i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--cyan); margin-right: 8px; }
.status .pend i { background: var(--orange); }
.actions { display: grid; gap: 12px; margin: 28px 0 0; }
.btn { display: block; position: relative; min-height: 116px; padding: 16px 18px; border: 1px solid var(--line); border-radius: 4px;
       background: var(--deep); color: var(--text); text-decoration: none; }
a.btn:hover, a.btn:focus-visible { border-color: var(--cyan); outline: none; }
a.btn:focus-visible { box-shadow: 0 0 0 2px var(--cyan); }
.btn .k { display: block; font: 700 32px/1 "Display", sans-serif; }
.btn .d { display: block; margin-top: 8px; color: var(--dim); font-size: 15px; line-height: 1.4; }
.btn .go { position: absolute; right: 18px; top: 18px; color: var(--cyan); font: 400 20px/1 "Mono", ui-monospace, monospace; }
.btn.off { border-style: dashed; }
.badge { display: inline-block; margin-top: 10px; padding: 5px 8px; background: var(--orange); color: #1A0E02;
         font: 400 12px/1 "Mono", ui-monospace, monospace; }
.soon { margin: 10px 0 0; color: var(--dim); font-size: 15px; }
.result { margin-top: 22px; padding: 16px 18px; border: 2px solid var(--cyan); border-radius: 4px; background: var(--deep); }
.result.pend { border-color: var(--orange); border-style: dashed; }
.result p { margin: 0 0 8px; max-width: 860px; }
.result .rk { font: 700 clamp(22px, 5.4vw, 30px)/1.15 "Display", sans-serif; }
.result .rf { color: var(--dim); font: 400 13px/1.6 "Mono", ui-monospace, monospace; margin: 0; }
.result a { color: var(--cyan); }
section { margin-top: 44px; }
h2 { font: 700 clamp(32px, 8vw, 46px)/1 "Display", sans-serif; margin: 0 0 14px; }
.films { display: grid; gap: 26px; }
figure { margin: 0; }
video { display: block; width: 100%; height: auto; aspect-ratio: 16 / 9; background: #000; border: 1px solid var(--line); }
figcaption { margin-top: 10px; color: var(--dim); font-size: 15px; line-height: 1.45; }
figcaption b { display: block; margin-bottom: 2px; color: var(--text); font-weight: 700; }
.stands p { margin: 0 0 10px; max-width: 760px; }
.stands b { font-weight: 700; }
.team ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 14px; }
.team li b { display: block; font-weight: 700; }
.team li span { color: var(--dim); font-size: 15px; }
footer { margin-top: 44px; padding-top: 12px; border-top: 1px solid var(--line); color: var(--dim);
         font: 400 12px/1.6 "Mono", ui-monospace, monospace; }
footer p { margin: 0 0 4px; }
@media (min-width: 760px) {
  .wrap { padding: 28px 40px 48px; }
  .team ul { grid-template-columns: repeat(3, 1fr); }
  .actions { grid-template-columns: repeat(2, 1fr); }
  .films { grid-template-columns: 1fr 1fr; }
}
"""


def build_html(team: tm.Team, steps_seconds: int | None, check_seconds: int | None,
               result: dict | None = None) -> str:
    pend = ' class="pend"'
    shown = STATUS if result is None else (*STATUS[:-1], "final comparison reported")
    status = "".join(f'<li{pend if s == "experiments pending" else ""}><i></i>{esc(s)}</li>' for s in shown)
    code_text = CODE_URL.removeprefix("https://")
    if CODE_OPEN:
        code = (f'<a class="btn" href="{esc(CODE_URL)}" rel="noopener"><span class="k">Code</span>'
                f'<span class="d">{esc(code_text)}</span><span class="go" aria-hidden="true">→</span></a>')
    else:
        code = (f'<div class="btn off" aria-disabled="true"><span class="k">Code</span>'
                f'<span class="d">{esc(code_text)}</span><span class="badge">private for now</span></div>')
    actions = (
        '<nav class="actions" aria-label="Main links">'
        f'<a class="btn" href="{esc(LAB_URL)}" rel="noopener"><span class="k">Open the lab</span>'
        '<span class="d">Try to rig a comparison and watch the judge catch it, or check your own CSV</span>'
        '<span class="go" aria-hidden="true">→</span></a>'
        f"{code}"
        '<a class="btn" href="#video"><span class="k">Demo video</span>'
        '<span class="d">The lab, steps 1 to 4, recorded on this page</span>'
        '<span class="go" aria-hidden="true">↓</span></a>'
        f'<a class="btn" href="{HANDOUT_NAME}"><span class="k">Materials</span>'
        '<span class="d">Handout, one A4 page (PDF)</span><span class="go" aria-hidden="true">→</span></a>'
        "</nav>"
    )
    steps = f" · {steps_seconds} seconds" if steps_seconds else ""
    check = f" · {check_seconds} seconds" if check_seconds else ""
    films = (
        '<section id="video"><h2>Demo video</h2><div class="films">'
        '<figure><video controls muted playsinline preload="metadata" poster="media/lab-steps.jpg">'
        '<source src="media/lab-steps.mp4" type="video/mp4"></video>'
        f"<figcaption><b>The lab, steps 1\u20133{steps}</b>Three ways to rig a comparison: more tries for one method, "
        "scoring on the cases it was tuned on, keeping only the luckiest run. The judge catches each one, and the fair "
        "re-run shows no practical difference. Then one changed byte fails the certificate check. "
        "Made-up data; not evidence.</figcaption></figure>"
        '<figure><video controls muted playsinline preload="metadata" poster="media/lab-check.jpg">'
        '<source src="media/lab-check.mp4" type="video/mp4"></video>'
        f"<figcaption><b>Step 4: check your own{check}</b>The judge reads a file of per-case errors. The fair example "
        "is FAIR; the examples with more tries for one method and with scoring on tuning data are CAUGHT, with the "
        "broken rule and the rows. Made-up data; not evidence.</figcaption></figure>"
        "</div></section>"
    )
    told = STANDS if result is None else (
        STANDS[0],
        (
            "Done: the final comparison was run once by the frozen rules. The outcome is in the box at the top, "
            "whatever it shows."
        ),
    )
    stands = "".join(
        f"<p><b>{esc(s.split(': ', 1)[0])}:</b> {esc(s.split(': ', 1)[1])}</p>" for s in told
    )
    members = "".join(
        f"<li><b>{esc(m.name)}</b><span>{esc(m.place)}"
        + (f" · {esc(m.role)}" if m.role and not m.role.startswith("[") else "")
        + "</span></li>"
        for m in team.members
    )
    ai = f"<p>{esc(team.ai_tools)}</p>" if team.ai_tools else ""
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="robots" content="noindex">'
        f'<meta name="description" content="{esc(tm.MAIN_LINE)}">'
        '<meta name="theme-color" content="#060B13">'
        f"<title>FusionMind · {esc(team.event)}</title><style>{CSS}</style></head><body><main class=\"wrap\">"
        '<p class="strip">'
        + " · ".join(f'<span class="nw">{esc(x)}</span>' for x in (team.event, f"Team {team.name}", team.team_id, team.country))
        + "</p>"
        "<h1>FusionMind</h1>"
        f'<p class="title">{esc(tm.TITLE.removeprefix("FusionMind: "))}</p>'
        f'<p class="sub">{esc(tm.SUBTITLE)}</p>'
        f'<p class="main">{esc(tm.MAIN_LINE)}</p>'
        f'<ul class="status" aria-label="Status">{status}</ul>'
        f"{result_section(result)}{actions}{films}"
        f'<section class="stands"><h2>Where it stands</h2>{stands}</section>'
        f'<section class="team"><h2>Team</h2><ul>{members}</ul></section>'
        f'<footer><p>FusionMind · research prototype · {"experiments pending" if result is None else "final comparison reported"}</p>{ai}</footer>'
        "</main></body></html>"
    )


def visible_text(page: str) -> str:
    page = re.sub(r"<style>.*?</style>", " ", page, flags=re.S)
    page = re.sub(r"<[^>]+>", " ", page)
    return html.unescape(page)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", required=True)
    parser.add_argument("--handout", default=str(HANDOUT))
    parser.add_argument("--steps-film", default=str(STEPS_FILM))
    parser.add_argument("--check-film", default=str(CHECK_FILM))
    args = parser.parse_args(argv)
    site, handout = Path(args.site), Path(args.handout)
    steps_film, check_film = Path(args.steps_film), Path(args.check_film)
    for need in (handout, steps_film, check_film, *(FONT_DIR / f for f in FONTS)):
        if not need.exists():
            print(f"STOPPED: missing {need}")
            return 1
    site.mkdir(parents=True, exist_ok=True)
    for name in GENERATED:  # remove what this script made last time; keep .vercel and anything else
        target = site / name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
    (site / "fonts").mkdir()
    (site / "media").mkdir()
    for name in FONTS:
        shutil.copyfile(FONT_DIR / name, site / "fonts" / name)
    shutil.copyfile(handout, site / HANDOUT_NAME)
    copy_film(steps_film, site / "media" / "lab-steps.mp4", site / "media" / "lab-steps.jpg")
    copy_film(check_film, site / "media" / "lab-check.mp4", site / "media" / "lab-check.jpg")

    team = tm.load()
    page = build_html(team, film_seconds(steps_film), film_seconds(check_film), RESULT)
    (site / "index.html").write_text(page, encoding="utf-8", newline="\n")
    # never upload the CLI's link folder, token files or git files
    (site / ".vercelignore").write_text(".env*\n.vercel\n.gitignore\n.vercelignore\n", encoding="utf-8", newline="\n")

    problems = sorted({m.group(0) for m in BANNED.finditer(visible_text(page))})
    links = re.findall(r'(?:href|src|poster)="([^"#][^"]*)"', page)
    missing = [x for x in links if not x.startswith("https://") and not (site / x).exists()]
    size = sum(p.stat().st_size for p in site.rglob("*") if p.is_file() and ".vercel" not in p.parts)
    print(f"site: {site} · {size / 1e6:.1f} MB · code button: {'link' if CODE_OPEN else 'private for now, not a link'}")
    print("banned words on the page:", ", ".join(problems) or "none")
    print("missing files:", ", ".join(missing) or "none")
    return 1 if problems or missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
