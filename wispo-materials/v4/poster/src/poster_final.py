#!/usr/bin/env python3
"""FusionMind · WISPO 2026 · final A0 poster (portrait, 841 x 1189 mm).

Layout: chosen sketch C (organizer template, Guideline p. 14) with the 4-column grid of sketch A.
Text and numbers: Sanzhar's 8 December package, as corrected in the brief (see ../STATUS-poster.md).

    python -P poster_final.py            # writes poster.html next to this file
    python -P poster_final.py --logos --ai-note --out _switch-test   # preview the two team switches
    python -P render.py pdf poster ../FusionMind-WISPO2026-poster-A0.pdf
    python -P render.py png poster ../FusionMind-WISPO2026-poster-A0-150dpi.png 1.5625

Every figure is drawn here as SVG with 1 user unit = 1 mm at print size.
"""
import html as H
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build as B  # noqa: E402
from build import pt, math_inline, rich, eqn, stext, arrow_defs, svg_wrap

SRC = B.SRC
P = dict(B.LIGHT)
P["bar"] = "#1B1D22"

# Switches -------------------------------------------------------------------
COUNTRY = "Kazakhstan"                      # country-of-origin line under the flag ("" hides it)
FLAG_FILE = "assets/flag-kazakhstan.svg"     # public domain, Wikimedia Commons (see STATUS-poster.md)
QR_FILE = "assets/fusionmind-qr.svg"         # copied unchanged from v4\qr\; None shows the empty QR-SLOT frame
# Team decisions (both off as instructed; see STATUS-poster.md, open questions)
LOGOS_FROM_PACKAGE = False   # True: WISPO and ISS logo files from Sanzhar's package go into the two slots
EVENT_LOGO = "assets/wispo-2026-event-logo.png"   # copied unchanged from sanzhar-2026-12-08b\..\_shared-assets
ORG_LOGO = "assets/iss-organizer-logo.png"        # same source; only 340 x 145 px, about 100 dpi at 84 mm
LOGO_DIR = "assets/logos"    # put event-logo.svg|png and organizer-logo.svg|png here; they win over the switch
AI_NOTE = False              # True: adds the canon footer line below; the brief allows "AI" only in the title
AI_NOTE_TEXT = "AI-tool use is disclosed in the manuscript."

# Geometry (mm) --------------------------------------------------------------
PAGE_W, PAGE_H = 841.0, 1189.0
M_TOP, M_SIDE, M_BOT = 14.0, 20.0, 12.0
G = 16.0                      # column gutter
BAR = 3.0                     # template separator bars
WC = PAGE_W - 2 * M_SIDE      # 801
COL = (WC - 3 * G) / 4        # 188.25
W2 = 2 * COL + G
W3 = 3 * COL + 2 * G
LOGO_W = 92.0
QR = 74.0                     # QR square including its 4-module quiet zone; the code itself is 37/45 of it

# Text -------------------------------------------------------------------------
TITLE_LINES = ["FusionMind: AI-Driven Optimization and",
               "Intelligent Control of Fusion Propulsion",
               "Systems for Deep Space Exploration"]
assert " ".join(TITLE_LINES) == B.TITLE
# Names and affiliations exactly as in sanzhar-2026-12-08b\small\Publication-v3\TEAM-ROSTER.md
TEAM = [("Sanzhar Kuralbay", 1), ("Turatbek Yelzhan", 1), ("Mukhametkaliev Akhmad", 2)]
AFFIL = {1: "National School of Physics and Mathematics, Almaty, Kazakhstan", 2: "Innoverse, Taldykorgan, Kazakhstan"}
TEAM_ID = "KAZ-WISPO-2026-0001"
TEAM_META = ["Team FusionMind", f"Team ID {TEAM_ID}", "Supervisor: None"]

# New canon (sanzhar-2026-12-08b\big\FusionMind-Final-Team-Review): poster concepts A/B and 03-Manuscript
TEST_LINE = ("The planned test asks whether any reduction in tracking error meets the decision rule, "
             "which also accounts for failures. The comparison is pending.")
MODEL_H = "Simplified one-state model · state update at step $k$"
DEFS = [("x", "dimensionless state; the controller sees it plus measurement noise"),
        ("u_{eff}", "clipped command, delayed by $d ≥ 0$ integer steps"),
        ("α,K", "speed of response ($0 < α ≤ 1$) and gain ($K > 0$)"),
        ("w", "disturbance")]
CHECKS_NOTE = "They test the infrastructure, not which search tracks better."
STATUS_ROWS = [
    ("Simulator, PID, both tuners and evaluation harness", "Implemented and exercised in engineering checks", False),
    ("Foundational engineering approvals", "Recorded", False),
    ("Simulation-core acceptance and infrastructure exhibition acceptance", "Formal acceptance and sign-off pending", True),
    ("Research protocol approval, controller-settings freeze approval and held-out comparison", "Pending", True),
]
# Conclusion: 03-Manuscript section 6 ("described above" -> "stated in Section 3", "which is pending" added)
CONCL = ("The simulator, PID controller, tuners and evaluation harness are implemented. The engineering "
         "checks demonstrate specific repeatability and file verification behaviors under the conditions "
         "stated in Section 3. A comparative tracking conclusion depends on the preregistered held-out "
         "evaluation, which is pending.")
# Limitations: Concept B conclusion, second paragraph, verbatim
LIMITS = ("Plasma, reactor, nozzle, thrust, hardware and energy modeling are outside scope. Physical modeling "
          "and hardware evidence are future work. Someone with the relevant files or seeds could bypass the "
          "safeguards, so operator discipline, recorded attempts and teammate review matter.")
# Limits of the repeat checks: Concept B, Data and discussion, after the legacy demo, verbatim
REPEAT_NOTE = ("Exact repeats cover the exercised synthetic fixtures on one Mac and macOS build. Full "
               "operating-system restoration and cross-platform repeatability remain undemonstrated.")
ASK = ["to run the offline legacy demo", "how the budgets are matched", "why failures stay in the score",
       "what the file check can and cannot detect"]

# 03-Manuscript abstract, first sentence, verbatim (also the first expansion of PID on the poster)
ABSTRACT_LEAD = ("FusionMind provides a dimensionless benchmark for comparing cross-entropy search and grid "
                 "search as ways to tune the same proportional–integral–derivative (PID) controller.")
QUESTION = ("Can cross-entropy search find PID settings with lower tracking error than a grid "
            "search with <em>the same budget</em>, when both are judged on simulated cases "
            "<em>they have not seen</em>?")
SCOPE = ("The registered title names the long-term research direction. This study covers a single "
         "dimensionless feedback equation and simulates no plasma, reactor or physical engine.")
FIG1_CAP = ("<b>Figure 1.</b> One-state feedback loop. The PID controller uses the error, the "
            "accumulated error and a filtered derivative; the command is clipped, then delayed by "
            "$d$ steps. Disturbance $w[k]$ enters the model; the noisy measurement returns to the PID.")
CONTROLLER = ("Both searches tune the same PID controller (Figure 1). The nominal-model internal model "
              "control (IMC) PID is a supporting reference based on [1].")
FAILED = "Failed episodes consume budget and give the candidate an infinite score."
FIG2_CAP = ("<b>Figure 2.</b> Two searches tune the same PID. Grid search scores a fixed set of gain "
            "combinations. Cross-entropy search scores sampled gains and refits its sampling distribution "
            "to the top-ranked candidates [2]. Schematic of the search principles · two gains shown · not data.")
SCORE_TXT = ("Integrated absolute tracking error over the full episode; lower means less tracking "
             "error. $dt$ is the sampling interval, $r$ the target and $y$ the true state before each update.")
CONTRAST_TXT = ("The planned primary contrast is cross-entropy (CE) IAE minus grid-search IAE on each "
                "reserved pair $i$.")
FAIL_TXT = ("The lower median summarizes all paired differences under the defined failure treatment. "
            "Failures stay in the report with paired and per-controller counts and a bootstrap interval. "
            "The reviewed preregistration will fix the decision rule before the comparison.")
FIG3_CAP = ("<b>Figure 3.</b> Planned workflow · protected steps pending. Now: harness implemented, "
            "engineering checks recorded; the current position is before step 1.")
FIG4_CAP = ("<b>Figure 4.</b> Legacy demo · illustrative · not evidence. The shaded interval is a "
            "temporary disturbance. The solid response dips below the dashed target and returns toward it.")


# ----------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------

def fig1(W, p, uid="f1"):
    f_t, f_s, f_sig, f_n = pt(24), pt(20), pt(25), pt(19.5)
    ink, ink2, acc = p["ink"], p["ink2"], p["accent"]
    top, bh = 22.0, 40.0
    in_w = 0.078 * W
    pid_w, g, clip_w, mod_w = 0.245 * W, 0.088 * W, 0.205 * W, 0.2 * W
    x_pid = in_w
    x_clip = x_pid + pid_w + g
    x_mod = x_clip + clip_w + g
    x_end = x_mod + mod_w
    yc = top + bh / 2
    y_fb = top + bh + 14
    Hh = y_fb + 18
    sw = 0.6
    b = [arrow_defs(uid, {"k": ink, "g": ink2})]
    b.append(f'<rect x="{x_pid:.2f}" y="{top}" width="{pid_w:.2f}" height="{bh}" fill="{p["tint"]}" stroke="{acc}" stroke-width="0.9"/>')
    for x, w in ((x_clip, clip_w), (x_mod, mod_w)):
        b.append(f'<rect x="{x:.2f}" y="{top}" width="{w:.2f}" height="{bh}" fill="{p["paper"]}" stroke="{ink}" stroke-width="{sw}"/>')
    rows = [(x_pid, pid_w, "PID controller", "error · accumulated error ·", "filtered derivative"),
            (x_clip, clip_w, "Clip and delay", "clip the command,", "then delay $d$ steps"),
            (x_mod, mod_w, "One-state model", "state update,", "equation (1)")]
    for x, w, t1, t2, t3 in rows:
        cx = x + w / 2
        b.append(stext(cx, top + 13.5, t1, f_t, ink, "middle", 700))
        b.append(stext(cx, top + 24.5, t2, f_s, ink2, "middle"))
        b.append(stext(cx, top + 32.5, t3, f_s, ink2, "middle"))
    b.append(f'<line x1="0" y1="{yc:.2f}" x2="{x_pid - 0.7:.2f}" y2="{yc:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext(1, yc - 3.4, "$r[k]$", f_sig, ink))
    b.append(stext(1, yc + 9.0, "target", f_n, ink2))
    for x1, x2, lab in ((x_pid + pid_w, x_clip, "$u[k]$"), (x_clip + clip_w, x_mod, "$u_{eff}[k]$")):
        b.append(f'<line x1="{x1:.2f}" y1="{yc:.2f}" x2="{x2 - 0.7:.2f}" y2="{yc:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
        b.append(stext((x1 + x2) / 2, yc - 3.4, lab, f_sig, ink, "middle"))
    x_node = x_end + (W - x_end) * 0.46
    b.append(f'<line x1="{x_end:.2f}" y1="{yc:.2f}" x2="{W - 0.7:.2f}" y2="{yc:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext((x_end + W) / 2 + 1.5, yc - 3.4, "$x[k]$", f_sig, ink, "middle"))
    b.append(f'<circle cx="{x_node:.2f}" cy="{yc:.2f}" r="1.4" fill="{ink}"/>')
    xd = x_mod + mod_w / 2
    b.append(f'<line x1="{xd:.2f}" y1="1.5" x2="{xd:.2f}" y2="{top - 0.7}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext(xd - 3, 8.5, "disturbance $w[k]$", f_n, ink2, "end"))
    xa, xb, yb = x_clip + clip_w * 0.3, x_pid + pid_w * 0.7, top - 8.5
    b.append(f'<path d="M{xa:.2f},{top} L{xa:.2f},{yb:.2f} L{xb:.2f},{yb:.2f} L{xb:.2f},{top - 0.7:.2f}" fill="none" stroke="{ink2}" stroke-width="0.5" stroke-dasharray="2.4 1.7" marker-end="url(#{uid}-g)"/>')
    b.append(stext((xa + xb) / 2, yb - 3.2, "back-calculation: applied − requested", f_n, ink2, "middle"))
    xn = x_clip + clip_w / 2
    xp = x_pid + pid_w / 2
    b.append(f'<path d="M{x_node:.2f},{yc:.2f} L{x_node:.2f},{y_fb:.2f} L{xn + 4.4:.2f},{y_fb:.2f}" fill="none" stroke="{ink}" stroke-width="{sw}"/>')
    b.append(f'<circle cx="{xn:.2f}" cy="{y_fb:.2f}" r="4.4" fill="{p["paper"]}" stroke="{ink}" stroke-width="{sw}"/>')
    b.append(f'<path d="M{xn - 2.5:.2f},{y_fb:.2f} h5 M{xn:.2f},{y_fb - 2.5:.2f} v5" stroke="{ink}" stroke-width="0.5"/>')
    b.append(f'<path d="M{xn - 4.4:.2f},{y_fb:.2f} L{xp:.2f},{y_fb:.2f} L{xp:.2f},{top + bh + 0.7:.2f}" fill="none" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(f'<line x1="{xn:.2f}" y1="{y_fb + 16.5:.2f}" x2="{xn:.2f}" y2="{y_fb + 5.1:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext(xn + 3.5, y_fb + 14.5, "measurement noise", f_n, ink2))
    b.append(stext((xp + xn) / 2, y_fb - 3.2, "noisy measurement returns to the PID", f_n, ink2, "middle"))
    return svg_wrap(W, Hh, "".join(b), "Figure 1: one-state feedback loop")


def _gauss(rng):
    return sum(rng.random() for _ in range(6)) - 3.0


def fig2_panel(kind, S, p, uid, Hp=84.0):
    f_n = pt(19)
    ink, ink2, acc, mute = p["ink"], p["ink2"], p["accent"], p["mute"]
    lab = 8.5
    x0, y0, w = lab, 1.0, S - lab - 0.5
    inset = 5.5
    bx, by, bw, bh = x0 + inset, y0 + inset, w - 2 * inset, Hp - 2 * inset
    r = 1.55
    b = [arrow_defs(uid, {"a": acc})]
    b.append(f'<rect x="{x0:.2f}" y="{y0}" width="{w:.2f}" height="{Hp:.2f}" fill="{p["paper"]}" stroke="{ink}" stroke-width="0.5"/>')
    b.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" fill="none" stroke="{mute}" stroke-width="0.35" stroke-dasharray="1.6 1.4"/>')
    b.append(stext(x0 + w / 2, y0 + Hp + 7.4, "gain 1", f_n, ink2, "middle"))
    gx, gy = lab / 2 + 1.6, y0 + Hp / 2
    b.append(f'<text x="{gx:.2f}" y="{gy:.2f}" font-size="{f_n:.2f}" fill="{ink2}" text-anchor="middle" '
             f'transform="rotate(-90 {gx:.2f} {gy:.2f})"><tspan class="t">gain 2</tspan></text>')
    ly = y0 + Hp + 16.5
    if kind == "grid":
        for i in range(6):
            for j in range(6):
                b.append(f'<circle cx="{bx + bw * (i + 0.5) / 6:.2f}" cy="{by + bh * (j + 0.5) / 6:.2f}" r="{r}" fill="{ink}"/>')
        b.append(f'<circle cx="{x0 + 1.6:.2f}" cy="{ly - 2.1:.2f}" r="{r}" fill="{ink}"/>')
        b.append(stext(x0 + 5, ly, "fixed grid, each point scored once", f_n, ink2))
    else:
        rng = random.Random(20261208)
        rounds = [((0.50, 0.50), (0.25, 0.26)), ((0.63, 0.39), (0.12, 0.13)), ((0.71, 0.31), (0.05, 0.055))]
        styles = [dict(fill=p["paper"], stroke=ink2), dict(fill=mute, stroke=mute), dict(fill=acc, stroke=acc)]
        centers = []
        for k, ((mx, my), (sx, sy)) in enumerate(rounds):
            cx, cy = bx + mx * bw, by + my * bh
            centers.append((cx, cy))
            dash = ' stroke-dasharray="2 1.5"' if k < 2 else ""
            b.append(f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{2 * sx * bw:.2f}" ry="{2 * sy * bh:.2f}" fill="none" '
                     f'stroke="{styles[k]["stroke"]}" stroke-width="0.45"{dash}/>')
            for _ in range(12):
                px = min(max(mx + _gauss(rng) * sx, 0.03), 0.97)
                py = min(max(my + _gauss(rng) * sy, 0.03), 0.97)
                b.append(f'<circle cx="{bx + px * bw:.2f}" cy="{by + py * bh:.2f}" r="{r}" fill="{styles[k]["fill"]}" '
                         f'stroke="{styles[k]["stroke"]}" stroke-width="0.45"/>')
        (c1, c2, c3) = centers
        b.append(f'<path d="M{c1[0]:.2f},{c1[1]:.2f} L{c2[0]:.2f},{c2[1]:.2f} L{c3[0]:.2f},{c3[1]:.2f}" fill="none" '
                 f'stroke="{acc}" stroke-width="0.65" marker-end="url(#{uid}-a)"/>')
        lx = x0
        for k, name in enumerate(["early round", "later round", "last round"]):
            b.append(f'<circle cx="{lx + 1.6:.2f}" cy="{ly - 2.1:.2f}" r="{r}" fill="{styles[k]["fill"]}" '
                     f'stroke="{styles[k]["stroke"]}" stroke-width="0.45"/>')
            b.append(stext(lx + 5, ly, name, f_n, ink2))
            lx += 5 + len(name) * f_n * 0.5 + 6
    return svg_wrap(S, y0 + Hp + 19, "".join(b), f"Figure 2 panel: {kind} search, schematic")


def fig3(W, p, uid="f3"):
    f_t, f_n = pt(22), pt(19.5)
    ink, ink2, acc, pend = p["ink"], p["ink2"], p["accent"], p["pendLine"]
    names = ["Freeze rules", "Tune", "Freeze gains", "Held-out test", "Verify and report"]
    yb = 7.0                  # bracket over the protected steps
    y = yb + 16.0             # row of step circles
    x0 = 150.0
    x5 = W - 44.0
    step = (x5 - x0) / 4
    b = [arrow_defs(uid, {"a": acc})]
    b.append(f'<line x1="5" y1="{y}" x2="{x0 - 8:.2f}" y2="{y}" stroke="{acc}" stroke-width="1.2"/>')
    b.append(f'<line x1="{x0 - 8:.2f}" y1="{y}" x2="{x5:.2f}" y2="{y}" stroke="{pend}" stroke-width="0.65" stroke-dasharray="2.6 1.8"/>')
    b.append(f'<circle cx="5" cy="{y}" r="4.8" fill="{acc}"/>')
    b.append(stext(0, y + 15.5, "Now", f_t, acc, "start", 700))
    b.append(f'<path d="M{x0 - 8:.2f},{yb + 4:.2f} L{x0 - 8:.2f},{yb:.2f} L{x5 + 8:.2f},{yb:.2f} L{x5 + 8:.2f},{yb + 4:.2f}" '
             f'fill="none" stroke="{pend}" stroke-width="0.5"/>')
    b.append(f'<rect x="{(x0 + x5) / 2 - 48:.2f}" y="{yb - 4.2:.2f}" width="96" height="8.8" fill="{p["paper"]}"/>')
    b.append(stext((x0 + x5) / 2, yb + 2.4, "protected steps · pending", f_n, p["pend"], "middle", 700))
    for k, nme in enumerate(names):
        x = x0 + k * step
        b.append(f'<circle cx="{x:.2f}" cy="{y}" r="6.6" fill="{p["paper"]}" stroke="{pend}" stroke-width="0.75"/>')
        b.append(stext(x, y + 2.9, str(k + 1), pt(21), p["pend"], "middle", 700))
        b.append(stext(x, y + 15.5, nme, f_t, ink, "middle", 700))
    return svg_wrap(W, y + 19, "".join(b), "Figure 3: planned workflow")


def flag_svg(w):
    raw = (SRC / FLAG_FILE).read_text(encoding="utf-8")
    raw = re.sub(r'\s+xmlns:v="[^"]*"', "", raw)
    raw = re.sub(r'id="([A-F])"', r'id="kz\1"', raw)
    raw = re.sub(r'xlink:href="#([A-F])"', r'xlink:href="#kz\1"', raw)
    raw = raw.replace('width="1000" height="500"',
                      f'viewBox="0 0 1000 500" width="{w:.1f}mm" height="{w / 2:.1f}mm" role="img" '
                      'aria-label="Flag of Kazakhstan"', 1)
    return raw


def qr_svg(size):
    raw = (SRC / QR_FILE).read_text(encoding="utf-8")
    raw = raw.replace('width="450" height="450"',
                      f'width="{size:.1f}mm" height="{size:.1f}mm" role="img" '
                      'aria-label="QR code: code, demo video and materials"', 1)
    return raw


# ----------------------------------------------------------------------------
# Blocks
# ----------------------------------------------------------------------------

# Recommendation as four protocol steps (Concept B / brief recommendation text, split into steps, wording kept)
REC_STEPS = ["Freeze the rules before tuning.", "Lock the gains before the reserved test.", "Record every attempt.",
             "Report the paired tracking difference, uncertainty and failure counts under the frozen decision rule."]


def _user_logo(stem):
    for ext in ("svg", "png"):
        if (SRC / LOGO_DIR / f"{stem}.{ext}").exists():
            return f"{LOGO_DIR}/{stem}.{ext}"
    return None


def logo_cell(slot_id, label, extra, path, stem=""):
    user = _user_logo(stem) if stem else None
    if user:
        return f'<div class="logo-img" id="{slot_id}"><img src="{user}" alt="{label}"></div>'
    if LOGOS_FROM_PACKAGE:
        return f'<div class="logo-img" id="{slot_id}"><img src="{path}" alt="{label}"></div>'
    return f'<div class="logo-slot" id="{slot_id}"><b>{label}</b>{extra}</div>'


def sec_h(no, name):
    n = f'<span class="no">{no}</span>' if no else ""
    return f'<h2 class="sec-h">{n}{name}</h2>'


def defs_html():
    def sym(s):
        if s == "α,K":
            return f'{math_inline("α")}<span class="mrm">,</span>&#8201;{math_inline("K")}'
        return math_inline(s)
    rows = "".join(f'<dt>{sym(s)}</dt><dd>{rich(d)}</dd>' for s, d in DEFS)
    return f'<dl class="defs">{rows}</dl>'


def unfair_table():
    rows = "".join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a, b in B.UNFAIR)
    return ('<table class="tbl"><thead><tr><th>A search could win by…</th>'
            '<th>The benchmark’s answer</th></tr></thead><tbody>' + rows + '</tbody></table>')


def status_table():
    rows = []
    for a, b, pending in STATUS_ROWS:
        cls = ' class="pend"' if pending else ""
        rows.append(f'<tr><td>{a}</td><td{cls}>{b}</td></tr>')
    return ('<table class="tbl"><thead><tr><th>Stage</th><th>Status</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table>')


def checks_html():
    nw = '<span class="nw">SHA-256</span>'
    cells = "".join(f'<div class="check"><div class="n">{n}<span class="u">{u}</span></div>'
                    f'<p>{t.replace("SHA-256", nw)}</p></div>'
                    for n, u, t in B.CHECKS)
    return f'<div class="checks">{cells}</div>'


def qr_block():
    inner = qr_svg(QR) if QR_FILE else '<div class="qz"><span>QR-SLOT</span><small>file pending</small></div>'
    meta = "".join(f"<li>{m}</li>" for m in TEAM_META)
    return (f'<div class="qr-slot" id="QR-SLOT" data-layer="QR-SLOT">{inner}</div>'
            f'<div class="qrside"><p class="qrcap">{B.QR_CAPTION}</p><ul class="meta">{meta}</ul></div>')


# ----------------------------------------------------------------------------
# CSS
# ----------------------------------------------------------------------------
FONTS = """
@font-face { font-family: "Text"; src: url("fonts/InstrumentSans-Regular.ttf"); font-weight: 400; font-style: normal; }
@font-face { font-family: "Text"; src: url("fonts/InstrumentSans-Bold.ttf"); font-weight: 700; font-style: normal; }
@font-face { font-family: "Text"; src: url("fonts/InstrumentSans-Italic.ttf"); font-weight: 400; font-style: italic; }
@font-face { font-family: "KMain"; src: url("fonts/KaTeX_Main-Regular.ttf"); }
@font-face { font-family: "KMath"; src: url("fonts/KaTeX_Math-Italic.ttf"); }
@font-face { font-family: "KSize1"; src: url("fonts/KaTeX_Size1-Regular.ttf"); }
@font-face { font-family: "KSize2"; src: url("fonts/KaTeX_Size2-Regular.ttf"); }
@font-face { font-family: "KTT"; src: url("fonts/KaTeX_Typewriter-Regular.ttf"); }
"""


def css():
    v = B.theme_vars(P, f' --tf: "Text"; --qr: {QR}mm;')
    return v + f"""
body {{ font-size: 24pt; line-height: 1.3; }}
.page {{ padding: {M_TOP}mm {M_SIDE}mm {M_BOT}mm; }}
/* ---- top band: event logo | flag · country · title | organizer logo ---- */
.top {{ display: grid; grid-template-columns: {LOGO_W}mm {BAR}mm 1fr {BAR}mm {LOGO_W}mm;
  border-top: {BAR}mm solid var(--bar); border-bottom: {BAR}mm solid var(--bar); }}
.top .vbar {{ background: var(--bar); }}
.logo-cell {{ display: flex; align-items: center; justify-content: center; }}
.logo-slot {{ width: 72mm; height: 72mm; border: .45mm dashed var(--rule); display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; color: var(--mute); font-size: 17pt; line-height: 1.25; }}
.logo-slot b {{ color: var(--ink2); font-weight: 700; }}
.logo-img {{ width: 84mm; height: 72mm; display: flex; align-items: center; justify-content: center; }}
.logo-img img {{ display: block; max-width: 84mm; max-height: 60mm; }}
.ainote {{ font-size: 18pt; line-height: 1.3; color: var(--ink2); margin-top: 3mm; }}
.centre {{ padding: 5mm 4mm 5mm; display: flex; flex-direction: column; align-items: center; text-align: center; }}
.flag svg {{ display: block; }}
.country {{ font-size: 23pt; line-height: 1; font-weight: 700; letter-spacing: .24em; text-transform: uppercase; color: var(--ink);
  margin-top: 2.8mm; padding: 0 0 2.4mm .24em; border-bottom: .5mm solid var(--ink); }}
h1.title {{ font-size: 90pt; line-height: 1.0; font-weight: 700; letter-spacing: -.017em; margin-top: 4mm; }}
h1.title span {{ display: block; white-space: nowrap; }}
.subtitle {{ font-size: 30pt; line-height: 1.2; font-style: italic; color: var(--ink2); margin-top: 3mm; }}
/* ---- strip under the band ---- */
.strip {{ text-align: center; padding-top: 5.5mm; }}
.lead {{ font-size: 40pt; line-height: 1.12; font-weight: 700; color: var(--accent); letter-spacing: -.006em; }}
.status {{ font-size: 24pt; margin-top: 2.6mm; }}
.team {{ font-size: 24pt; margin-top: 1mm; }}
.team .aff {{ color: var(--ink2); font-size: 21pt; }}
.team sup {{ font-size: 18pt; line-height: 0; vertical-align: .42em; }}
.team .sep, .status .sep {{ color: var(--mute); }}
/* ---- main grid ---- */
main {{ flex: 1; min-height: 0; display: grid; grid-template-columns: repeat(4, {COL:.3f}mm); column-gap: {G}mm;
  grid-template-rows: auto minmax(auto, 1fr) auto minmax(auto, 1fr) auto auto auto auto; overflow: hidden; }}
.hbar {{ grid-column: 1 / -1; height: {BAR}mm; background: var(--bar); margin: 5mm 0; }}
.hbar.c13 {{ grid-column: 1 / 4; margin: 4.5mm 0; }}
.vb {{ position: relative; }}
.vb::before {{ content: ""; position: absolute; left: -{G / 2 + BAR / 2:.2f}mm; top: -5mm; bottom: -5mm; width: {BAR}mm; background: var(--bar); }}
.qrblock.vb::before {{ bottom: 0; }}
.sec-h {{ font-size: 46pt; line-height: 1; font-weight: 700; letter-spacing: -.012em; margin: 0 0 5mm; display: flex; align-items: baseline; gap: 4mm; }}
.sec-h .no {{ font-size: .62em; color: var(--accent); }}
h3 {{ font-size: 27pt; line-height: 1.15; font-weight: 700; margin: 0 0 2mm; }}
h4 {{ font-size: 23pt; line-height: 1.15; font-weight: 700; margin: 0 0 1.5mm; }}
p + p {{ margin-top: 2.5mm; }}
.cap {{ font-size: 20pt; line-height: 1.27; color: var(--ink2); margin-top: 2.5mm; }}
.cap b {{ color: var(--ink); }}
.tcap {{ font-size: 20pt; line-height: 1.27; color: var(--ink2); margin: 0 0 1.5mm; }}
.tcap b {{ color: var(--ink); }}
figure {{ margin: 0; }}
/* tables */
.tbl {{ font-size: 21pt; line-height: 1.24; }}
.tbl th {{ border-top: .8mm solid var(--ink); border-bottom: .4mm solid var(--ink); padding: 1.6mm 3mm 1.4mm 0; font-size: 19pt; color: var(--ink2); }}
.tbl td {{ border-bottom: .3mm solid var(--hair); padding: 1.9mm 3mm 1.9mm 0; }}
.tbl tr:last-child td {{ border-bottom: .8mm solid var(--ink); }}
/* introduction */
.kicker {{ font-size: 20pt; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--accent); margin-bottom: 2mm; }}
.question {{ font-size: 42pt; line-height: 1.13; font-weight: 700; letter-spacing: -.006em; margin-bottom: 5mm; }}
.alead {{ margin-bottom: 5.5mm; }}
.intro .test {{ font-style: italic; margin-top: 3mm; }}
.intro .tcap {{ margin-top: 8mm; }}
.intro .tbl {{ font-size: 22pt; margin-bottom: 5mm; }}
.intro, .concl {{ display: flex; flex-direction: column; }}
.scope {{ margin-top: auto; padding-top: 3.5mm; border-top: .4mm solid var(--rule); color: var(--ink2); }}
.nw {{ white-space: nowrap; }}
/* math keeps its regular weight inside bold headings (LaTeX convention); no synthetic bold glyphs in the PDF */
.math, .math * {{ font-weight: 400; font-synthesis: none; }}
/* method */
.method {{ display: grid; grid-template-columns: repeat(3, {COL:.3f}mm); column-gap: {G}mm; row-gap: 6mm; align-content: start; }}
.method > .sec-h {{ grid-column: 1 / 4; margin-bottom: 0; }}
.s3 {{ grid-column: 1 / 4; }} .s12 {{ grid-column: 1 / 3; }} .s3c {{ grid-column: 3; }}
.eqn .eq {{ font-size: 40pt; }}
.eqn {{ margin: 1mm 0 2mm; }}
.m4 .eqn .eq {{ font-size: 34pt; }}
.defs {{ display: grid; grid-template-columns: auto 1fr; column-gap: 4mm; row-gap: .6mm; font-size: 22pt;
  line-height: 1.25; align-items: baseline; }}
.defs dt {{ text-align: right; }} .defs dt .math {{ font-size: 1.15em; }}
.defs dd {{ color: var(--ink2); padding-right: 7mm; }}
.f2grid {{ display: grid; grid-template-columns: repeat(3, {COL:.3f}mm); column-gap: {G}mm; align-items: start; }}
.held ul {{ list-style: none; font-size: 22pt; line-height: 1.25; }}
.held li {{ padding-left: 6.5mm; position: relative; margin-top: 1.6mm; }}
.held li::before {{ content: ""; position: absolute; left: 0; top: 3.5mm; width: 3mm; height: 3mm; background: var(--accent); }}
.held .same {{ font-size: 19pt; color: var(--ink2); margin-top: 3mm; padding-top: 2mm; border-top: .4mm solid var(--rule); }}
.m4 {{ display: grid; grid-template-columns: repeat(3, {COL:.3f}mm); column-gap: {G}mm; }}
/* data */
.data {{ display: grid; grid-template-columns: repeat(3, {COL:.3f}mm); column-gap: {G}mm; row-gap: 6mm; align-content: start; }}
.data > .sec-h {{ grid-column: 1 / 4; margin-bottom: 0; }}
.checks {{ grid-column: 1 / 4; display: grid; grid-template-columns: repeat(4, 1fr); column-gap: 11mm; }}
.check {{ border-top: .8mm solid var(--accent); padding-top: 2.2mm; }}
.check .n {{ font-size: 72pt; font-weight: 700; line-height: .95; color: var(--accent); letter-spacing: -.02em; }}
.check .u {{ font-size: 25pt; font-weight: 700; color: var(--ink); margin-left: 2.5mm; letter-spacing: 0; }}
.check p {{ font-size: 21pt; line-height: 1.26; margin-top: 2mm; }}
.repnote {{ font-size: 21pt; line-height: 1.27; color: var(--ink2); margin-top: 4mm; }}
.repnote b {{ color: var(--ink); }}
.checknote {{ font-size: 21pt; font-style: italic; color: var(--ink2); margin-top: 1mm; }}
.drow {{ grid-column: 1 / 4; display: grid; grid-template-columns: 240mm 1fr; column-gap: {G}mm; align-items: start; }}
.legacy .tag {{ display: inline-block; background: var(--pendFill); color: var(--pend); font-weight: 700; font-size: 18pt; padding: .9mm 2.6mm; margin-bottom: 2mm; }}
.legacy img {{ display: block; width: 240mm; border: .3mm solid var(--hair); }}
.tt {{ font-family: "KTT"; font-size: .98em; }}
/* conclusion */
.concl .lead-c {{ font-size: 25pt; line-height: 1.3; }}
.concl h3 {{ margin-top: 7mm; }}
.ask {{ margin-top: auto; padding-top: 3.5mm; border-top: .4mm solid var(--rule); }}
.ask ul {{ list-style: none; font-size: 22pt; line-height: 1.25; }}
.ask li {{ padding-left: 7.5mm; position: relative; margin-top: 1.2mm; }}
.ask li::before {{ content: "→"; position: absolute; left: 0; color: var(--accent); font-weight: 700; }}
/* bottom bands */
.band3 {{ grid-column: 1 / 4; display: grid; grid-template-columns: repeat(3, {COL:.3f}mm); column-gap: {G}mm; align-items: start; }}
.band3 > .sec-h {{ margin: 0; }}
.rec p {{ font-size: 24pt; }}
.band3 p + p {{ margin-top: 0; }}
.rec .sec-h {{ margin-bottom: 3mm; }}
.steps {{ list-style: none; font-size: 25pt; line-height: 1.25; }}
.steps li {{ display: grid; grid-template-columns: 11mm 1fr; margin-top: 2.2mm; }}
.steps li:first-child {{ margin-top: 0; }}
.steps .sn {{ font-size: 30pt; font-weight: 700; line-height: 1.05; color: var(--accent); }}
.apph {{ margin-bottom: 1.5mm; }}
.refs-band .sec-h {{ font-size: 44pt; }}
.refs {{ grid-column: 2 / 4; list-style: none; font-size: 18pt; line-height: 1.3; color: var(--ink); }}
.refs li + li {{ margin-top: 2mm; }}
.refs .rn {{ font-weight: 700; color: var(--accent); }}
.qrblock {{ grid-column: 4; grid-row: 6 / 9; display: flex; flex-direction: row; align-items: center; gap: 6mm; }}
.qrside {{ display: flex; flex-direction: column; gap: 3mm; }}
.meta {{ list-style: none; font-size: 19pt; line-height: 1.3; color: var(--ink2); border-top: .4mm solid var(--rule); padding-top: 2.5mm; }}
.qr-slot {{ width: {QR}mm; height: {QR}mm; background: #FFFFFF; position: relative; flex: none; border: 0; }}
.qr-slot svg {{ display: block; }}
.qr-slot .qz {{ position: absolute; inset: {QR * 4 / 45:.2f}mm; border: .3mm dashed #9AA1AC; display: flex; flex-direction: column;
  align-items: center; justify-content: center; color: #5F6672; font-size: 15pt; font-weight: 700; }}
.qrcap {{ font-size: 22pt; line-height: 1.2; font-weight: 700; }}
"""


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------

def body():
    sep = '<span class="sep"> · </span>'
    status = sep.join(f'<span class="st{" pend" if k == 3 else ""}">{s}</span>' for k, s in enumerate(B.STATUS_ITEMS))
    names = ", ".join(f'<b>{n}</b><sup>{a}</sup>' for n, a in TEAM)
    affs = sep.join(f'<span class="aff"><sup>{k}</sup>{v}</span>' for k, v in AFFIL.items())
    team = names + sep + affs
    country = f'<div class="country" id="SLOT-COUNTRY">{COUNTRY}</div>' if COUNTRY else ""
    title = "".join(f"<span>{l}</span>" for l in TITLE_LINES)
    held = "".join(f"<li>{h}</li>" for h in B.HELD)
    ask = "".join(f"<li>{a}</li>" for a in ASK)
    refs = "".join(f'<li><span class="rn">[{n}]</span> {t}</li>' for n, t in B.REFS)
    steps = lambda a, b: "".join(f'<li><span class="sn">{k + 1}</span><span>{REC_STEPS[k]}</span></li>' for k in range(a, b))
    ai_note = f'<p class="ainote">{AI_NOTE_TEXT}</p>' if AI_NOTE else ""
    S = COL
    return f"""
<div class="page">
<header class="top" data-m="header">
  <div class="logo-cell">{logo_cell("SLOT-EVENT-LOGO", "Event logo", "WISPO 2026", EVENT_LOGO, "event-logo")}</div>
  <div class="vbar"></div>
  <div class="centre">
    <div class="flag" id="SLOT-FLAG">{flag_svg(60)}</div>
    {country}
    <h1 class="title">{title}</h1>
    <p class="subtitle">{B.SUBTITLE}</p>
  </div>
  <div class="vbar"></div>
  <div class="logo-cell">{logo_cell("SLOT-ORGANIZER-LOGO", "Organizer logo", "", ORG_LOGO, "organizer-logo")}</div>
</header>
<div class="strip" data-m="strip">
  <p class="lead">{B.LEAD}</p>
  <p class="status">{status}</p>
  <p class="team">{team}</p>
</div>
<main>
  <div class="hbar"></div>
  <section class="intro" data-m="intro" style="grid-column:1; grid-row:2">
    {sec_h(1, "Introduction")}
    <p class="kicker">Research question</p>
    <p class="question">{QUESTION}</p>
    <p class="alead">{ABSTRACT_LEAD}</p>
    <h3>Why a fair comparison is hard</h3>
    <p>{B.WHY_HARD}</p>
    <p class="test">{TEST_LINE}</p>
    <p class="tcap"><b>Table 1.</b> Four ways a search could win unfairly, and the benchmark’s answer.</p>
    {unfair_table()}
    <p class="scope">{SCOPE}</p>
  </section>
  <section class="method vb" data-m="method" style="grid-column:2 / 5; grid-row:2">
    {sec_h(2, "Method")}
    <figure class="s3">{fig1(W3, P)}<figcaption class="cap">{rich(FIG1_CAP)}</figcaption></figure>
    <div class="s12"><h3>{rich(MODEL_H)}</h3>{eqn(B.EQ1, 1)}{defs_html()}</div>
    <div class="s3c"><h3>Controller and tuning</h3><p>{CONTROLLER}</p><p>{FAILED}</p></div>
    <figure class="s3">
      <div class="f2grid">
        <div><h4>Grid search</h4>{fig2_panel("grid", S, P, "f2a")}</div>
        <div class="held"><h4>Held identical for both</h4><ul>{held}</ul></div>
        <div><h4>Cross-entropy search</h4>{fig2_panel("ce", S, P, "f2b")}</div>
      </div>
      <figcaption class="cap">{FIG2_CAP}</figcaption>
    </figure>
    <div class="s3 m4">
      <div><h3>Score</h3>{eqn(B.EQ2, 2)}<p>{rich(SCORE_TXT)}</p></div>
      <div><h3>Planned contrast</h3>{eqn(B.EQ3, 3)}<p>{rich(CONTRAST_TXT)}</p></div>
      <div><h3>Failures and decision rule</h3><p>{FAIL_TXT}</p></div>
    </div>
    <figure class="s3">{fig3(W3, P)}<figcaption class="cap">{FIG3_CAP}</figcaption></figure>
  </section>
  <div class="hbar"></div>
  <section class="data" data-m="data" style="grid-column:1 / 4; grid-row:4">
    {sec_h(3, "Data and discussion")}
    <div style="grid-column:1 / 4"><h3 style="margin:0">Recorded engineering checks</h3><p class="checknote">{CHECKS_NOTE}</p></div>
    {checks_html()}
    <div class="drow">
      <figure class="legacy"><div class="tag">Legacy demo · illustrative · not evidence</div>
        <img src="assets/legacy-disturbance-crop.png" alt="Legacy demo: the response dips during a shaded disturbance and returns toward the dashed target">
        <figcaption class="cap">{FIG4_CAP}</figcaption></figure>
      <div><p class="tcap"><b>Table 2.</b> Implementation and evaluation status.</p>{status_table()}
        <p class="repnote"><b>Limits of the checks.</b> {REPEAT_NOTE}</p></div>
    </div>
  </section>
  <section class="concl vb" data-m="concl" style="grid-column:4; grid-row:4">
    {sec_h(4, "Conclusion")}
    <p class="lead-c">{CONCL}</p>
    <h3>Limitations</h3>
    <p>{LIMITS}</p>
    <div class="ask"><h3>At the booth, ask us</h3><ul>{ask}</ul></div>
  </section>
  <div class="hbar"></div>
  <section class="band3 rec" data-m="rec" style="grid-row:6">
    <div>{sec_h(5, "Recommendation")}<ol class="steps">{steps(0, 2)}</ol></div>
    <div><ol class="steps">{steps(2, 4)}</ol></div>
    <div><h3 class="apph">Potential applications</h3><p class="r2">{B.APPS}</p></div>
  </section>
  <aside class="qrblock vb" data-m="qr">{qr_block()}</aside>
  <div class="hbar c13" style="grid-row:7"></div>
  <section class="band3 refs-band" data-m="refs" style="grid-row:8">
    <div>{sec_h(None, "References")}{ai_note}</div>
    <ol class="refs">{refs}</ol>
  </section>
</main>
</div>"""


def main(argv):
    global LOGOS_FROM_PACKAGE, AI_NOTE
    out = "poster"
    if "--logos" in argv:
        LOGOS_FROM_PACKAGE = True
    if "--ai-note" in argv:
        AI_NOTE = True
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    html = B.doc("FusionMind · WISPO 2026 · A0 poster", FONTS.replace("\n", "\n") + css(), body())
    html = html.replace(B.FONT_CSS, "")  # final poster declares only the fonts it uses
    (SRC / f"{out}.html").write_text(html, encoding="utf-8")
    print(f"wrote {out}.html")


if __name__ == "__main__":
    main(sys.argv[1:])
