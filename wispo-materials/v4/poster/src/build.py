#!/usr/bin/env python3
"""FusionMind A0 poster: layout sketches a, b, c.

Writes src/sketch-a.html, src/sketch-b.html, src/sketch-c.html.
Render with src/render.py (headless Chrome, PNG and PDF).

Units: the page is laid out in millimetres; every SVG figure uses
1 user unit = 1 mm at print size, so label sizes are physical.
Text and numbers come from Sanzhar's 8 December package (see STATUS-poster.md).
"""
import html as H
import math
import pathlib
import random

SRC = pathlib.Path(__file__).resolve().parent
PT = 25.4 / 72.0


def pt(v):
    """points -> millimetres"""
    return v * PT


# ----------------------------------------------------------------------------
# Palettes (one accent + neutral base; amber only for "pending / not evidence")
# ----------------------------------------------------------------------------
LIGHT = {
    "paper": "#FFFFFF", "ink": "#14161B", "ink2": "#434956", "mute": "#666D79",
    "rule": "#B8BFCA", "hair": "#D8DCE2", "plate": "#F3F5F8",
    "accent": "#1E3F9A", "tint": "#EAF0FB",
    "pend": "#9A4200", "pendFill": "#FBE7D1", "pendLine": "#C25F14",
}
DARK = {
    "paper": "#0B1320", "ink": "#E7ECF2", "ink2": "#AEB8C5", "mute": "#8693A4",
    "rule": "#2E3E55", "hair": "#1D2A3C", "plate": "#111C2B",
    "accent": "#86B4FF", "tint": "#15243B",
    "pend": "#F2A65A", "pendFill": "#3B2914", "pendLine": "#F2A65A",
}

# ----------------------------------------------------------------------------
# Canonical text (Sanzhar 8 Dec package + brief corrections)
# ----------------------------------------------------------------------------
TITLE = ("FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
         "Propulsion Systems for Deep Space Exploration")
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
LEAD = ("A fair, checkable way to compare two methods of tuning a controller, "
        "shown on a one-equation model.")
STATUS_ITEMS = ["Research prototype", "no fusion or plasma simulation",
                "controller tuners implemented", "experiments pending"]
AUTHORS = [("Sanzhar Kuralbay", 1), ("Turatbek Yelzhan", 1), ("Mukhametkaliev Akhmad", 2)]
AFFIL = {1: "NSPM, Almaty", 2: "Innoverse, Taldykorgan"}
TEAM_ID = "KAZ-WISPO-2026-0001"

QUESTION = ("Can cross-entropy search find PID settings with lower tracking error than a "
            "grid search with <em>the same budget</em>, when both are judged on simulated "
            "cases <em>they have not seen</em>?")
WHY_HARD = ("A search can appear stronger when it gets more simulator calls or when the "
            "evaluation reuses tuning cases. The benchmark matches the search budgets and the "
            "tuning inputs, keeps a separate set for evaluation, and records the inputs and "
            "outputs for checks.")
TEST_LINE = "We will test whether the two searches differ under these conditions."
SCOPE = ("The registered title names the long-term research direction. This study covers a "
         "single dimensionless feedback equation and simulates no plasma, reactor or physical engine.")
UNFAIR = [("More tries", "equal budget"),
          ("A test seen before", "separate unseen cases, used once"),
          ("The best of many runs", "one registered final run, every attempt logged"),
          ("An edited result file", "fingerprints and a recomputation check")]

FIG1_CAP = ("<b>Figure 1.</b> One-state feedback loop. The PID controller uses the error, the "
            "accumulated error and a filtered derivative; the command is clipped, then delayed "
            "by $d$ steps. Disturbance $w[k]$ enters the model; the noisy measurement returns "
            "to the PID.")
MODEL_NOTE = ("The controller sees the state plus measurement noise. The actuator clips its "
              "command before the delay. A bounded equilibrium command initializes the delay history.")
CONTROLLER = ("The shared PID controller uses current error, accumulated error and a filtered "
              "derivative of the measurement, with back-calculation based on the difference "
              "between applied and requested command. The nominal-model internal model control "
              "(IMC) PID is a supporting reference based on [1].")
TUNING = ("Both searches use the mean episode tracking error as their tuning objective. "
          "Failed episodes consume budget and give the candidate an infinite score.")
FIG2_CAP = ("<b>Figure 2.</b> Two searches tune the same PID (schematic, not data). Grid search "
            "scores a fixed set of gain combinations. Cross-entropy search scores sampled gains "
            "and refits its sampling distribution to the top-ranked candidates [2].")
HELD = ["controller structure and gain bounds",
        "tuning objective: mean episode tracking error",
        "simulator-call budget",
        "ordered tuning cases",
        "reserved test cases with the same plant parameters, disturbance and noise in each pair"]
SCORE_TXT = ("Integrated absolute tracking error over the full episode; lower means less "
             "tracking error. $dt$ is the sampling interval, $r$ the target and $y$ the true "
             "state before each update.")
CONTRAST_TXT = ("The planned primary contrast is cross-entropy IAE minus grid-search IAE on each "
                "reserved pair. The lower median summarizes all paired differences under the "
                "defined failure treatment. Failures stay in the report with paired and "
                "per-controller counts and a bootstrap interval.")
PREREG = "The reviewed preregistration will fix the decision rule before the comparison."
FIG3_CAP = ("<b>Figure 3.</b> Planned workflow · protected steps pending. Now: harness "
            "implemented, engineering checks recorded.")
FIG3_CAP_UNFAIR = ("<b>Figure 3.</b> Planned workflow · protected steps pending. Below: four "
                   "ways a search could win unfairly, and the step where the benchmark answers each.")

CHECKS = [
    ("331", "tests", "local pytest tests passed at revision <span class='tt'>6de9fde</span> "
     "(7 December engineering record). Earlier compatibility checks matched all 42 legacy "
     "golden cases exactly."),
    ("3", "run pairs", "synthetic pairs from two test fixtures. Ordered input hashes, candidate "
     "CSVs and summary JSONs matched within each pair."),
    ("1", "host", "An offline Python rebuild reproduced the environment fingerprint on the same "
     "Mac and macOS build."),
    ("1", "newline", "A verifier accepted a disposable copy of a saved practice run unchanged and "
     "rejected it after one newline was added to its episode CSV, relative to a trusted SHA-256 manifest."),
]
CHECKS_NOTE = "These checks test the infrastructure, not which search tracks better."
FIG4_CAP = ("<b>Figure 4.</b> Legacy demo · illustrative · not evidence. The shaded interval is a "
            "temporary disturbance. The solid response dips below the dashed target and returns toward it.")
STATUS_ROWS = [
    ("Simulator, PID controller, both tuners, evaluation harness",
     "Implemented and exercised in engineering checks", False),
    ("Formal acceptance of the simulation core and infrastructure", "Pending team sign-off", True),
    ("Rules freeze, gains freeze, held-out comparison", "Pending · not run before WISPO", True),
]
CONCL = ("The simulator, PID controller, tuners and evaluation harness are implemented. The "
         "engineering checks do not establish which search produces lower tracking error; that "
         "depends on the preregistered held-out evaluation, which is pending.")
LIMITS = ("Plasma, reactor, nozzle, thrust, hardware and energy modeling are outside the current "
          "scope; physical modeling and hardware evidence are future work. Exact repeats cover the "
          "exercised fixtures on one Mac and macOS build; cross-platform repeatability is "
          "undemonstrated. Someone with the relevant files or seeds could bypass the safeguards, "
          "so operator discipline, recorded attempts and teammate review matter.")
REC = ("Freeze the rules before tuning and lock the gains before the reserved test. Record every "
       "attempt. Report the paired tracking difference, uncertainty and failure counts under the "
       "frozen decision rule.")
APPS = ("Potential applications include teaching fair controller comparisons and screening "
        "tuning methods in simplified feedback models. These uses remain to be evaluated.")
ASK = ["how the budgets are matched", "why failures stay in the score",
       "what the file check can and cannot detect"]
REFS = [
    ("1", "Rivera, D. E., Morari, M., and Skogestad, S. (1986). Internal Model Control. 4. PID "
     "Controller Design. <i>Industrial &amp; Engineering Chemistry Process Design and Development</i>, "
     "25(1), 252–265. DOI 10.1021/i200032a041."),
    ("2", "de Boer, P.-T., Kroese, D. P., Mannor, S., and Rubinstein, R. Y. (2005). A Tutorial on "
     "the Cross-Entropy Method. <i>Annals of Operations Research</i>, 134(1), 19–67. "
     "DOI 10.1007/s10479-005-5724-z."),
]
QR_CAPTION = "Code · demo video · materials"

# ----------------------------------------------------------------------------
# Mini math typesetter (Computer Modern via KaTeX fonts)
# ----------------------------------------------------------------------------
UPWORDS = ["IAE", "eff", "CE", "grid"]
REL = set("=<>≤≥")
BIN = set("+−⋅×")
GREEK_IT = set("αβγδεθλμσωτ")


def _parse_math(s):
    """Return list of atoms: dict(kind, html, sub, sup)."""
    atoms = []
    i, n = 0, len(s)

    def prevkind():
        return atoms[-1]["kind"] if atoms else "start"

    def group(j):
        if s[j] == "{":
            k = s.index("}", j)
            return s[j + 1:k], k + 1
        return s[j], j + 1

    while i < n:
        c = s[i]
        if c == " ":
            i += 1
            continue
        if s.startswith("\\sum", i):
            atoms.append({"kind": "op", "html": '<span class="msum">∑</span>', "sub": None, "sup": None, "big": True})
            i += 4
            continue
        if c in "_^":
            grp, i = group(i + 1)
            inner = math_inline(grp, wrap=False)
            key = "sub" if c == "_" else "sup"
            atoms[-1][key] = inner
            continue
        word = next((w for w in UPWORDS if s.startswith(w, i)), None)
        if word:
            atoms.append({"kind": "ord", "html": f'<span class="mrm">{word}</span>', "sub": None, "sup": None})
            i += len(word)
            continue
        if (c.isascii() and c.isalpha()) or c in GREEK_IT:
            atoms.append({"kind": "ord", "html": f'<span class="mit">{c}</span>', "sub": None, "sup": None})
        elif c in REL:
            atoms.append({"kind": "rel", "html": f'<span class="mrel">{H.escape(c)}</span>', "sub": None, "sup": None})
        elif c in BIN:
            if prevkind() in ("start", "open", "rel", "bin", "op"):
                atoms.append({"kind": "ord", "html": f'<span class="mrm">{c}</span>', "sub": None, "sup": None})
            else:
                atoms.append({"kind": "bin", "html": f'<span class="mbin">{c}</span>', "sub": None, "sup": None})
        elif c in "([":
            atoms.append({"kind": "open", "html": f'<span class="mrm">{c}</span>', "sub": None, "sup": None})
        elif c in ")]":
            atoms.append({"kind": "close", "html": f'<span class="mrm">{c}</span>', "sub": None, "sup": None})
        elif c == "|":
            kind = "open" if prevkind() in ("start", "rel", "bin", "op", "open") else "close"
            atoms.append({"kind": kind, "html": '<span class="mrm">|</span>', "sub": None, "sup": None})
        else:
            atoms.append({"kind": "ord", "html": f'<span class="mrm">{H.escape(c)}</span>', "sub": None, "sup": None})
        i += 1
    return atoms


def math_inline(s, wrap=True, display=False):
    out = []
    for a in _parse_math(s):
        h = a["html"]
        if a.get("big"):
            if display and a["sub"]:
                h = f'<span class="mlim"><span class="msum2">∑</span><span class="mlimb">{a["sub"]}</span></span>'
            else:
                h = '<span class="msum1">∑</span>' + (f'<sub class="ms">{a["sub"]}</sub>' if a["sub"] else "")
        elif a["sub"] and a["sup"]:
            h += f'<span class="mss"><span>{a["sup"]}</span><span>{a["sub"]}</span></span>'
        elif a["sub"]:
            h += f'<sub class="ms">{a["sub"]}</sub>'
        elif a["sup"]:
            h += f'<sup class="ms">{a["sup"]}</sup>'
        out.append(h)
    body = "".join(out)
    return f'<span class="math">{body}</span>' if wrap else body


def rich(text):
    """Replace $...$ with inline math."""
    parts = text.split("$")
    return "".join(math_inline(p) if k % 2 else p for k, p in enumerate(parts))


def eqn(src, number, cls=""):
    return (f'<div class="eqn {cls}"><div class="eq">{math_inline(src, display=True)}</div>'
            f'<div class="eqno">({number})</div></div>')


EQ1 = "x[k+1] = x[k] + α(K⋅u_{eff}[k] − x[k]) + w[k]"
EQ2 = "IAE = dt⋅\\sum_{k}|r[k] − y[k]|"
EQ3 = "Δ_{i} = IAE_{i}^{CE} − IAE_{i}^{grid}"
DEFS = [("x", "dimensionless state"),
        ("u_{eff}", "clipped command, delayed by $d ≥ 0$ integer steps"),
        ("α", "speed of response, $0 < α ≤ 1$"),
        ("K", "gain, $K > 0$"),
        ("w", "disturbance")]

# ----------------------------------------------------------------------------
# SVG helpers (1 unit = 1 mm)
# ----------------------------------------------------------------------------


def _svg_runs(content):
    """Split 'text $math$ text' into runs (cls, text, scale, offset)."""
    runs = []
    for k, seg in enumerate(content.split("$")):
        if not seg:
            continue
        if k % 2 == 0:
            runs.append(("t", seg, 1.0, 0.0))
            continue
        i = 0
        while i < len(seg):
            c = seg[i]
            if c == "_":
                if seg[i + 1] == "{":
                    j = seg.index("}", i)
                    grp, i = seg[i + 2:j], j + 1
                else:
                    grp, i = seg[i + 1], i + 2
                runs.append(("mrm" if grp in UPWORDS else "mit", grp, 0.7, 0.24))
                continue
            if (c.isascii() and c.isalpha()) or c in GREEK_IT:
                runs.append(("mit", c, 1.0, 0.0))
            else:
                runs.append(("mrm", c, 1.0, 0.0))
            i += 1
    merged = []
    for r in runs:
        if merged and merged[-1][0] == r[0] and merged[-1][2:] == r[2:]:
            merged[-1] = (r[0], merged[-1][1] + r[1], r[2], r[3])
        else:
            merged.append(r)
    return merged


def stext(x, y, content, size, fill, anchor="start", weight=None, cls="", italic=False):
    runs = _svg_runs(content)
    out, prev = [], 0.0
    for c, t, sc, off in runs:
        attrs = [f'class="{c}"']
        if sc != 1.0:
            attrs.append(f'font-size="{size * sc:.2f}"')
        dy = (off - prev) * size
        if abs(dy) > 1e-6:
            attrs.append(f'dy="{dy:.2f}"')
        prev = off
        if c == "t" and weight:
            attrs.append(f'font-weight="{weight}"')
        if c == "t" and italic:
            attrs.append('font-style="italic"')
        out.append(f'<tspan {" ".join(attrs)}>{H.escape(t)}</tspan>')
    extra = f' class="{cls}"' if cls else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size:.2f}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{"".join(out)}</text>')


def arrow_defs(uid, colors):
    m = []
    for name, col in colors.items():
        m.append(f'<marker id="{uid}-{name}" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="5.2" '
                 f'markerHeight="5.2" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
                 f'<path d="M0,0.6 L10,5 L0,9.4 z" fill="{col}"/></marker>')
    return "<defs>" + "".join(m) + "</defs>"


def svg_wrap(w, h, body, label):
    return (f'<svg class="fig" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.2f}mm" height="{h:.2f}mm" '
            f'role="img" aria-label="{H.escape(label)}">{body}</svg>')


# ---- Figure 1: feedback loop -------------------------------------------------
def fig_loop(W, p, uid, top=31.0, bh=47.0):
    f_t, f_s, f_sig, f_n = pt(23), pt(19), pt(24), pt(18.5)
    ink, ink2, acc = p["ink"], p["ink2"], p["accent"]
    in_w, pid_w, g, clip_w, mod_w = 0.085 * W, 0.255 * W, 0.082 * W, 0.215 * W, 0.205 * W
    x_pid = in_w
    x_clip = x_pid + pid_w + g
    x_mod = x_clip + clip_w + g
    x_end = x_mod + mod_w
    yc = top + bh / 2
    y_fb = top + bh + 19
    Hh = y_fb + 25
    sw = 0.55
    b = [arrow_defs(uid, {"k": ink, "a": acc, "g": ink2})]
    # blocks
    b.append(f'<rect x="{x_pid:.2f}" y="{top}" width="{pid_w:.2f}" height="{bh}" fill="{p["tint"]}" stroke="{acc}" stroke-width="0.8"/>')
    for x, w in ((x_clip, clip_w), (x_mod, mod_w)):
        b.append(f'<rect x="{x:.2f}" y="{top}" width="{w:.2f}" height="{bh}" fill="{p["paper"]}" stroke="{ink}" stroke-width="{sw}"/>')
    cx = x_pid + pid_w / 2
    b.append(stext(cx, top + 15.5, "PID controller", f_t, ink, "middle", 700))
    b.append(stext(cx, top + 28.5, "error · accumulated error ·", f_s, ink2, "middle"))
    b.append(stext(cx, top + 37.5, "filtered derivative", f_s, ink2, "middle"))
    cx = x_clip + clip_w / 2
    b.append(stext(cx, top + 15.5, "Clip and delay", f_t, ink, "middle", 700))
    b.append(stext(cx, top + 28.5, "clip the command,", f_s, ink2, "middle"))
    b.append(stext(cx, top + 37.5, "then delay $d$ steps", f_s, ink2, "middle"))
    cx = x_mod + mod_w / 2
    b.append(stext(cx, top + 15.5, "One-state model", f_t, ink, "middle", 700))
    b.append(stext(cx, top + 28.5, "state update,", f_s, ink2, "middle"))
    b.append(stext(cx, top + 37.5, "equation (1)", f_s, ink2, "middle"))
    # forward signals
    b.append(f'<line x1="0" y1="{yc:.2f}" x2="{x_pid - 0.6:.2f}" y2="{yc:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext(1, yc - 3.2, "$r[k]$", f_sig, ink))
    b.append(stext(1, yc + 8.8, "target", f_n, ink2))
    for x1, x2, lab in ((x_pid + pid_w, x_clip, "$u[k]$"), (x_clip + clip_w, x_mod, "$u_{eff}[k]$")):
        b.append(f'<line x1="{x1:.2f}" y1="{yc:.2f}" x2="{x2 - 0.6:.2f}" y2="{yc:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
        b.append(stext((x1 + x2) / 2, yc - 3.2, lab, f_sig, ink, "middle"))
    x_node = x_end + (W - x_end) * 0.5
    b.append(f'<line x1="{x_end:.2f}" y1="{yc:.2f}" x2="{W - 0.6:.2f}" y2="{yc:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext((x_end + W) / 2 + 2, yc - 3.2, "$x[k]$", f_sig, ink, "middle"))
    b.append(f'<circle cx="{x_node:.2f}" cy="{yc:.2f}" r="1.3" fill="{ink}"/>')
    # disturbance
    xd = x_mod + mod_w / 2
    b.append(f'<line x1="{xd:.2f}" y1="3" x2="{xd:.2f}" y2="{top - 0.6}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext(xd - 3, 10.5, "disturbance $w[k]$", f_n, ink2, "end"))
    # back-calculation (anti-windup) path
    xa, xb, yb = x_clip + clip_w * 0.28, x_pid + pid_w * 0.72, top - 11
    b.append(f'<path d="M{xa:.2f},{top} L{xa:.2f},{yb:.2f} L{xb:.2f},{yb:.2f} L{xb:.2f},{top - 0.6:.2f}" fill="none" stroke="{ink2}" stroke-width="0.45" stroke-dasharray="2.2 1.6" marker-end="url(#{uid}-g)"/>')
    b.append(stext((xa + xb) / 2, yb - 3.2, "back-calculation: applied − requested", f_n, ink2, "middle"))
    # feedback with measurement noise junction
    xn = x_clip + clip_w / 2
    xp = x_pid + pid_w / 2
    b.append(f'<path d="M{x_node:.2f},{yc:.2f} L{x_node:.2f},{y_fb:.2f} L{xn + 4.2:.2f},{y_fb:.2f}" fill="none" stroke="{ink}" stroke-width="{sw}"/>')
    b.append(f'<circle cx="{xn:.2f}" cy="{y_fb:.2f}" r="4.2" fill="{p["paper"]}" stroke="{ink}" stroke-width="{sw}"/>')
    b.append(f'<path d="M{xn - 2.4:.2f},{y_fb:.2f} h4.8 M{xn:.2f},{y_fb - 2.4:.2f} v4.8" stroke="{ink}" stroke-width="0.45"/>')
    b.append(f'<path d="M{xn - 4.2:.2f},{y_fb:.2f} L{xp:.2f},{y_fb:.2f} L{xp:.2f},{top + bh + 0.6:.2f}" fill="none" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(f'<line x1="{xn:.2f}" y1="{y_fb + 21:.2f}" x2="{xn:.2f}" y2="{y_fb + 4.8:.2f}" stroke="{ink}" stroke-width="{sw}" marker-end="url(#{uid}-k)"/>')
    b.append(stext(xn + 3.5, y_fb + 18.5, "measurement noise", f_n, ink2))
    b.append(stext((xp + xn) / 2, y_fb - 3, "noisy measurement returns to the PID", f_n, ink2, "middle"))
    return svg_wrap(W, Hh, "".join(b), "Figure 1: one-state feedback loop")


# ---- Figure 2: two searches, same budget -------------------------------------
def _gauss(rng):
    return sum(rng.random() for _ in range(6)) - 3.0


def fig_search(W, p, uid, Hp=None, mid=None):
    f_t, f_s, f_n = pt(22), pt(19), pt(18)
    ink, ink2, acc, mute = p["ink"], p["ink2"], p["accent"], p["mute"]
    mid = mid if mid is not None else max(58.0, 0.17 * W)
    lab = 7.5
    S = (W - mid - 2 * lab) / 2
    Hp = Hp if Hp is not None else min(S * 0.78, 118)
    y0 = 13
    xA = lab
    xB = lab + S + mid + lab
    b = [arrow_defs(uid, {"a": acc, "k": ink2})]
    inset = 6.0
    for x0, title in ((xA, "Grid search"), (xB, "Cross-entropy search")):
        b.append(f'<rect x="{x0:.2f}" y="{y0}" width="{S:.2f}" height="{Hp:.2f}" fill="{p["paper"]}" stroke="{ink}" stroke-width="0.5"/>')
        b.append(f'<rect x="{x0 + inset:.2f}" y="{y0 + inset:.2f}" width="{S - 2 * inset:.2f}" height="{Hp - 2 * inset:.2f}" fill="none" stroke="{mute}" stroke-width="0.35" stroke-dasharray="1.6 1.4"/>')
        b.append(stext(x0, y0 - 4, title, f_t, ink, "start", 700))
        b.append(stext(x0 + S / 2, y0 + Hp + 7.5, "gain 1", f_n, ink2, "middle"))
        b.append(f'<text x="{x0 - 2.2:.2f}" y="{y0 + Hp / 2:.2f}" font-size="{f_n:.2f}" fill="{ink2}" text-anchor="middle" transform="rotate(-90 {x0 - 2.2:.2f} {y0 + Hp / 2:.2f})"><tspan class="t">gain 2</tspan></text>')
    # grid: 6 x 6 = 36 evaluations
    bx, by, bw, bh = xA + inset, y0 + inset, S - 2 * inset, Hp - 2 * inset
    r = 1.45
    for i in range(6):
        for j in range(6):
            cx = bx + bw * (i + 0.5) / 6
            cy = by + bh * (j + 0.5) / 6
            b.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{ink}"/>')
    # cross-entropy: 3 rounds x 12 = 36 evaluations
    rng = random.Random(20261208)
    bx, by, bw, bh = xB + inset, y0 + inset, S - 2 * inset, Hp - 2 * inset
    rounds = [((0.50, 0.50), (0.25, 0.26)), ((0.64, 0.38), (0.13, 0.14)), ((0.72, 0.30), (0.055, 0.06))]
    styles = [dict(fill=p["paper"], stroke=ink2), dict(fill=mute, stroke=mute), dict(fill=acc, stroke=acc)]
    centers = []
    for k, ((mx, my), (sx, sy)) in enumerate(rounds):
        cx, cy = bx + mx * bw, by + my * bh
        centers.append((cx, cy))
        dash = ' stroke-dasharray="2 1.5"' if k < 2 else ""
        b.append(f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{2 * sx * bw:.2f}" ry="{2 * sy * bh:.2f}" fill="none" stroke="{styles[k]["stroke"]}" stroke-width="0.4"{dash}/>')
        for _ in range(12):
            px = min(max(mx + _gauss(rng) * sx, 0.02), 0.98)
            py = min(max(my + _gauss(rng) * sy, 0.02), 0.98)
            b.append(f'<circle cx="{bx + px * bw:.2f}" cy="{by + py * bh:.2f}" r="{r}" fill="{styles[k]["fill"]}" stroke="{styles[k]["stroke"]}" stroke-width="0.4"/>')
    (c1, c2, c3) = centers
    b.append(f'<path d="M{c1[0]:.2f},{c1[1]:.2f} L{c2[0]:.2f},{c2[1]:.2f} L{c3[0]:.2f},{c3[1]:.2f}" fill="none" stroke="{acc}" stroke-width="0.6" marker-end="url(#{uid}-a)"/>')
    # middle: what is held equal
    mx0 = xA + S + mid / 2 + lab / 2
    yy = y0 + Hp / 2 - 13
    b.append(f'<line x1="{xA + S + 3:.2f}" y1="{yy - 7:.2f}" x2="{xB - lab - 1:.2f}" y2="{yy - 7:.2f}" stroke="{ink2}" stroke-width="0.45" marker-start="url(#{uid}-k)" marker-end="url(#{uid}-k)"/>')
    for k, t in enumerate(["same bounds", "same budget", "same cases", "same objective"]):
        b.append(stext(mx0, yy + 2 + k * 8.2, t, f_s, ink, "middle", 700 if k == 1 else None))
    # legends
    ly = y0 + Hp + 17
    b.append(stext(xA, ly, "36 points scored once each", f_n, ink2))
    lx = xB
    for k, name in enumerate(["round 1", "round 2", "round 3"]):
        b.append(f'<circle cx="{lx + 1.6:.2f}" cy="{ly - 2:.2f}" r="{r}" fill="{styles[k]["fill"]}" stroke="{styles[k]["stroke"]}" stroke-width="0.4"/>')
        b.append(stext(lx + 4.6, ly, name, f_n, ink2))
        lx += 4.6 + len(name) * f_n * 0.47 + 6
    Hh = ly + 3
    return svg_wrap(W, Hh, "".join(b), "Figure 2: grid search and cross-entropy search, same budget, schematic")


# ---- Figure 3: planned workflow (+ optional four unfair ways) ----------------
def fig_flow(W, p, uid, unfair=False, now_w=None):
    f_t, f_s, f_n = pt(21), pt(19), pt(18.5)
    ink, ink2, acc, pend = p["ink"], p["ink2"], p["accent"], p["pendLine"]
    names = ["Freeze rules", "Tune", "Freeze gains", "Held-out test", "Verify and report"]
    y = 17.0
    now_w = now_w if now_w is not None else max(0.2 * W, 105)
    x0 = now_w
    x5 = W - 0.075 * W
    step = (x5 - x0) / 4
    b = [arrow_defs(uid, {"a": acc, "p": pend})]
    b.append(f'<line x1="5" y1="{y}" x2="{x0 - 7:.2f}" y2="{y}" stroke="{acc}" stroke-width="1.1"/>')
    b.append(f'<line x1="{x0 - 7:.2f}" y1="{y}" x2="{x5:.2f}" y2="{y}" stroke="{pend}" stroke-width="0.6" stroke-dasharray="2.6 1.8"/>')
    b.append(f'<circle cx="5" cy="{y}" r="4.6" fill="{acc}"/>')
    b.append(stext(0, y + 15, "Now", f_t, acc, "start", 700))
    b.append(stext(0, y + 23.5, "harness implemented,", f_n, ink2))
    b.append(stext(0, y + 31.5, "engineering checks recorded", f_n, ink2))
    # bracket "protected steps pending"
    b.append(f'<path d="M{x0 - 7:.2f},5 L{x0 - 7:.2f},2 L{x5 + 7:.2f},2 L{x5 + 7:.2f},5" fill="none" stroke="{pend}" stroke-width="0.45"/>')
    b.append(f'<rect x="{(x0 + x5) / 2 - 34:.2f}" y="-1" width="68" height="6" fill="{p["paper"]}"/>')
    b.append(stext((x0 + x5) / 2, 3.9, "protected steps · pending", f_n, p["pend"], "middle", 700))
    xs = []
    for k, nme in enumerate(names):
        x = x0 + k * step
        xs.append(x)
        b.append(f'<circle cx="{x:.2f}" cy="{y}" r="6.2" fill="{p["paper"]}" stroke="{pend}" stroke-width="0.7"/>')
        b.append(stext(x, y + 2.7, str(k + 1), pt(20), p["pend"], "middle", 700))
        b.append(stext(x, y + 15, nme, f_t, ink, "middle", 700))
    Hh = y + 34
    if unfair:
        targets = [1, 3, 3, 4]
        bw = (W - 3 * 8) / 4
        by = y + 44
        bh = 26
        for k, ((t1, t2), tgt) in enumerate(zip(UNFAIR, targets)):
            bx = k * (bw + 8)
            b.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh}" fill="{p["paper"]}" stroke="{ink2}" stroke-width="0.45" stroke-dasharray="2 1.4"/>')
            b.append(stext(bx + 4, by + 9.5, t1, f_t, ink, "start", 700))
            b.append(stext(bx + 4, by + 19.5, "→ " + t2, f_s, ink2))
            tx = xs[tgt] + (-5 if k == 1 else (5 if k == 2 else 0))
            mx = bx + bw / 2
            ymid = by - 8 - (2.5 if k == 2 else 0)
            b.append(f'<path d="M{mx:.2f},{by:.2f} L{mx:.2f},{ymid:.2f} L{tx:.2f},{ymid:.2f} L{tx:.2f},{y + 20:.2f}" fill="none" stroke="{acc}" stroke-width="0.5" marker-end="url(#{uid}-a)"/>')
        Hh = by + bh + 1
    return svg_wrap(W, Hh, "".join(b), "Figure 3: planned workflow")


# ----------------------------------------------------------------------------
# HTML blocks
# ----------------------------------------------------------------------------

def band_html(cls=""):
    return (f'<div class="band {cls}">'
            '<div class="slot" id="SLOT-EVENT-LOGO"><span>Event logo</span></div>'
            '<div class="slot mid" id="SLOT-FLAG-COUNTRY"><span>Flag · Country of origin</span></div>'
            '<div class="slot" id="SLOT-ORGANIZER-LOGO"><span>Organizer logo</span></div></div>')


def status_html():
    items = []
    for k, s in enumerate(STATUS_ITEMS):
        c = "st pend" if k == 3 else "st"
        items.append(f'<span class="{c}">{s}</span>')
    return '<p class="status">' + '<span class="sep"> · </span>'.join(items) + '</p>'


def authors_html():
    names = " · ".join(f'{n}<sup>{a}</sup>' for n, a in AUTHORS)
    aff = " · ".join(f'<sup>{k}</sup>{v}' for k, v in AFFIL.items())
    return (f'<p class="authors">{names}</p>'
            f'<p class="affil">{aff} · Team ID {TEAM_ID}</p>')


def defs_html():
    rows = "".join(f'<dt>{math_inline(s)}</dt><dd>{rich(d)}</dd>' for s, d in DEFS)
    return f'<dl class="defs">{rows}</dl>'


def held_html():
    return '<ul class="held">' + "".join(f"<li>{h}</li>" for h in HELD) + "</ul>"


def unfair_table():
    rows = "".join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a, b in UNFAIR)
    return ('<table class="tbl unfair"><thead><tr><th>A search could win by…</th>'
            '<th>The benchmark’s answer</th></tr></thead><tbody>' + rows + '</tbody></table>')


def checks_html(cls=""):
    cells = "".join(f'<div class="check"><div class="n">{n}<span class="u">{u}</span></div><p>{t}</p></div>'
                    for n, u, t in CHECKS)
    return f'<div class="checks {cls}">{cells}</div>'


def status_table():
    rows = []
    for a, b, pending in STATUS_ROWS:
        cls = ' class="pend"' if pending else ""
        rows.append(f'<tr><td>{a}</td><td{cls}>{b}</td></tr>')
    return ('<table class="tbl status"><thead><tr><th>Part</th><th>Status</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table>')


def legacy_fig(width_mm, cap=True):
    img = (f'<div class="legacy" style="width:{width_mm:.1f}mm"><div class="tag">Legacy demo · illustrative · not evidence</div>'
           f'<img src="assets/legacy-disturbance-crop.png" style="width:{width_mm:.1f}mm" '
           'alt="Legacy demo: the response dips during a shaded disturbance and returns toward the dashed target"></div>')
    if cap:
        img += f'<p class="cap" style="max-width:{width_mm:.1f}mm">{FIG4_CAP}</p>'
    return img


def refs_html():
    return '<ol class="refs">' + "".join(f'<li><span class="rn">[{n}]</span> {t}</li>' for n, t in REFS) + '</ol>'


def qr_html():
    return ('<div class="qrwrap"><div class="qr-slot" id="QR-SLOT" data-layer="QR-SLOT">'
            '<div class="qz"><span>QR-SLOT</span><small>file pending</small></div></div>'
            f'<p class="qrcap">{QR_CAPTION}</p></div>')


def ask_html():
    return ('<div class="ask"><h3>At the booth, ask us</h3><ul>'
            + "".join(f"<li>{a}</li>" for a in ASK) + "</ul></div>")


# ----------------------------------------------------------------------------
# CSS
# ----------------------------------------------------------------------------

FONT_CSS = """
@font-face { font-family: "Text"; src: url("fonts/InstrumentSans-Regular.ttf"); font-weight: 400; font-style: normal; }
@font-face { font-family: "Text"; src: url("fonts/InstrumentSans-Bold.ttf"); font-weight: 700; font-style: normal; }
@font-face { font-family: "Text"; src: url("fonts/InstrumentSans-Italic.ttf"); font-weight: 400; font-style: italic; }
@font-face { font-family: "Barlow"; src: url("fonts/Barlow-Regular.ttf"); font-weight: 400; }
@font-face { font-family: "Barlow"; src: url("fonts/Barlow-Medium.ttf"); font-weight: 500; }
@font-face { font-family: "Barlow"; src: url("fonts/Barlow-SemiBold.ttf"); font-weight: 600 700; }
@font-face { font-family: "KMain"; src: url("fonts/KaTeX_Main-Regular.ttf"); font-weight: 400; font-style: normal; }
@font-face { font-family: "KMain"; src: url("fonts/KaTeX_Main-Bold.ttf"); font-weight: 700; font-style: normal; }
@font-face { font-family: "KMain"; src: url("fonts/KaTeX_Main-Italic.ttf"); font-weight: 400; font-style: italic; }
@font-face { font-family: "KMath"; src: url("fonts/KaTeX_Math-Italic.ttf"); }
@font-face { font-family: "KSize1"; src: url("fonts/KaTeX_Size1-Regular.ttf"); }
@font-face { font-family: "KSize2"; src: url("fonts/KaTeX_Size2-Regular.ttf"); }
@font-face { font-family: "KTT"; src: url("fonts/KaTeX_Typewriter-Regular.ttf"); }
"""

BASE_CSS = """
@page { size: 841mm 1189mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 841mm; height: 1189mm; }
body { background: var(--paper); color: var(--ink); font-family: var(--tf); font-size: 24pt; line-height: 1.3;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; overflow: hidden; font-kerning: normal;
  text-rendering: geometricPrecision; hyphens: manual; }
.page { position: relative; width: 841mm; height: 1189mm; display: flex; flex-direction: column; }
b, strong { font-weight: 700; }
em { font-style: normal; color: var(--accent); }
sup { font-size: .62em; line-height: 0; vertical-align: .62em; }
.t { font-family: var(--tf); }
.tt { font-family: "KTT"; font-size: .98em; }
/* math */
.math { font-family: "KMain"; white-space: nowrap; font-style: normal; font-size: 1.1em; line-height: 1; }
.mit { font-family: "KMath"; font-style: normal; }
.mrm { font-family: "KMain"; font-style: normal; }
.mbin { font-family: "KMain"; margin: 0 .2222em; }
.mrel { font-family: "KMain"; margin: 0 .2778em; }
.math sub.ms, .math sup.ms { font-size: .7em; line-height: 0; }
.math sub.ms { vertical-align: -.25em; }
.math sup.ms { vertical-align: .5em; }
.mss { display: inline-block; font-size: .7em; line-height: 1.05; vertical-align: -.36em; margin-left: .04em; text-align: left; }
.mss > span { display: block; }
.msum1 { font-family: "KSize1"; }
.msum2 { font-family: "KSize2"; line-height: 1.05; }
.mlim { display: inline-flex; flex-direction: column; align-items: center; vertical-align: baseline; margin: 0 .1667em 0 .1em; }
.mlimb { font-size: .7em; line-height: 1; margin-top: .25em; }
.eqn { display: flex; align-items: center; justify-content: space-between; gap: 6mm; }
.eqn .eq .math { font-size: 1em; }
.eqno { font-family: "KMain"; color: var(--ink2); font-size: 24pt; }
svg.fig { display: block; overflow: visible; }
svg .t { font-family: var(--tf); }
.slot { display: flex; align-items: center; justify-content: center; text-align: center; color: var(--mute);
  font-size: 15pt; letter-spacing: .02em; border: .35mm dashed var(--rule); }
.status .pend { color: var(--pend); font-weight: 700; }
.status .sep { color: var(--mute); }
.tbl { width: 100%; border-collapse: collapse; }
.tbl th { text-align: left; font-weight: 700; vertical-align: bottom; }
.tbl td { vertical-align: top; }
.tbl td.pend { color: var(--pend); font-weight: 700; }
.cap { color: var(--ink2); }
.cap b { color: var(--ink); }
.legacy { position: relative; }
.legacy img { display: block; border: .3mm solid var(--hair); }
.legacy .tag { display: inline-block; background: var(--pendFill); color: var(--pend); font-weight: 700; }
.qr-slot { width: var(--qr); height: var(--qr); background: #FFFFFF; border: .35mm solid var(--rule); position: relative; flex: none; }
.qr-slot .qz { position: absolute; inset: calc(var(--qr) * .1); border: .3mm dashed #9AA1AC; display: flex; flex-direction: column;
  align-items: center; justify-content: center; color: #5F6672; font-family: var(--tf); font-size: 15pt; font-weight: 700; letter-spacing: .04em; }
.qr-slot .qz small { font-weight: 400; font-size: 13pt; letter-spacing: 0; }
.refs { list-style: none; }
.refs .rn { font-weight: 700; color: var(--accent); }
"""

MEASURE_JS = """
<script>
document.fonts.ready.then(() => {
  const mm = px => Math.round(px * 25.4 / 96 * 10) / 10;
  const out = {};
  const main = document.querySelector('main');
  out.main = { top: mm(main.getBoundingClientRect().top), h: mm(main.clientHeight), need: mm(main.scrollHeight) };
  document.querySelectorAll('[data-m]').forEach(el => {
    const r = el.getBoundingClientRect();
    let content = 0;
    for (const c of el.children) { const cr = c.getBoundingClientRect(); content = Math.max(content, cr.bottom - r.top); }
    out[el.dataset.m] = { top: mm(r.top), h: mm(r.height), content: mm(content), w: mm(r.width) };
  });
  const over = [];
  document.querySelectorAll('h1,h2,h3,p,li,td,th,dd,.n').forEach(el => { if (el.scrollWidth > el.clientWidth + 2) over.push(el.textContent.trim().slice(0, 50)); });
  out.overflowX = over;
  const page = document.querySelector('.page');
  out.pageNeed = mm(page.scrollHeight);
  document.body.setAttribute('data-measure', JSON.stringify(out));
});
</script>
"""


def theme_vars(p, extra=""):
    return ":root { " + " ".join(f"--{k}: {v};" for k, v in p.items()) + extra + " }"


def doc(title, css, body):
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<title>{H.escape(title)}</title>\n<style>\n{FONT_CSS}\n{BASE_CSS}\n{css}\n</style>\n</head>\n"
            f"<body>\n{body}\n{MEASURE_JS}</body>\n</html>\n")


# ----------------------------------------------------------------------------
# Sketch A: "Proceedings" (light, 4-column grid, Intro 1 | Method 3, Data 3 | Conclusion 1)
# ----------------------------------------------------------------------------

def sketch_a(z=1.0):
    p = LIGHT
    M_SIDE, GUT = 28.0, 16.0
    PW, PH = 841 / z, 1189 / z
    Wc = PW - 2 * M_SIDE
    col = (Wc - 3 * GUT) / 4
    w3 = 3 * col + 2 * GUT
    w2 = 2 * col + GUT
    css = theme_vars(p, ' --tf: "Text"; --qr: 66mm;') + f"""
.page {{ width: {PW:.2f}mm; height: {PH:.2f}mm; zoom: {z}; padding: 20mm {M_SIDE}mm 18mm; }}
.band {{ display: grid; grid-template-columns: 175mm 1fr 175mm; gap: {GUT}mm; height: 25mm; }}
.titleblock {{ margin-top: 9mm; }}
h1 {{ font-size: 90pt; line-height: 1.02; font-weight: 700; letter-spacing: -.017em; }}
.subtitle {{ font-size: 32pt; font-style: italic; color: var(--ink2); margin-top: 4mm; }}
.lead {{ font-size: 40pt; line-height: 1.12; font-weight: 700; color: var(--accent); margin-top: 3.5mm; letter-spacing: -.006em; }}
.byline {{ display: grid; grid-template-columns: 1fr auto; column-gap: 12mm; align-items: end; margin-top: 6mm;
  padding-top: 3.5mm; border-top: .5mm solid var(--ink); }}
.status {{ font-size: 23pt; grid-column: 1 / 3; }}
.authors {{ font-size: 26pt; margin-top: 2mm; }}
.affil {{ font-size: 21pt; color: var(--ink2); }}
main {{ flex: 1; min-height: 0; display: grid; grid-template-columns: repeat(4, {col:.3f}mm); column-gap: {GUT}mm;
  row-gap: 10mm; margin-top: 9mm; grid-template-rows: auto auto auto auto; align-content: start; overflow: hidden; }}
.sec > h2 {{ font-size: 46pt; line-height: 1; font-weight: 700; border-top: 1.4mm solid var(--ink); padding-top: 3.2mm;
  margin-bottom: 5mm; display: flex; align-items: baseline; gap: 4mm; letter-spacing: -.01em; }}
.sec > h2 .no {{ font-size: .6em; color: var(--accent); min-width: 9mm; }}
h3 {{ font-size: 27pt; line-height: 1.15; font-weight: 700; margin-bottom: 2mm; }}
p + p {{ margin-top: 2.6mm; }}
.small {{ font-size: 22pt; color: var(--ink2); }}
.cap {{ font-size: 20pt; line-height: 1.27; margin-top: 2.5mm; }}
.question {{ font-size: 37pt; line-height: 1.14; font-weight: 700; letter-spacing: -.005em; margin-bottom: 6mm; }}
.intro .why {{ margin-top: 1mm; }}
.intro .test {{ margin-top: 3mm; font-style: italic; }}
.tbl {{ font-size: 21pt; line-height: 1.22; margin-top: 2mm; }}
.tbl th {{ border-top: .7mm solid var(--ink); border-bottom: .35mm solid var(--ink); padding: 1.6mm 2mm 1.4mm 0; font-size: 19pt; color: var(--ink2); }}
.tbl td {{ border-bottom: .25mm solid var(--hair); padding: 1.8mm 3mm 1.8mm 0; }}
.tbl tr:last-child td {{ border-bottom: .7mm solid var(--ink); }}
.tblcap {{ font-size: 20pt; color: var(--ink2); margin-top: 6mm; }}
.tblcap b {{ color: var(--ink); }}
.scope {{ margin-top: 6mm; padding-top: 3mm; border-top: .35mm solid var(--rule); font-size: 22pt; color: var(--ink2); }}
.method {{ display: grid; grid-template-columns: repeat(3, {col:.3f}mm); column-gap: {GUT}mm; row-gap: 7mm; align-content: start; }}
.method > h2 {{ grid-column: 1 / 4; margin-bottom: 0; }}
.span3 {{ grid-column: 1 / 4; }} .span2 {{ grid-column: 1 / 3; }} .c3 {{ grid-column: 3; }} .c1 {{ grid-column: 1; }} .c23 {{ grid-column: 2 / 4; }}
.eqn .eq {{ font-size: 44pt; }}
.eq2 .eq, .eq3 .eq {{ font-size: 38pt; }}
.defs {{ display: grid; grid-template-columns: auto 1fr auto 1fr; column-gap: 4mm; row-gap: .6mm; font-size: 21pt; margin-top: 3mm; align-items: baseline; }}
.defs dt {{ text-align: right; }} .defs dt .math {{ font-size: 1.2em; }}
.defs dd {{ color: var(--ink2); padding-right: 6mm; }}
.held {{ list-style: none; font-size: 22pt; line-height: 1.24; }}
.held li {{ padding-left: 6mm; position: relative; margin-bottom: 1.3mm; }}
.held li::before {{ content: ""; position: absolute; left: 0; top: 3.6mm; width: 3mm; height: 3mm; background: var(--accent); }}
.scoregrid {{ display: grid; grid-template-columns: repeat(3, {col:.3f}mm); column-gap: {GUT}mm; row-gap: 3mm; align-items: start; }}
.scoregrid .eqn {{ padding: 3mm 0 2mm; border-top: .35mm solid var(--rule); border-bottom: .35mm solid var(--rule); }}
.data {{ display: grid; grid-template-columns: repeat(3, {col:.3f}mm); column-gap: {GUT}mm; row-gap: 6mm; align-content: start; }}
.data > h2 {{ grid-column: 1 / 4; margin-bottom: 0; }}
.checks {{ grid-column: 1 / 4; display: grid; grid-template-columns: repeat(4, 1fr); column-gap: 10mm; }}
.check {{ border-top: .7mm solid var(--accent); padding-top: 2mm; }}
.check .n {{ font-size: 76pt; font-weight: 700; line-height: .95; color: var(--accent); letter-spacing: -.02em; }}
.check .u {{ font-size: 24pt; font-weight: 700; color: var(--ink); margin-left: 2.5mm; letter-spacing: 0; }}
.check p {{ font-size: 21pt; line-height: 1.26; margin-top: 1.5mm; }}
.checknote {{ grid-column: 1 / 4; font-size: 22pt; color: var(--ink2); font-style: italic; margin-top: -2mm; }}
.legacy .tag {{ font-size: 17pt; padding: .8mm 2.5mm; margin-bottom: 2mm; }}
.figrow {{ grid-column: 1 / 4; display: grid; grid-template-columns: 300mm 1fr; column-gap: {GUT}mm; align-items: start; }}
.status-t .tbl {{ font-size: 21pt; }}
.concl p {{ font-size: 25pt; }}
.concl .lim {{ font-size: 22pt; color: var(--ink2); margin-top: 4mm; }}
.concl h3 {{ margin-top: 6mm; }}
.rec {{ display: grid; grid-template-columns: repeat(3, {col:.3f}mm); column-gap: {GUT}mm; align-content: start; }}
.rec > h2 {{ grid-column: 1 / 4; }}
.rec .r1 {{ grid-column: 1 / 3; font-size: 25pt; }}
.rec .r2 {{ grid-column: 3; font-size: 22pt; color: var(--ink2); }}
.refsec > h2 {{ font-size: 30pt; border-top-width: .9mm; }}
.refs {{ font-size: 18pt; line-height: 1.3; columns: 2; column-gap: {GUT}mm; }}
.refs li {{ break-inside: avoid; }}
.side {{ grid-column: 4; grid-row: 3 / 5; display: flex; flex-direction: column; gap: 6mm; border-top: 1.4mm solid var(--ink); padding-top: 4mm; }}
.ask h3 {{ font-size: 24pt; }}
.ask ul {{ list-style: none; font-size: 21pt; line-height: 1.25; }}
.ask li {{ padding-left: 7mm; position: relative; margin-top: 1mm; }}
.ask li::before {{ content: "→"; position: absolute; left: 0; color: var(--accent); }}
.qrwrap {{ display: flex; flex-direction: column; align-items: flex-start; gap: 2.5mm; }}
.qrcap {{ font-size: 22pt; font-weight: 700; }}
"""
    fig1 = fig_loop(w3, p, "a1")
    fig2 = fig_search(w2, p, "a2", Hp=98)
    fig3 = fig_flow(w3, p, "a3")
    body = f"""
<div class="page">
{band_html()}
<header class="titleblock" data-m="header">
  <h1>{TITLE}</h1>
  <p class="subtitle">{SUBTITLE}</p>
  <p class="lead">{LEAD}</p>
  <div class="byline">{status_html()}<div>{authors_html()}</div></div>
</header>
<main>
  <section class="sec intro" data-m="intro" style="grid-column:1; grid-row:1">
    <h2><span class="no">1</span>Introduction</h2>
    <p class="question">{QUESTION}</p>
    <h3>Why a fair comparison is hard</h3>
    <p class="why">{WHY_HARD}</p>
    <p class="test">{TEST_LINE}</p>
    <p class="tblcap"><b>Table 1.</b> Unfair ways to win and how the benchmark answers them.</p>
    {unfair_table()}
    <p class="scope">{SCOPE}</p>
  </section>
  <section class="sec method" data-m="method" style="grid-column:2 / 5; grid-row:1">
    <h2><span class="no">2</span>Method</h2>
    <div class="span3">{fig1}<p class="cap">{rich(FIG1_CAP)}</p></div>
    <div class="span2"><h3>Simplified one-state model</h3>{eqn(EQ1, 1)}{defs_html()}<p class="small" style="margin-top:2mm">{MODEL_NOTE}</p></div>
    <div class="c3"><h3>Controller and tuning</h3><p class="small">{CONTROLLER}</p><p class="small">{TUNING}</p></div>
    <div class="c1"><h3>Held identical for both</h3>{held_html()}</div>
    <div class="c23">{fig2}<p class="cap">{FIG2_CAP}</p></div>
    <div class="span3"><h3>Score and planned contrast</h3>
      <div class="scoregrid">
        <div>{eqn(EQ2, 2, "eq2")}</div>
        <div>{eqn(EQ3, 3, "eq3")}</div>
        <p class="small" style="grid-row: 1 / 3; grid-column: 3">{CONTRAST_TXT} {PREREG}</p>
        <p class="small" style="grid-column: 1 / 3">{rich(SCORE_TXT)} $\\Delta_i$ is taken on reserved pair $i$.</p>
      </div>
    </div>
    <div class="span3">{fig3}<p class="cap">{FIG3_CAP}</p></div>
  </section>
  <section class="sec data" data-m="data" style="grid-column:1 / 4; grid-row:2">
    <h2><span class="no">3</span>Data and discussion</h2>
    <div style="grid-column: 1 / 4"><h3>Recorded engineering checks</h3>{checks_html()}</div>
    <p class="checknote">{CHECKS_NOTE}</p>
    <div class="figrow">
      <div>{legacy_fig(300)}</div>
      <div class="status-t"><p class="tblcap" style="margin-top:0"><b>Table 2.</b> Implementation and evaluation status.</p>{status_table()}</div>
    </div>
  </section>
  <section class="sec concl" data-m="concl" style="grid-column:4; grid-row:2">
    <h2><span class="no">4</span>Conclusion</h2>
    <p>{CONCL}</p>
    <h3>Limitations</h3>
    <p class="lim">{LIMITS}</p>
  </section>
  <section class="sec rec" data-m="rec" style="grid-column:1 / 4; grid-row:3">
    <h2><span class="no">5</span>Recommendation</h2>
    <p class="r1">{REC}</p>
    <p class="r2">{APPS}</p>
  </section>
  <section class="sec refsec" data-m="refs" style="grid-column:1 / 4; grid-row:4">
    <h2>References</h2>
    {refs_html()}
  </section>
  <aside class="side" data-m="side">
    {ask_html()}
    {qr_html()}
  </aside>
</main>
</div>"""
    body = body.replace("$\\Delta_i$", math_inline("Δ_{i}")).replace("$i$", math_inline("i"))
    return doc("FusionMind A0 · sketch A · proceedings", css, body)


# ----------------------------------------------------------------------------
# Sketch B: "Lab bench" (dark, 3-column grid + full-width Method bands)
# ----------------------------------------------------------------------------

def sketch_b(z=1.0):
    p = DARK
    M_SIDE, GUT = 26.0, 15.0
    PW, PH = 841 / z, 1189 / z
    Wc = PW - 2 * M_SIDE
    col = (Wc - 2 * GUT) / 3
    w2 = 2 * col + GUT
    css = theme_vars(p, ' --tf: "Barlow"; --qr: 64mm;') + f"""
body {{ font-size: 24pt; line-height: 1.28; }}
.page {{ width: {PW:.2f}mm; height: {PH:.2f}mm; zoom: {z}; padding: 19mm {M_SIDE}mm 17mm; }}
.band {{ display: grid; grid-template-columns: 170mm 1fr 170mm; gap: {GUT}mm; height: 24mm; }}
.slot {{ border-color: #3A4C66; }}
.titleblock {{ margin-top: 8mm; display: grid; grid-template-columns: 1fr; }}
h1 {{ font-size: 92pt; line-height: 1.0; font-weight: 600; letter-spacing: -.012em; }}
.subtitle {{ font-size: 31pt; color: var(--ink2); margin-top: 4mm; }}
.lead {{ font-size: 40pt; line-height: 1.12; font-weight: 600; color: var(--accent); margin-top: 3mm; }}
.byline {{ margin-top: 5mm; display: flex; justify-content: space-between; align-items: baseline; gap: 10mm;
  border-top: .35mm solid var(--rule); border-bottom: .35mm solid var(--rule); padding: 2.6mm 0; }}
.status {{ font-size: 22pt; }}
.authors {{ font-size: 24pt; text-align: right; }}
.affil {{ font-size: 19pt; color: var(--ink2); text-align: right; }}
main {{ flex: 1; min-height: 0; display: grid; grid-template-columns: repeat(3, {col:.3f}mm); column-gap: {GUT}mm; row-gap: 9mm;
  margin-top: 8mm; align-content: start; overflow: hidden; }}
.sec > h2, .bandsec > h2 {{ font-size: 44pt; line-height: 1; font-weight: 600; margin-bottom: 4mm; display: flex; align-items: center; gap: 4mm; }}
.sec > h2::after, .bandsec > h2::after {{ content: ""; flex: 1; height: .5mm; background: var(--rule); }}
h3 {{ font-size: 26pt; font-weight: 600; margin-bottom: 1.6mm; color: var(--ink); }}
p + p {{ margin-top: 2.4mm; }}
.small {{ font-size: 22pt; color: var(--ink2); }}
.cap {{ font-size: 19.5pt; line-height: 1.26; margin-top: 2.2mm; }}
.plate {{ background: var(--plate); border: .35mm solid var(--rule); padding: 5mm 6mm; }}
.question {{ font-size: 38pt; line-height: 1.12; font-weight: 600; margin-bottom: 5mm; }}
.intro .test {{ margin-top: 2.5mm; color: var(--ink2); }}
.scope {{ margin-top: 5mm; font-size: 22pt; color: var(--ink2); border-left: 1mm solid var(--accent); padding-left: 4mm; }}
.mtop {{ display: grid; grid-template-columns: repeat(2, 1fr); column-gap: {GUT}mm; row-gap: 5mm; }}
.mtop .full {{ grid-column: 1 / 3; }}
.eqn .eq {{ font-size: 46pt; }}
.eq2 .eq, .eq3 .eq {{ font-size: 38pt; }}
.defs {{ display: grid; grid-template-columns: auto 1fr; column-gap: 4mm; row-gap: .4mm; font-size: 21pt; margin-top: 2mm; align-items: baseline; }}
.defs dt {{ text-align: right; }} .defs dt .math {{ font-size: 1.2em; }}
.defs dd {{ color: var(--ink2); }}
.band3 {{ grid-column: 1 / 4; display: grid; grid-template-columns: repeat(3, {col:.3f}mm); column-gap: {GUT}mm; align-items: start; }}
.band3 > h2 {{ grid-column: 1 / 4; }}
.held {{ list-style: none; font-size: 22pt; line-height: 1.22; }}
.held li {{ padding-left: 6mm; position: relative; margin-bottom: 1.2mm; }}
.held li::before {{ content: ""; position: absolute; left: 0; top: 3.4mm; width: 2.8mm; height: 2.8mm; border: .5mm solid var(--accent); }}
.scorebox .eqn {{ margin: 1mm 0 2mm; }}
.data {{ display: grid; grid-template-columns: repeat(2, {col:.3f}mm); column-gap: {GUT}mm; row-gap: 5mm; align-content: start; }}
.data > h2 {{ grid-column: 1 / 3; margin-bottom: 0; }}
.checks {{ grid-column: 1 / 3; display: grid; grid-template-columns: repeat(4, 1fr); column-gap: 0; border: .35mm solid var(--rule); background: var(--plate); }}
.check {{ padding: 3mm 4mm 4mm; border-right: .35mm solid var(--rule); }}
.check:last-child {{ border-right: 0; }}
.check .n {{ font-size: 80pt; font-weight: 600; line-height: .95; color: var(--accent); }}
.check .u {{ display: block; font-size: 23pt; font-weight: 600; color: var(--ink); margin-top: 1mm; }}
.check p {{ font-size: 20.5pt; line-height: 1.24; margin-top: 1.5mm; color: var(--ink2); }}
.checknote {{ grid-column: 1 / 3; font-size: 22pt; color: var(--ink2); }}
.legacy .tag {{ font-size: 17pt; padding: .8mm 2.5mm; margin-bottom: 2mm; }}
.legacy img {{ border: .35mm solid var(--rule); }}
.tbl {{ font-size: 21pt; line-height: 1.22; }}
.tbl th {{ border-bottom: .5mm solid var(--accent); padding: 1.2mm 2mm 1.4mm 0; font-size: 19pt; color: var(--ink2); font-weight: 600; }}
.tbl td {{ border-bottom: .3mm solid var(--rule); padding: 1.8mm 3mm 1.8mm 0; }}
.tblcap {{ font-size: 19.5pt; color: var(--ink2); margin-bottom: 1.5mm; }}
.tblcap b {{ color: var(--ink); }}
.concl p {{ font-size: 24pt; }}
.concl .lim {{ font-size: 21.5pt; color: var(--ink2); }}
.concl h3 {{ margin-top: 5mm; }}
.ask {{ margin-top: 6mm; border: .35mm solid var(--rule); padding: 4mm 5mm; background: var(--plate); }}
.ask h3 {{ font-size: 23pt; }}
.ask ul {{ list-style: none; font-size: 21pt; line-height: 1.24; }}
.ask li {{ padding-left: 7mm; position: relative; margin-top: .8mm; }}
.ask li::before {{ content: "→"; position: absolute; left: 0; color: var(--accent); }}
.rec p.r1 {{ font-size: 24pt; }}
.rec p.r2 {{ font-size: 22pt; color: var(--ink2); }}
.recq {{ display: grid; grid-template-columns: 1fr auto; column-gap: 10mm; align-items: start; }}
.qrwrap {{ display: flex; flex-direction: column; align-items: center; gap: 2mm; }}
.qrcap {{ font-size: 20pt; font-weight: 600; }}
.refsec {{ grid-column: 1 / 4; border-top: .35mm solid var(--rule); padding-top: 3mm; display: grid; grid-template-columns: auto 1fr; column-gap: 8mm; }}
.refsec h2 {{ font-size: 26pt; font-weight: 600; }}
.refs {{ font-size: 18pt; line-height: 1.28; color: var(--ink2); }}
.refs .rn {{ color: var(--accent); }}
"""
    fig1 = fig_loop(w2 - 12, p, "b1")
    fig2 = fig_search(col, p, "b2", Hp=86, mid=50)
    fig3 = fig_flow(Wc - 12, p, "b3", unfair=True, now_w=150)
    body = f"""
<div class="page">
{band_html()}
<header class="titleblock" data-m="header">
  <h1>{TITLE}</h1>
  <p class="subtitle">{SUBTITLE}</p>
  <p class="lead">{LEAD}</p>
  <div class="byline">{status_html()}<div>{authors_html()}</div></div>
</header>
<main>
  <section class="sec intro" data-m="intro" style="grid-column:1; grid-row:1">
    <h2>Introduction</h2>
    <p class="question">{QUESTION}</p>
    <h3>Why a fair comparison is hard</h3>
    <p>{WHY_HARD}</p>
    <p class="test">{TEST_LINE}</p>
    <p class="scope">{SCOPE}</p>
  </section>
  <section class="sec method" data-m="method" style="grid-column:2 / 4; grid-row:1">
    <h2>Method</h2>
    <div class="mtop">
      <div class="full plate">{fig1}<p class="cap">{rich(FIG1_CAP)}</p></div>
      <div><h3>Simplified one-state model</h3>{eqn(EQ1, 1)}{defs_html()}</div>
      <div><h3>Controller and tuning</h3><p class="small">{CONTROLLER}</p><p class="small">{TUNING}</p><p class="small">{MODEL_NOTE}</p></div>
    </div>
  </section>
  <section class="bandsec band3" data-m="mband" style="grid-row:2">
    <h2>Method · fair comparison protocol</h2>
    <div class="plate">{fig2}<p class="cap">{FIG2_CAP}</p></div>
    <div><h3>Held identical for both</h3>{held_html()}</div>
    <div class="scorebox"><h3>Score and planned contrast</h3>{eqn(EQ2, 2, "eq2")}<p class="small">{rich(SCORE_TXT)}</p>{eqn(EQ3, 3, "eq3")}<p class="small">{CONTRAST_TXT}</p></div>
  </section>
  <section class="bandsec" data-m="flow" style="grid-column:1 / 4; grid-row:3">
    <div class="plate">{fig3}<p class="cap">{FIG3_CAP_UNFAIR} {PREREG}</p></div>
  </section>
  <section class="sec data" data-m="data" style="grid-column:1 / 3; grid-row:4">
    <h2>Data and discussion</h2>
    <div style="grid-column: 1 / 3"><h3>Recorded engineering checks</h3></div>
    {checks_html()}
    <p class="checknote">{CHECKS_NOTE}</p>
    <div>{legacy_fig(col)}</div>
    <div><p class="tblcap"><b>Table 1.</b> Implementation and evaluation status.</p>{status_table()}</div>
  </section>
  <section class="sec concl" data-m="concl" style="grid-column:3; grid-row:4">
    <h2>Conclusion</h2>
    <p>{CONCL}</p>
    <h3>Limitations</h3>
    <p class="lim">{LIMITS}</p>
    {ask_html()}
  </section>
  <section class="sec rec" data-m="rec" style="grid-column:1 / 4; grid-row:5">
    <h2>Recommendation</h2>
    <div class="recq"><div><p class="r1">{REC}</p><p class="r2">{APPS}</p></div>{qr_html()}</div>
  </section>
  <section class="refsec" data-m="refs" style="grid-row:6">
    <h2>References</h2>
    {refs_html()}
  </section>
</main>
</div>"""
    return doc("FusionMind A0 · sketch B · lab bench", css, body)


# ----------------------------------------------------------------------------
# Sketch C: organizer template, literal header, central composite schematic
# ----------------------------------------------------------------------------

def sketch_c(z=1.0):
    p = LIGHT
    M_SIDE, GUT = 26.0, 14.0
    PW, PH = 841 / z, 1189 / z
    Wc = PW - 2 * M_SIDE
    left_w = 0.385 * (Wc - GUT)
    right_w = Wc - GUT - left_w
    css = theme_vars(p, ' --tf: "Text"; --qr: 64mm; --bar: #1B1D22;') + f"""
body {{ font-size: 24pt; line-height: 1.3; }}
.page {{ width: {PW:.2f}mm; height: {PH:.2f}mm; zoom: {z}; padding: 18mm {M_SIDE}mm 16mm; }}
.thead {{ display: grid; grid-template-columns: 150mm 1fr 150mm; border-top: 3mm solid var(--bar); border-bottom: 3mm solid var(--bar); }}
.thead .slot {{ border: 0; border-right: 3mm solid var(--bar); }}
.thead .slot:last-child {{ border-right: 0; border-left: 3mm solid var(--bar); }}
.thead .centre {{ padding: 5mm 8mm 6mm; text-align: center; display: flex; flex-direction: column; align-items: center; }}
.flag {{ width: 64mm; height: 32mm; border: .35mm dashed var(--rule); display: flex; align-items: center; justify-content: center; color: var(--mute); font-size: 15pt; }}
.country {{ font-size: 22pt; letter-spacing: .12em; color: var(--mute); margin: 2.5mm 0 2mm; border-bottom: .35mm solid var(--rule); padding: 0 6mm 2mm; }}
h1 {{ font-size: 90pt; line-height: 1.0; font-weight: 700; letter-spacing: -.02em; }}
.under {{ display: grid; grid-template-columns: 1fr auto; column-gap: 10mm; align-items: end; margin-top: 4mm; }}
.subtitle {{ font-size: 30pt; font-style: italic; color: var(--ink2); }}
.lead {{ font-size: 38pt; line-height: 1.12; font-weight: 700; color: var(--accent); margin-top: 2mm; }}
.status {{ font-size: 22pt; margin-top: 2.5mm; }}
.authors {{ font-size: 24pt; text-align: right; }}
.affil {{ font-size: 19pt; color: var(--ink2); text-align: right; }}
main {{ flex: 1; min-height: 0; display: grid; grid-template-columns: {left_w:.2f}mm {right_w:.2f}mm; column-gap: {GUT}mm; row-gap: 0;
  margin-top: 5mm; align-content: start; overflow: hidden; }}
.cell {{ padding: 0 0 7mm; }}
.cell > h2 {{ font-size: 26pt; letter-spacing: .1em; font-weight: 700; text-transform: uppercase; margin: 0 0 4mm; padding-top: 4mm; border-top: 3mm solid var(--bar); }}
.vbar {{ border-left: 3mm solid var(--bar); padding-left: {GUT - 3}mm; margin-left: -{GUT}mm; }}
h3 {{ font-size: 26pt; font-weight: 700; margin-bottom: 1.6mm; }}
p + p {{ margin-top: 2.4mm; }}
.small {{ font-size: 22pt; color: var(--ink2); }}
.cap {{ font-size: 19.5pt; line-height: 1.26; margin-top: 2mm; }}
.question {{ font-size: 40pt; line-height: 1.12; font-weight: 700; margin-bottom: 5mm; }}
.intro .test {{ margin-top: 2mm; font-style: italic; }}
.tbl {{ font-size: 21pt; line-height: 1.22; }}
.tbl th {{ border-top: .7mm solid var(--ink); border-bottom: .35mm solid var(--ink); padding: 1.4mm 2mm 1.4mm 0; font-size: 19pt; color: var(--ink2); }}
.tbl td {{ border-bottom: .25mm solid var(--hair); padding: 1.6mm 3mm 1.6mm 0; }}
.tbl tr:last-child td {{ border-bottom: .7mm solid var(--ink); }}
.tblcap {{ font-size: 19.5pt; color: var(--ink2); margin: 5mm 0 1mm; }}
.tblcap b {{ color: var(--ink); }}
.scope {{ margin-top: 5mm; font-size: 22pt; color: var(--ink2); }}
.hero {{ background: var(--plate); padding: 5mm 6mm 4mm; }}
.hero .lbl {{ font-weight: 700; font-size: 22pt; margin: 1mm 0 1.5mm; }}
.hero .lbl i {{ font-style: normal; color: var(--accent); margin-right: 2mm; }}
.herorow {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; margin-top: 3mm; }}
.eqn .eq {{ font-size: 44pt; }}
.eq2 .eq, .eq3 .eq {{ font-size: 36pt; }}
.defs {{ display: grid; grid-template-columns: auto 1fr auto 1fr; column-gap: 3.5mm; row-gap: .4mm; font-size: 21pt; margin-top: 2mm; align-items: baseline; }}
.defs dt {{ text-align: right; }} .defs dt .math {{ font-size: 1.2em; }}
.defs dd {{ color: var(--ink2); padding-right: 5mm; }}
.mcols {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 10mm; margin-top: 4mm; }}
.held {{ list-style: none; font-size: 21pt; line-height: 1.22; }}
.held li {{ padding-left: 6mm; position: relative; margin-bottom: 1.1mm; }}
.held li::before {{ content: ""; position: absolute; left: 0; top: 3.3mm; width: 2.8mm; height: 2.8mm; background: var(--accent); }}
.checks {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; row-gap: 4mm; }}
.check {{ border-top: .6mm solid var(--accent); padding-top: 1.5mm; }}
.check .n {{ font-size: 66pt; font-weight: 700; line-height: .95; color: var(--accent); }}
.check .u {{ font-size: 22pt; font-weight: 700; color: var(--ink); margin-left: 2mm; }}
.check p {{ font-size: 20.5pt; line-height: 1.24; margin-top: 1mm; }}
.checknote {{ font-size: 21pt; color: var(--ink2); font-style: italic; margin: 3mm 0 4mm; }}
.legacy .tag {{ font-size: 17pt; padding: .8mm 2.5mm; margin-bottom: 2mm; }}
.concl p {{ font-size: 24pt; }}
.concl .lim {{ font-size: 21.5pt; color: var(--ink2); }}
.concl h3 {{ margin-top: 4mm; }}
.ask {{ margin-top: 5mm; }}
.ask h3 {{ font-size: 23pt; }}
.ask ul {{ list-style: none; font-size: 21pt; line-height: 1.24; }}
.ask li {{ padding-left: 7mm; position: relative; margin-top: .8mm; }}
.ask li::before {{ content: "→"; position: absolute; left: 0; color: var(--accent); }}
.full {{ grid-column: 1 / 3; }}
.recrow {{ display: grid; grid-template-columns: 1.25fr 1fr; column-gap: 12mm; }}
.recrow .r1 {{ font-size: 25pt; }} .recrow .r2 {{ font-size: 22pt; color: var(--ink2); }}
.refrow {{ display: grid; grid-template-columns: 1fr auto; column-gap: 12mm; align-items: start; }}
.refs {{ font-size: 18pt; line-height: 1.3; }}
.refs li + li {{ margin-top: 1.5mm; }}
.qrwrap {{ display: flex; flex-direction: column; align-items: center; gap: 2mm; }}
.qrcap {{ font-size: 20pt; font-weight: 700; }}
"""
    hero_w = Wc - 12
    fig1 = fig_loop(hero_w, p, "c1", top=29, bh=45)
    half = (hero_w - 8) / 2
    fig2 = fig_search(half, p, "c2", Hp=84, mid=48)
    fig3 = fig_flow(half, p, "c3", now_w=88)
    lw = left_w
    body = f"""
<div class="page">
<div class="thead">
  <div class="slot" id="SLOT-EVENT-LOGO"><span>Event logo</span></div>
  <div class="centre" data-m="header">
    <div class="flag" id="SLOT-FLAG">Flag</div>
    <div class="country" id="SLOT-COUNTRY">COUNTRY OF ORIGIN</div>
    <h1>{TITLE}</h1>
  </div>
  <div class="slot" id="SLOT-ORGANIZER-LOGO"><span>Organizer logo</span></div>
</div>
<div class="under"><div><p class="subtitle">{SUBTITLE}</p><p class="lead">{LEAD}</p>{status_html()}</div><div>{authors_html()}</div></div>
<main>
  <section class="cell intro" data-m="intro">
    <h2>Introduction</h2>
    <p class="question">{QUESTION}</p>
    <h3>Why a fair comparison is hard</h3>
    <p>{WHY_HARD}</p>
    <p class="test">{TEST_LINE}</p>
    <p class="tblcap"><b>Table 1.</b> Unfair ways to win and the benchmark’s answer.</p>
    {unfair_table()}
    <p class="scope">{SCOPE}</p>
  </section>
  <section class="cell method vbar" data-m="method">
    <h2>Method</h2>
    <h3>Simplified one-state model</h3>
    {eqn(EQ1, 1)}{defs_html()}
    <p class="small" style="margin-top:2mm">{MODEL_NOTE}</p>
    <div class="mcols">
      <div><h3>Controller and tuning</h3><p class="small">{CONTROLLER}</p><p class="small">{TUNING}</p></div>
      <div><h3>Held identical for both</h3>{held_html()}</div>
    </div>
    <h3 style="margin-top:4mm">Score and planned contrast</h3>
    <div class="mcols" style="margin-top:0">
      <div>{eqn(EQ2, 2, "eq2")}<p class="small">{rich(SCORE_TXT)}</p></div>
      <div>{eqn(EQ3, 3, "eq3")}<p class="small">{CONTRAST_TXT}</p></div>
    </div>
  </section>
  <section class="cell full" data-m="hero">
    <div class="hero">
      <p class="lbl"><i>(a)</i>One-state feedback loop</p>
      {fig1}
      <div class="herorow">
        <div><p class="lbl"><i>(b)</i>Two searches, same budget · schematic, not data</p>{fig2}</div>
        <div><p class="lbl"><i>(c)</i>Planned workflow · protected steps pending</p>{fig3}</div>
      </div>
      <p class="cap"><b>Figure 1.</b> The benchmark at a glance. (a) The PID controller acts on the error, the accumulated error and a filtered derivative; the command is clipped, then delayed. (b) Grid search scores a fixed set of gain combinations; cross-entropy search refits its sampling distribution to the top-ranked candidates [2]. (c) Rules and gains are frozen before the held-out test.</p>
    </div>
  </section>
  <section class="cell data" data-m="data">
    <h2>Data and discussion</h2>
    <h3>Recorded engineering checks</h3>
    {checks_html()}
    <p class="checknote">{CHECKS_NOTE}</p>
    {legacy_fig(lw if lw < 300 else 300)}
    <p class="tblcap"><b>Table 2.</b> Implementation and evaluation status.</p>
    {status_table()}
  </section>
  <section class="cell concl vbar" data-m="concl">
    <h2>Conclusion</h2>
    <p>{CONCL}</p>
    <h3>Limitations</h3>
    <p class="lim">{LIMITS}</p>
    {ask_html()}
  </section>
  <section class="cell full rec" data-m="rec">
    <h2>Recommendation</h2>
    <div class="recrow"><p class="r1">{REC}</p><p class="r2">{APPS}</p></div>
  </section>
  <section class="cell full" data-m="refs">
    <h2>References</h2>
    <div class="refrow">{refs_html()}{qr_html()}</div>
  </section>
</main>
</div>"""
    return doc("FusionMind A0 · sketch C · organizer template", css, body)


# Uniform scale that fits each sketch on the A0 sheet (sketches only; the final poster is 1:1).
SKETCH_Z = {"a": 0.915, "b": 0.94, "c": 0.845}


def main():
    (SRC / "sketch-a.html").write_text(sketch_a(SKETCH_Z["a"]), encoding="utf-8")
    (SRC / "sketch-b.html").write_text(sketch_b(SKETCH_Z["b"]), encoding="utf-8")
    (SRC / "sketch-c.html").write_text(sketch_c(SKETCH_Z["c"]), encoding="utf-8")
    print("wrote sketch-a.html, sketch-b.html, sketch-c.html")


if __name__ == "__main__":
    main()
