"""Checks of the REAL running app (plain words, output gauge, Mars example, Try to cheat).

Start the app first (offline, one instance):
    .venv\\Scripts\\python.exe dashboard/run.py --port 8501 --headless
Then, with a Python that has Playwright (kept outside the project's lock file):
    C:\\Projects\\fm-tools\\venv\\Scripts\\python.exe dashboard/design/final/check_app.py --out <a scratch file>

The app has two views (backend/mode.py). The checks read from the running app
which one it is: the jury view (the default: one controller on the bench, no
Mars example, no display keys, no result screen at all) or the developer view.
The parts about the Mars example run in the developer view only; in the jury
view the sweep checks instead that the bench holds no Mars example.

What it measures on every screen, in both themes, at 390, 1024, 1366, 1440 and 1920:
console errors (0), requests to another host (0), horizontal overflow (none),
one viewport on desktop sizes, targets >= 44 px, one h1 and one "What you're
looking at" sentence, the nameplate, banned wording, study jargon (none outside
the "advanced" disclosure), the practice label on every number, text contrast
(WCAG AA), smallest text, no extra keys.

On the bench, in every size: no block of the display runs over its neighbour
(the hardest case with the longest names included), the sentence under the display against the
run's own numbers, the output gauge against the simulator output step by step (needle, reading,
target mark, frame-synced with the scope), and the Mars example (no label
collides with another at any half step, captions on screen, no mission
figure). On Try to cheat: the five steps of the science owner's checklist in
order (unchanged copy: match; one newline: mismatch, the file named, the "Say"
sentence; unreadable and missing: could not finish; restored: match), the key
named after the next step, the scope on the screen throughout. Once: keyboard use, reduced motion (static final frame + a play key on
both displays), the link from the run to the Mars example, fonts, the browser
simulator against the Python backend (self-check on load; ``--parity FILE``
adds random cases made by parity_cases.py; developer view).

``--shots DIR`` saves screenshots for the reviewer's own eyes (they are not a
deliverable). ``--sizes/--themes/--screens --sweep-only --out FILE`` give a
quick partial run.

Read-only: it loads pages and clicks keys. One browser at a time.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
DASH = HERE.parents[1]
# 1280x720 is below the one-viewport sizes on purpose: there the page must scroll, with nothing overlapping or cut off
SIZES = {
    "390": (390, 844),
    "1024": (1024, 768),
    "1280": (1280, 720),
    "1366": (1366, 768),
    "1440": (1440, 900),
    "1920": (1920, 1080),
}
DESKTOP = ("1366", "1440", "1920")  # one viewport is required here
SCREENS = ("overview", "break", "results", "tamper")
THEMES = ("light", "dark")


def _claims():
    spec = importlib.util.spec_from_file_location(
        "fm_claims", DASH / "backend" / "claims.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CLAIMS = _claims()
# Text with a digit that is a name or a count, not a measured number.
NOT_A_NUMBER = (
    r"^File checks (passed|run): \d+ of \d+$",
    r"^(episodes\.csv|inputs|run) [0-9a-f]{4}…[0-9a-f]{4}$",  # a short fingerprint: an identifier
    r"^Simulator check( failed)?: \d+\s+of\s+\d+\s+runs match the study's code\.$",  # a count of checks, like the line above
)
# Study jargon a visitor must not have to read (round 4 brief, sections 2 and 6).
JARGON = re.compile(
    r"\b(IAE|ITAE|saturat\w*|in-sample|dev|splits?|manifest\w*|payload|setpoint|settling|Python)\b",
    re.IGNORECASE,
)
GAINS = re.compile(r"\bK[pid]\b")  # allowed inside the "advanced" disclosure only
OVERSHOOT_EXPLAINED = "overshoot: how far it swings past the target"
# The Mars example gives a ratio or nothing: never a mission figure.
MISSION_FIGURE = re.compile(
    r"\d\s*(days?|months?|years?|km|AU|m/s|kg|tonnes?|N\b|hours?)", re.IGNORECASE
)
MAPPING_LINE = "Plume length = output. Drift off the arc = output error at that moment."
# Try to cheat, step by step: the state after each press of the orange key, the label the key
# then shows (lower case on the screen) and the sentences the screen must hold. The scope of the
# check (CLAIMS.CHECK_SCOPE) is on the screen in every state.
CHEAT_STEPS = {
    "start": ("Check an unchanged copy", (CLAIMS.CHECKER, "one step at a time")),
    "unchanged": ("Add one newline to the episode file", (CLAIMS.COPY_MATCHES,)),
    "newline": (
        "Make the episode file unreadable",
        (CLAIMS.CHANGE_DETECTED, CLAIMS.COPY_MISMATCH, CLAIMS.CHECK_SAY),
    ),
    "unreadable": (
        "Remove the episode file",
        ("Verification could not finish: the episode file cannot be read.",),
    ),
    "missing": (
        "Restore the copy from the original",
        ("Verification could not finish: the episode file is missing.",),
    ),
    "restored": (
        "Start again",
        (
            "Restored practice copy: matches the reference.",
            "The temporary folder is deleted.",
        ),
    ),
}
# A sentence that ranks two controllers: none may reach a visitor (jury view).
RANKING = re.compile(
    r"did better|better than|worse than|as large as|as far as|wasted|shorter is better|lower is better",
    re.IGNORECASE,
)

PAGE_JS = r"""() => {
  const main = document.querySelector('.stMain');
  const out = {vw: innerWidth, vh: innerHeight, docW: document.documentElement.scrollWidth,
    mainW: [main.scrollWidth, main.clientWidth], mainH: [main.scrollHeight, main.clientHeight]};
  out.h1 = [...document.querySelectorAll('h1')].map(h => h.textContent.trim());
  out.text = document.querySelector('.stMainBlockContainer').innerText;
  out.small = [];
  for (const el of document.querySelectorAll('.stMainBlockContainer button, .stMainBlockContainer a[href], .stMainBlockContainer select, .stMainBlockContainer input')) {
    const r = el.getBoundingClientRect();
    if (r.width && r.height && (r.width < 43.5 || r.height < 43.5)) out.small.push(el.textContent.trim().slice(0, 24) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }
  out.keys = [...document.querySelectorAll('.stMainBlockContainer button')].filter(e => e.getBoundingClientRect().width > 0).length;
  out.outside = [];
  for (const el of document.querySelectorAll('.stMainBlockContainer *')) {
    const r = el.getBoundingClientRect();
    if (r.width && (r.right > innerWidth + 1 || r.left < -1)) { out.outside.push(el.tagName); if (out.outside.length > 4) break; }
  }
  return out;
}"""

# Every word a visitor can read or hear, the "advanced" disclosure left out.
WORDS_JS = r"""(rootSelector) => {
  const root = document.querySelector(rootSelector) || document.body, out = [];
  const shown = (el) => !el.closest('script, style, noscript, .adv, [hidden]') && (!el.checkVisibility || el.checkVisibility());
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const el = walker.currentNode.parentElement, text = walker.currentNode.textContent.trim();
    if (text && el && shown(el)) out.push(text);
  }
  for (const el of root.querySelectorAll('[aria-label], [title], [alt], [placeholder]')) {
    if (!shown(el)) continue;
    for (const a of ['aria-label', 'title', 'alt', 'placeholder']) if (el.getAttribute(a)) out.push(el.getAttribute(a));
  }
  return out.join(' \n ');
}"""

# Runs in the page and in the bench frame: contrast, text size, numbers without the practice label.
TEXT_JS = r"""(notNumber) => {
  const parse = (c) => { const m = c && c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const bgOf = (el) => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a > 0.99) return c; } return null; };
  const allow = notNumber.map(s => new RegExp(s, 'i'));
  const res = {contrast: [], tiny: [], minRatio: 99, minText: 99, minTextWhat: '', unlabelled: [], count: 0};
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, text = node.textContent.trim(), el = node.parentElement;
    if (!text || !el || el.closest('script, style, [hidden], .sr-only, option, noscript, header')) continue;
    const cs = getComputedStyle(el), box = el.getBoundingClientRect();
    if (cs.visibility === 'hidden' || cs.display === 'none' || !box.width || !box.height) continue;
    if (box.width <= 1.5 && box.height <= 1.5) continue;  // clipped to a dot: for screen readers only
    if (el.closest('button:disabled')) continue;
    const svg = el.closest('svg'), isSvg = !!svg && el !== svg;
    // the colour the letters are painted in (a pressed badge fills its text apart from its border colour)
    const fg = parse(isSvg ? cs.fill : (cs.webkitTextFillColor || cs.color)), bg = bgOf(isSvg ? svg.parentElement : el);
    if (!fg || !bg) continue;
    let opacity = 1;
    for (let e = el; e; e = e.parentElement) opacity *= parseFloat(getComputedStyle(e).opacity);
    const a = fg.a * opacity, mix = {r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a)};
    const l1 = lum(mix), l2 = lum(bg), ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    let size = parseFloat(cs.fontSize);
    if (isSvg) {
      // a drawing is often shown smaller than drawn: measure the letters as they are on the screen
      let k = 0;
      try { const bb = el.getBBox(); if (bb && bb.height > 0) k = el.getBoundingClientRect().height / bb.height; } catch (e) { k = 0; }
      if (!k && svg.viewBox.baseVal && svg.viewBox.baseVal.width) {
        const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
        k = Math.min(r.width / vb.width, r.height / vb.height);
      }
      if (k) size *= k;
    }
    const large = size >= 24 || (size >= 18.66 && parseInt(cs.fontWeight, 10) >= 600), need = large ? 3 : 4.5;
    res.count += 1;
    if (ratio < res.minRatio) res.minRatio = ratio;
    if (size < res.minText) { res.minText = size; res.minTextWhat = text.slice(0, 28); }
    if (size < 11.95) res.tiny.push(size.toFixed(1) + ' px "' + text.slice(0, 28) + '"');
    if (ratio < need) res.contrast.push('"' + text.slice(0, 28) + '" ' + ratio.toFixed(2) + ' < ' + need);
    if (/\d/.test(text)) {
      const scope = el.closest('[data-practice]');
      const labelled = scope && scope.querySelector('.tag');
      if (!labelled && !allow.some(re => re.test(text)) && !el.closest('[data-evidence]')) res.unlabelled.push(text.slice(0, 40));
    }
  }
  res.minRatio = Math.round(res.minRatio * 100) / 100; res.minText = Math.round(res.minText * 10) / 10;
  return res;
}"""

FRAME_JS = r"""() => {
  const b = window.FMBench, d = document.documentElement, out = {}, c = b && b.check;
  out.check = c ? {ok: c.ok, runs: c.runs, same: c.same, hashes: c.hashes, hashSame: c.hashSame, worst: c.worstMetric, lines: c.lines, linesSame: c.linesSame} : null;
  out.phase = b ? b.phase() : null; out.fit = d.classList.contains('fit'); out.view = b ? b.state.view : null;
  out.solo = !!(b && b.solo);
  // what a visitor can pick, and what could rank two controllers (jury view: two names, one picker, no table)
  out.pickers = [...document.querySelectorAll('select[data-ctrl]')].map(s => [...s.options].map(o => o.textContent.trim()));
  out.tables = document.querySelectorAll('table').length;
  out.channels = document.querySelectorAll('.lcd-top .ch').length;
  out.inner = [innerWidth, innerHeight]; out.doc = [d.scrollWidth, d.scrollHeight];
  out.h1 = [...document.querySelectorAll('h1')].map(h => h.textContent.trim());
  out.text = document.body.innerText;
  out.small = [];
  for (const el of document.querySelectorAll('button, select, input, summary')) {
    const r = el.getBoundingClientRect();
    if (r.width && r.height && (r.width < 43.5 || r.height < 43.5)) out.small.push((el.id || el.textContent.trim().slice(0, 16)) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }
  out.keys = [...document.querySelectorAll('button')].filter(e => e.getBoundingClientRect().width > 0).length;
  out.fonts = {barlow: document.fonts.check('500 16px Barlow'), mono: document.fonts.check('400 16px "Martian Mono"')};
  out.stamp = document.querySelector('[data-stamp]').innerText.replace(/\s+/g, ' ');
  out.play = !document.querySelector('[data-play]').hidden;
  // the jury view holds no Mars example and no key to switch the display
  out.mission = !!document.querySelector('[data-pane="mission"], [data-mission], [data-view]');
  // the scope's axis title, drawn by bench.js (the first text of the chart)
  const axis = document.querySelector('[data-chart] text.ch-tick');
  out.axis = axis ? axis.textContent : '';
  const key = document.querySelector('[data-run]').getBoundingClientRect(), fe = window.frameElement.getBoundingClientRect();
  out.runKeyBottom = Math.round(fe.top + key.bottom);   // in the page's own coordinates
  // the caption of the display in use: on the screen, not cut off
  const cap = document.querySelector('.pane:not([hidden]) .cap-main'), r = cap.getBoundingClientRect();
  out.caption = {text: cap.innerText.trim(), shown: r.height > 8 && r.width > 40 && r.left >= -1 && r.right <= innerWidth + 1 && (!out.fit || r.bottom <= innerHeight + 1)};
  // nothing in the display may run over its neighbour: every block holds its own content
  // (a frame that fits its window can still squeeze one block until its text lies on the next one)
  out.clash = [];
  const lcd = document.querySelector('.lcd');
  for (const el of [lcd, ...lcd.children, ...document.querySelectorAll('.pane:not([hidden]) > *, .pane:not([hidden]) .m-side')]) {
    if (!el.getClientRects().length || el.classList.contains('sr-only')) continue;
    const dy = el.scrollHeight - el.clientHeight, dx = el.scrollWidth - el.clientWidth;
    if (dy > 2 || dx > 2) out.clash.push(String(el.className || el.tagName).split(' ')[0] + ' holds ' + dx + 'x' + dy + ' px more than its box');
  }
  // text rows of each column head of the score table (the cells of one table row share its height, so count the lines)
  out.heads = [...document.querySelectorAll('.readouts thead th')].map(e => {
    const range = document.createRange(); range.selectNodeContents(e);
    return new Set([...range.getClientRects()].map(q => Math.round(q.top))).size;
  });
  return out;
}"""

# After a run: the sentence on the screen against the numbers of that run.
VERDICT_JS = r"""() => {
  const last = window.FMBench.last();
  if (!last || !last.verdict) return null;
  if (window.FMBench.solo) {
    // one controller: the sentence is that run's own, worked out again here from its numbers
    const run = last.runs[0], line = document.querySelector('[data-verdict]');
    return {solo: true, shown: line.innerText.replace(/\s+/g, ' ').trim(),
      said: window.FMSim.storyFor(run).replace(/\s+/g, ' ').trim(), failed: [!!run.failure], settled: run.settled,
      size: parseFloat(getComputedStyle(line.querySelector('[data-verdict-rest]')).fontSize),
      names: [document.querySelector('.lcd-top [data-name="a"]').textContent], wantNames: [run.ctrl.label],
      face: [...document.querySelectorAll('[data-gauges] .g-face')].map(e => e.textContent)};
  }
  const A = last.runs[0], B = last.runs[1], v = last.verdict;
  let want;
  if (A.failure && B.failure) want = 'none';
  else if (A.failure || B.failure) want = A.failure ? 'b' : 'a';
  else { const lo = Math.min(A.iae, B.iae), hi = Math.max(A.iae, B.iae); want = hi <= 0 || hi / lo < 1.1 ? 'tie' : (A.iae < B.iae ? 'a' : 'b'); }
  const shown = document.querySelector('[data-verdict]').innerText.replace(/\s+/g, ' ').trim();
  const low = (id) => document.querySelector('[data-cell="' + id + '"]').classList.contains('lower');
  const badge = document.querySelector('[data-verdict-badge]');
  return {shown, said: (v.lead + ': ' + v.rest).replace(/\s+/g, ' ').trim(), winner: v.winner, want,
    marks: [low('iae-a'), low('iae-b')], wantMarks: [want === 'a', want === 'b'],
    badge: badge.hidden ? '' : badge.textContent.trim().toLowerCase(), wantBadge: want === 'a' || want === 'b' ? want : '',
    size: parseFloat(getComputedStyle(document.querySelector('.v-lead')).fontSize),
    failed: [!!A.failure, !!B.failure], wasted: document.querySelector('[data-waste-line]').textContent,
    wantWasted: (v.wasted.indexOf('No comparison') === 0 ? '' : 'Bars: ') + v.wasted,
    names: ['a', 'b'].map(k => document.querySelector('.readouts [data-name="' + k + '"]').textContent), wantNames: [A.ctrl.label, B.ctrl.label],
    face: [...document.querySelectorAll('[data-gauges] .g-face')].map(e => e.textContent)};
}"""

# The gauge: two dials, and at every sampled moment the needle, the reading and the
# target mark equal the simulator output of the run that the scope draws.
GAUGE_JS = r"""() => {
  const b = window.FMBench, last = b.last(), sc = b.scale, out = {bad: [], samples: 0};
  const ks = b.solo ? ['a'] : ['a', 'b'];   // one dial for a visitor, two in the developer view
  const dials = [...document.querySelectorAll('[data-gauges] .g-dial')];
  out.dials = dials.length; out.want = ks.length;
  out.ticks = dials.map(d => d.querySelectorAll('.g-tick').length);
  out.nums = dials.map(d => [...d.querySelectorAll('.g-num')].map(n => n.textContent).join(' '));
  out.band = dials.map(d => (d.querySelector('.g-band').getAttribute('d') || '').length > 0);
  out.font = getComputedStyle(document.querySelector('.g-val')).fontFamily;
  out.dash = ks.map(k => getComputedStyle(document.querySelector('.g-' + k + ' .g-needle')).strokeDasharray);
  out.scopeDash = ks.map(k => getComputedStyle(document.querySelector('[data-chart] polyline.s-' + k)).strokeDasharray);
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const ang = (v) => ((clamp(v, sc.min - 0.06, sc.max + 0.06) - (sc.min + sc.max) / 2) / ((sc.max - sc.min) / 2)) * sc.sweep;
  const at = (s, t) => { const k = Math.floor(t), f = t - k; return k + 1 < s.length ? s[k] + (s[k + 1] - s[k]) * f : s[s.length - 1]; };
  const rot = (el) => parseFloat((el.getAttribute('transform') || '').replace('rotate(', ''));
  const ev = b.events(), from = ev.dist >= 0 ? ev.dist : ev.first >= 0 ? ev.first : 0;
  for (const t of [0, 3, 7.5, 12, 18.25, 24, 30.5, 36, 41.75, sc.steps - 1]) {
    b.seek(t);
    const rest = t >= sc.steps - 1;
    const full = Math.floor(t), want = full + 1 + (t > full && full + 1 < sc.steps ? 1 : 0);
    ks.forEach((k, i) => {
      const d = document.querySelector('.g-' + k), y = at(last.runs[i].y, t);
      const got = rot(d.querySelector('.g-needle').parentNode);
      const pts = document.querySelector('[data-chart] polyline.s-' + k).getAttribute('points').split(' ').length;
      const shown = d.querySelector('.g-val').textContent.replace(/−/g, '-'), read = parseFloat(shown);
      out.samples += 1;
      if (!(Math.abs(got - ang(y)) <= 0.011)) out.bad.push(k + ' at step ' + t + ': needle ' + got + ', simulator ' + ang(y).toFixed(2));
      if (!rest && !(Math.abs(read - y) <= 0.0051)) out.bad.push(k + ' at step ' + t + ': reading ' + read + ', simulator ' + y);
      if (rest) {
        // sealed: the range since the last event (lowest and highest output), never the last instant alone
        const part = last.runs[i].y.slice(from), lo = Math.min(...part), hi = Math.max(...part), m = shown.match(/^(-?[\d.]+)–(-?[\d.]+)$/);
        if (!m || Math.abs(parseFloat(m[1]) - lo) > 0.0501 || Math.abs(parseFloat(m[2]) - hi) > 0.0501) out.bad.push(k + ' at rest: reading "' + shown + '", range ' + lo.toFixed(3) + ' to ' + hi.toFixed(3));
        // the reading stays clear of the dial's numerals
        const vb = d.querySelector('.g-val').getBoundingClientRect();
        for (const num of d.querySelectorAll('.g-num')) { const nb = num.getBoundingClientRect();
          if (Math.min(vb.right, nb.right) - Math.max(vb.left, nb.left) > 0.5 && Math.min(vb.bottom - 3, nb.bottom - 3) - Math.max(vb.top + 3, nb.top + 3) > 0.5) out.bad.push(k + ' at rest: the reading "' + shown + '" covers the numeral ' + num.textContent); }
      }
      if (pts !== want) out.bad.push(k + ' at step ' + t + ': scope has ' + pts + ' points, expected ' + want);
      const mark = rot(d.querySelector('.g-bug').parentNode), r = at(last.inputs.setpoint, t);
      if (!(Math.abs(mark - ang(r)) <= 0.011)) out.bad.push(k + ' at step ' + t + ': target mark ' + mark + ', target ' + ang(r).toFixed(2));
    });
  }
  b.seek(sc.steps - 1);
  return out;
}"""

# The Mars example on the screen: no label over another at any half step of the run, no line through the key.
MISSION_JS = r"""() => {
  const b = window.FMBench, sc = b.scale, pane = document.querySelector('[data-pane="mission"]'), svg = pane.querySelector('[data-mission]');
  const out = {pairs: [], clipped: [], frames: 0}, seen = {};
  const sb = svg.getBoundingClientRect();
  const box = (e) => { const r = e.getBoundingClientRect(); return {n: e.textContent.trim().slice(0, 24), x0: r.left + 1, y0: r.top + 2, x1: r.right - 1, y1: r.bottom - 2}; };
  // points along every line of the drawing (the drawing is in screen pixels: its viewBox is its own size)
  const dots = () => {
    const pts = [];
    for (const e of svg.querySelectorAll('ellipse')) {
      const cx = +e.getAttribute('cx'), cy = +e.getAttribute('cy'), rx = +e.getAttribute('rx'), ry = +e.getAttribute('ry');
      for (let k = 0; k < 720; k++) pts.push([sb.left + cx + rx * Math.cos(k * Math.PI / 360), sb.top + cy + ry * Math.sin(k * Math.PI / 360)]);
    }
    for (const e of svg.querySelectorAll('polyline')) {
      const p = (e.getAttribute('points') || '').trim().split(/\s+/).filter(Boolean).map(s => s.split(',').map(Number));
      for (let k = 1; k < p.length; k++) for (let u = 0; u <= 1; u += 0.25) pts.push([sb.left + p[k - 1][0] + (p[k][0] - p[k - 1][0]) * u, sb.top + p[k - 1][1] + (p[k][1] - p[k - 1][1]) * u]);
    }
    return pts;
  };
  for (let t = 0; t <= sc.steps - 1; t += 0.5) {
    b.seek(t); out.frames += 1;
    const inside = [...svg.querySelectorAll('text')].filter(e => e.textContent.trim()).map(box);
    const strip = [...pane.querySelectorAll('.m-key, .m-scale')].filter(e => e.getBoundingClientRect().width > 0).map(box);
    for (const a of inside) if ((a.x0 < sb.left - 1 || a.x1 > sb.right + 1 || a.y0 < sb.top - 3 || a.y1 > sb.bottom + 3) && !seen['c' + a.n]) { seen['c' + a.n] = 1; out.clipped.push(a.n); }
    // the key under the drawing: no orbit, arc or track may run through its words
    const lines = dots();
    for (const a of strip) if (!seen['l' + a.n] && lines.some(p => p[0] > a.x0 && p[0] < a.x1 && p[1] > a.y0 && p[1] < a.y1)) { seen['l' + a.n] = 1; out.pairs.push('a line of the drawing x ' + a.n + ' (step ' + t + ')'); }
    const items = inside.concat(strip);
    for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const a = items[i], c = items[j];
      if (Math.min(a.x1, c.x1) - Math.max(a.x0, c.x0) > 0 && Math.min(a.y1, c.y1) - Math.max(a.y0, c.y0) > 0 && !seen[a.n + c.n]) { seen[a.n + c.n] = 1; out.pairs.push(a.n + ' x ' + c.n + ' (step ' + t + ')'); }
    }
  }
  b.seek(sc.steps - 1);
  out.text = pane.innerText;
  out.title = pane.querySelector('.m-title').innerText.trim();
  out.scale = pane.querySelector('[data-scale-note]').innerText.trim();
  out.keys = [...pane.querySelectorAll('button')].map(e => e.getAttribute('data-fly'));
  out.names = [...pane.querySelectorAll('[data-fly] [data-name]')].map(e => e.textContent.trim());
  out.pickers = [...document.querySelectorAll('select[data-ctrl]')].map(s => s.options[s.selectedIndex].textContent.trim());
  out.solo = !!b.solo;
  out.box = [Math.round(sb.width), Math.round(sb.height)];
  return out;
}"""

# The link from the run to the Mars example (reduced motion, so nothing animates).
LINK_JS = r"""() => {
  const b = window.FMBench, sc = b.scale, svg = document.querySelector('[data-mission]'), last = b.last(), out = {};
  const craft = () => svg.querySelector('.m-craft').getAttribute('transform');
  const path = () => svg.querySelector('.m-path').getAttribute('points');
  const jet = () => -5 - parseFloat(svg.querySelector('.m-jet').getAttribute('x2'));
  out.solo = !!b.solo;
  b.setFly('a');
  b.seek(0); const c0 = craft(), j0 = jet();
  b.seek(24); const cm = craft();
  b.seek(sc.steps - 1); const c1 = craft(), pa = path(), j1 = jet();
  out.moves = c0 !== cm && cm !== c1;
  out.points = pa.split(' ').length;
  const A = last.runs[0].y;
  out.plume = Math.abs(j0 / j1 - A[0] / A[sc.steps - 1]) < 0.06;   // plume length in proportion to the output
  out.plumeWas = [j0, j1, A[0], A[sc.steps - 1]];
  out.flownBy = document.querySelector('[data-key-text]').textContent;
  out.phase = b.phase();
  if (b.solo) {
    // one controller flies: no second track to compare with, no keys to choose a craft, no bars
    out.flyKeys = document.querySelectorAll('[data-fly]').length; out.wasteBars = document.querySelectorAll('[data-waste]').length;
    return out;
  }
  const B = last.runs[1].y;
  b.setFly('b'); b.seek(sc.steps - 1);
  const pb = path(), differ = A.some((v, k) => v !== B[k]);
  out.link = differ ? pa !== pb : pa === pb;
  out.flownBy = document.querySelector('[data-key-text]').textContent;
  out.pressed = [...document.querySelectorAll('[data-fly]')].map(e => e.getAttribute('aria-pressed')).join(',');
  out.phase = b.phase();
  // the bars: output wasted correcting, in proportion to the total error of each run
  const bar = (k) => parseFloat(document.querySelector('[data-waste="' + k + '"] .w-fill').getAttribute('width'));
  out.bars = [bar('a'), bar('b')];
  out.iae = [last.runs[0].iae, last.runs[1].iae];
  b.setFly('a'); b.seek(sc.steps - 1);
  return out;
}"""

FOCUS_JS = r"""() => {
  let el = document.activeElement, where = 'page';
  if (el && el.tagName === 'IFRAME') { el = el.contentDocument.activeElement; where = 'bench'; }
  if (!el || el === document.body) return null;
  const cs = (el.ownerDocument.defaultView || window).getComputedStyle(el);
  return {where, what: (el.id || el.textContent || el.tagName).trim().slice(0, 24), outline: cs.outlineStyle + ' ' + cs.outlineWidth};
}"""

HINTS_JS = r"""() => {
  const out = [];
  for (const input of document.querySelectorAll('.faders input')) {
    input.focus();
    out.push(document.querySelector('[data-hint]').textContent.trim());
  }
  document.activeElement.blur();
  return out;
}"""


class Report:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.failures: list[str] = []

    def add(self, name: str, ok: bool, evidence: str) -> None:
        self.rows.append({"check": name, "ok": bool(ok), "evidence": evidence})
        if not ok:
            self.failures.append(f"{name}: {evidence}")
        print(("PASS " if ok else "FAIL ") + name + " | " + evidence)


def forbidden_in(text: str) -> list[str]:
    body = text.replace(CLAIMS.TITLE, "").lower()
    hits = [p for p in CLAIMS.FORBIDDEN_PHRASES if p in body]
    hits += [
        w for w in CLAIMS.FORBIDDEN_WORDS if re.search(rf"\b{re.escape(w)}\b", body)
    ]
    if "pid_fixed" in body:
        hits.append("pid_fixed")
    return hits


def jargon_in(words: str, manifest: bool = False) -> list[str]:
    """Study jargon in what a visitor reads or hears (the "advanced" disclosure is not in ``words``).

    ``manifest``: Try to cheat, whose canon wording names the manifest (CLAIMS.CHECK_SAY).
    """
    if manifest:
        words = re.sub(r"\bmanifest\b", " ", words)
    hits = sorted(
        {m.group(0) for m in JARGON.finditer(words)}
        | {m.group(0) for m in GAINS.finditer(words)}
    )
    if "held-out" in words:
        hits.append("held-out")
    if words.lower().count("overshoot") != words.count(OVERSHOOT_EXPLAINED):
        hits.append("overshoot (not explained)")
    if "!" in words:
        hits.append("!")
    return hits


def open_page(browser, base, screen, theme, size, *, reduced=False):
    w, h = size
    options = {"viewport": {"width": w, "height": h}, "device_scale_factor": 1}
    if reduced:
        options["reduced_motion"] = "reduce"
    ctx = browser.new_context(**options)
    page = ctx.new_page()
    log = {"errors": [], "warnings": [], "external": []}
    page.on(
        "console",
        lambda m: (
            log["errors" if m.type == "error" else "warnings"].append(m.text[:160])
            if m.type in ("error", "warning")
            else None
        ),
    )
    page.on("pageerror", lambda e: log["errors"].append("pageerror: " + str(e)[:160]))
    page.on(
        "request",
        lambda r: (
            log["external"].append(r.url[:120])
            if not r.url.startswith((base, "data:", "about:", "blob:"))
            else None
        ),
    )
    page.goto(f"{base}/?screen={screen}&theme={theme}", wait_until="networkidle")
    page.wait_for_selector(".st-key-fm-topbar", timeout=30000)
    if screen == "break":
        page.wait_for_selector("iframe.stIFrame", timeout=30000)
        bench(page).wait_for_function("() => !!window.FMBench", timeout=30000)
    page.wait_for_timeout(700)
    return ctx, page, log


def bench(page):
    return next(f for f in page.frames if f != page.main_frame)


def run_bench(page, wait_ms=7400):
    bench(page).click("[data-run]")
    page.wait_for_timeout(wait_ms)


def show(page, view) -> bool:
    """Press a display key of the bench; the jury view has none (one display), so nothing happens there."""
    frame = bench(page)
    if frame.query_selector(f'[data-view="{view}"]') is None:
        return False
    frame.click(f'[data-view="{view}"]')
    page.wait_for_timeout(450)
    return True


def shoot(page, folder: Path | None, name, *, tall=False):
    if folder is None:
        return
    folder.mkdir(parents=True, exist_ok=True)
    if tall:  # a long page: grow the window to the page, so one image holds all of it
        for _ in range(2):
            height = page.evaluate(
                "() => document.querySelector('.stMain').scrollHeight"
            )
            page.set_viewport_size(
                {"width": page.viewport_size["width"], "height": int(height)}
            )
            page.wait_for_timeout(600)
    page.screenshot(path=str(folder / f"{name}.png"))


def unique(found: dict[str, set[str]], limit: int = 8) -> str:
    """Each distinct finding once, with the number of page states it was seen on."""
    items = sorted(found.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    return "; ".join(
        f"{text} (on {len(pages)}, e.g. {min(pages)})" for text, pages in items[:limit]
    )


# What the bench is put through on every size and theme, in this order.
BENCH_STATES = (
    "start",
    "sealed",
    "mission",
    "worst",
    "worst-mission",
    "advanced",
    "own",
)
RUN_STATES = ("sealed", "worst", "own")  # a fresh run has just been sealed


def enter(page, state: str) -> None:
    """Bring the bench (or the Tamper check) into the named state."""
    if state == "sealed":
        run_bench(page)
    elif state == "mission":
        show(page, "mission")
    elif (
        state == "worst"
    ):  # the default pair (the longest names), every fader at its harsh end, then a run
        show(page, "gauge")
        bench(page).evaluate(
            "() => document.querySelectorAll('.faders input').forEach(i => { i.value = i.max; i.dispatchEvent(new Event('input', {bubbles: true})); })"
        )
        run_bench(page)
    elif (
        state == "worst-mission"
    ):  # the same run on the Mars example: the largest drift, the widest numbers
        show(page, "mission")
    elif (
        state == "advanced"
    ):  # A = the visitor's own settings, the disclosure open (the tallest controls column)
        show(page, "gauge")
        bench(page).select_option('[data-ctrl="a"]', "you")
        bench(page).click(".adv summary")
        page.wait_for_timeout(400)
    elif (
        state == "own"
    ):  # a run with the visitor's own settings, the faders still at their harsh end
        run_bench(page)
    elif state in CHEAT_STEPS and state != "start":
        # Try to cheat: one press of the orange key, then the key names the step after it.
        # Each press waits for the page run of the one before: a click during that run can be lost.
        page.click(".st-key-cheat-check button")
        cheat_key_says(page, CHEAT_STEPS[state][0])
        page.wait_for_timeout(500)


def cheat_key_says(page, label: str) -> None:
    """Wait until the orange key of Try to cheat shows ``label`` (the screen sets it in lower case)."""
    page.wait_for_function(
        "(want) => { const b = document.querySelector('.st-key-cheat-check button');"
        " return !!b && b.innerText.trim().toLowerCase() === want.toLowerCase(); }",
        arg=label,
        timeout=20000,
    )


def shown_screen(page) -> str:
    """The screen the app really shows (the result screen is on offer only with a verified result)."""
    return page.evaluate(
        "() => { const e = document.querySelector('[class*=\"st-key-fm-scr-\"]');"
        " return e ? [...e.classList].find(c => c.startsWith('st-key-fm-scr-')).slice(14) : ''; }"
    )


def sweep(
    browser, base, report: Report, shots: Path | None, sizes, themes, screens
) -> None:
    worst = {"ratio": 99.0, "text": 99.0, "what": ""}
    totals = {
        "pages": 0,
        "texts": 0,
        "verdicts": 0,
        "samples": 0,
        "frames": 0,
        "runs": 0,
        "lines": 0,
    }
    names = (
        "console",
        "external",
        "overflow",
        "viewport",
        "targets",
        "h1",
        "looking",
        "nameplate",
        "wording",
        "jargon",
        "keys",
        "port",
        "verdict",
        "gauge",
        "mission",
        "caption",
        "first",
        "clash",
        "solo",
        "axis",
        "cheat",
    )
    problems: dict[str, list[str]] = {k: [] for k in names}
    found: dict[str, dict[str, set[str]]] = {"mock": {}, "contrast": {}, "tiny": {}}
    warnings: set[str] = set()
    winners: set[str] = set()
    views: set[str] = (
        set()
    )  # "jury" or "developer", as the bench of the running app says
    absent: set[str] = set()  # screens asked for that the app does not offer now
    cheats = 0  # states of Try to cheat seen
    for size_name in sizes:
        size = SIZES[size_name]
        for theme in themes:
            for screen in screens:
                tag = f"{screen}-{size_name}-{theme}"
                ctx, page, log = open_page(browser, base, screen, theme, size)
                if shown_screen(page) != screen:
                    # not on offer (the result screen without a verified result): its address opens the Overview
                    absent.add(screen)
                    if page.query_selector(f".st-key-nav-{screen}"):
                        problems["keys"].append(
                            f"{tag}: a key for a screen that does not open"
                        )
                    ctx.close()
                    continue
                if screen == "break":
                    # the jury view has no Mars example: its states are left out there
                    solo = bench(page).evaluate("() => window.FMBench.solo === true")
                    states = tuple(
                        s for s in BENCH_STATES if not (solo and "mission" in s)
                    )
                else:
                    states = tuple(CHEAT_STEPS) if screen == "tamper" else ("start",)
                for state in states:
                    enter(page, state)
                    where = f"{tag}/{state}"
                    info = page.evaluate(PAGE_JS)
                    texts = [page.evaluate(TEXT_JS, list(NOT_A_NUMBER))]
                    words = page.evaluate(WORDS_JS, ".stMainBlockContainer")
                    h1, text, small, keys = (
                        list(info["h1"]),
                        info["text"],
                        list(info["small"]),
                        info["keys"],
                    )
                    if screen == "break":
                        frame = bench(page)
                        f = frame.evaluate(FRAME_JS)
                        texts.append(frame.evaluate(TEXT_JS, list(NOT_A_NUMBER)))
                        words += " \n " + frame.evaluate(WORDS_JS, "body")
                        h1 += f["h1"]
                        text += "\n" + f["text"]
                        small += f["small"]
                        c = f["check"]
                        if not (
                            c
                            and c["ok"]
                            and c["same"] == c["runs"]
                            and c["linesSame"] == c["lines"]
                            and c["hashSame"] == c["hashes"]
                        ):
                            problems["port"].append(f"{where}: {c}")
                        else:
                            totals["runs"], totals["lines"] = c["runs"], c["lines"]
                        if f["doc"][0] > f["inner"][0] + 1:
                            problems["overflow"].append(
                                f"{where}: bench {f['doc'][0]} > {f['inner'][0]}"
                            )
                        if size_name in DESKTOP and not f["fit"]:
                            problems["viewport"].append(
                                f"{where}: the bench does not fit its frame {f['inner']}"
                            )
                        if not (f["fonts"]["barlow"] and f["fonts"]["mono"]):
                            problems["port"].append(f"{where}: fonts {f['fonts']}")
                        if f["keys"] > 7:
                            problems["keys"].append(
                                f"{where}: {f['keys']} keys in the bench"
                            )
                        want_caption = (
                            CLAIMS.MISSION_CAPTION
                            if f["view"] == "mission"
                            else CLAIMS.HONEST_CAPTION
                        )
                        if (
                            f["caption"]["text"] != want_caption
                            or not f["caption"]["shown"]
                        ):
                            problems["caption"].append(f"{where}: {f['caption']}")
                        if f["clash"]:
                            problems["clash"].append(f"{where}: {f['clash'][:3]}")
                        if f["doc"][1] > f["inner"][1] + 1:
                            problems["clash"].append(
                                f"{where}: {f['doc'][1] - f['inner'][1]} px of the bench are cut off under the frame's edge"
                            )
                        if size_name in DESKTOP and max(f["heads"], default=0) > 1:
                            problems["clash"].append(
                                f"{where}: a column head of the score table takes {f['heads']} rows"
                            )
                        solo = f["solo"]
                        views.add("jury" if solo else "developer")
                        if not f["axis"].startswith("output, dimensionless"):
                            problems["axis"].append(f"{where}: '{f['axis']}'")
                        if solo:
                            # a visitor's bench: one controller at a time, two on offer, nothing that ranks,
                            # no Mars example and no key to switch the display
                            want = [[CLAIMS.LEGACY, CLAIMS.YOU]]
                            ranked = RANKING.search(f["text"])
                            if (
                                f["pickers"] != want
                                or f["tables"]
                                or f["channels"] != 1
                                or ranked
                                or f["mission"]
                            ):
                                problems["solo"].append(
                                    f"{where}: pickers {f['pickers']} tables {f['tables']} channels {f['channels']}"
                                    f" ranking words {ranked.group(0) if ranked else 'none'} Mars example {f['mission']}"
                                )
                        if state == "start" and f["runKeyBottom"] > size[1]:
                            problems["first"].append(
                                f"{where}: the run key ends at {f['runKeyBottom']} px, the window is {size[1]} px tall"
                            )
                        if state != "start":
                            if (
                                "sealed" not in f["stamp"].lower()
                                or f["phase"] != "sealed"
                            ):
                                problems["port"].append(
                                    f"{where}: stamp {f['stamp']}, phase {f['phase']}"
                                )
                            v = frame.evaluate(VERDICT_JS)
                            totals["verdicts"] += 1
                            if v and v.get("solo"):
                                if (
                                    v["shown"] != v["said"]
                                    or v["size"] < 18
                                    or v["names"] != v["wantNames"]
                                    or RANKING.search(v["shown"])
                                ):
                                    problems["verdict"].append(f"{where}: {v}")
                                elif state in RUN_STATES:
                                    winners.add(
                                        "failed"
                                        if v["failed"][0]
                                        else "settled"
                                        if v["settled"]
                                        else "not settled"
                                    )
                            elif (
                                not v
                                or v["shown"] != v["said"]
                                or v["winner"] != v["want"]
                                or v["wasted"] != v["wantWasted"]
                                or v["marks"] != v["wantMarks"]
                                or v["badge"] != v["wantBadge"]
                                or v["size"] < 20
                                or v["names"] != v["wantNames"]
                            ):
                                problems["verdict"].append(f"{where}: {v}")
                            elif state in RUN_STATES:
                                winners.add(v["winner"])
                        if state in RUN_STATES:
                            g = frame.evaluate(GAUGE_JS)
                            totals["samples"] += g["samples"]
                            shape = (
                                g["dials"] == g["want"]
                                and all(n >= 41 for n in g["ticks"])
                                and all(n == "1 2 3 4 5" for n in g["nums"])
                            )
                            # A solid, B dashed (when there is a B), on the dial as on the scope
                            style = (
                                g["dash"][0] == "none"
                                and g["scopeDash"][0] == "none"
                                and all(d != "none" for d in g["dash"][1:])
                                and all(d != "none" for d in g["scopeDash"][1:])
                            )
                            if (
                                g["bad"]
                                or not shape
                                or not style
                                or "Martian Mono" not in g["font"]
                                or not all(g["band"])
                            ):
                                problems["gauge"].append(
                                    f"{where}: {g['bad'][:2]} dials {g['dials']} ticks {g['ticks']} numerals {g['nums']} dash {g['dash']} band {g['band']} font {g['font'][:24]}"
                                )
                        if state in ("mission", "worst-mission"):
                            m = frame.evaluate(MISSION_JS)
                            totals["frames"] += m["frames"]
                            said = (
                                m["title"] == "Example: a mission to Mars"
                                and m["scale"].startswith("orbits roughly to scale")
                                and MAPPING_LINE in m["text"]
                            )
                            # developer view: a key for each craft, named as its picker; a visitor has
                            # one craft, no keys to choose one and no line that ranks two
                            crafts = (
                                m["keys"] == [] and not RANKING.search(m["text"])
                                if m["solo"]
                                else m["keys"] == ["a", "b"]
                                and m["names"] == m["pickers"]
                            )
                            if (
                                m["pairs"]
                                or m["clipped"]
                                or not said
                                or not crafts
                                or MISSION_FIGURE.search(m["text"])
                            ):
                                problems["mission"].append(
                                    f"{where}: collide {m['pairs'][:3]} clipped {m['clipped'][:3]} keys {m['keys']} names {m['names']} scale '{m['scale']}'"
                                )
                    totals["pages"] += 1
                    if (
                        info["docW"] > info["vw"] + 1
                        or info["mainW"][0] > info["mainW"][1] + 1
                        or info["outside"]
                    ):
                        problems["overflow"].append(
                            f"{where}: {info['docW']} / {info['mainW']} {info['outside']}"
                        )
                    if size_name in DESKTOP and info["mainH"][0] > info["mainH"][1] + 1:
                        problems["viewport"].append(
                            f"{where}: {info['mainH'][0]} > {info['mainH'][1]}"
                        )
                    if small:
                        problems["targets"].append(f"{where}: {small[:4]}")
                    if len(h1) != 1:
                        problems["h1"].append(f"{where}: {h1}")
                    if text.count(CLAIMS.LOOKING) != 1:
                        problems["looking"].append(
                            f"{where}: {text.count(CLAIMS.LOOKING)} times"
                        )
                    flat = re.sub(r"\s+", " ", text)
                    # the status line word for word: "pending", or "evaluated" once a verified result is loaded
                    lines = (CLAIMS.status_line(), CLAIMS.status_line(evaluated=True))
                    missing = [
                        p for p in (CLAIMS.TITLE, CLAIMS.SUBTITLE) if p not in flat
                    ]
                    if sum(line in flat for line in lines) != 1:
                        missing.append("the status line")
                    if missing:
                        problems["nameplate"].append(f"{where}: {missing[:2]}")
                    if screen == "tamper":
                        cheats += 1
                        label, said = CHEAT_STEPS[state]
                        lost = [s for s in (*said, CLAIMS.CHECK_SCOPE) if s not in flat]
                        shown = re.sub(r"\s+", " ", page.inner_text(".tam-lcd"))
                        key = page.inner_text(".st-key-cheat-check button").strip()
                        # a match never stands beside a mismatch or an error on the display
                        wrong = state in ("unchanged", "restored") and re.search(
                            r"mismatch|could not finish", shown
                        )
                        if lost or wrong or key.lower() != label.lower():
                            problems["cheat"].append(
                                f"{where}: missing {lost[:2]}, key '{key}', display says {wrong.group(0) if wrong else 'what it should'}"
                            )
                    bad = forbidden_in(text + "\n" + words)
                    if bad:
                        problems["wording"].append(f"{where}: {bad}")
                    odd = jargon_in(words, screen == "tamper")
                    if odd:
                        problems["jargon"].append(f"{where}: {odd}")
                    # up to four screens, two themes and one action
                    if keys > 7:
                        problems["keys"].append(f"{where}: {keys} keys on the page")
                    for t in texts:
                        totals["texts"] += t["count"]
                        worst["ratio"] = min(worst["ratio"], t["minRatio"])
                        if t["minText"] < worst["text"]:
                            worst["text"], worst["what"] = (
                                t["minText"],
                                f"{t['minTextWhat']} ({where})",
                            )
                        for kind, key in (
                            ("contrast", "contrast"),
                            ("mock", "unlabelled"),
                            ("tiny", "tiny"),
                        ):
                            for item in t[key]:
                                found[kind].setdefault(item, set()).add(where)
                    if (
                        shots
                        and theme == "light"
                        and size_name in ("390", "1366", "1920")
                    ):
                        shoot(
                            page,
                            shots,
                            f"{screen}-{state}-{size_name}",
                            tall=size_name == "390",
                        )
                if log["errors"]:
                    problems["console"].append(f"{tag}: {log['errors'][:2]}")
                if log["external"]:
                    problems["external"].append(f"{tag}: {log['external'][:2]}")
                warnings.update(w[:60] for w in log["warnings"])
                ctx.close()
    n = totals["pages"]
    on_bench = "break" in screens
    report.add(
        "console errors = 0",
        not problems["console"],
        f"{n} page states; " + ("; ".join(problems["console"][:3]) or "none"),
    )
    report.add(
        "requests to another host = 0",
        not problems["external"],
        "; ".join(problems["external"][:3]) or f"none in {n} page states",
    )
    report.add(
        "no horizontal overflow (390..1920)",
        not problems["overflow"],
        "; ".join(problems["overflow"][:3]) or f"none in {n} page states",
    )
    report.add(
        "one viewport at 1366x768, 1440x900, 1920x1080",
        not problems["viewport"],
        "; ".join(problems["viewport"][:4])
        or "no vertical scroll on any screen or bench state, both themes",
    )
    report.add(
        "targets >= 44 px",
        not problems["targets"],
        "; ".join(problems["targets"][:3])
        or "every button, select, input and disclosure",
    )
    report.add(
        "exactly one h1 per screen",
        not problems["h1"],
        "; ".join(problems["h1"][:3]) or "ok",
    )
    report.add(
        'one "What you\'re looking at" sentence per screen',
        not problems["looking"],
        "; ".join(problems["looking"][:3]) or "on every screen, once",
    )
    report.add(
        "nameplate: title + subtitle + status line, word for word",
        not problems["nameplate"],
        "; ".join(problems["nameplate"][:3]) or "on every screen",
    )
    if absent:
        report.add(
            "a screen that is not on offer has no key and opens the Overview",
            not any("does not open" in p for p in problems["keys"]),
            f"not on offer now: {sorted(absent)} (the jury view has no result screen; the developer view always has it)",
        )
    report.add(
        "banned wording (R-08) absent",
        not problems["wording"],
        "; ".join(problems["wording"][:3])
        or "none found in visible text or spoken labels",
    )
    report.add(
        "study jargon absent outside the advanced disclosure",
        not problems["jargon"],
        "; ".join(problems["jargon"][:4])
        or f"none in {n} page states (text, spoken labels, option names)",
    )
    report.add(
        "no extra keys",
        not problems["keys"],
        "; ".join(problems["keys"][:3]) or "at most 7 on the page and 7 in the bench",
    )
    report.add(
        "the practice label on every number",
        not found["mock"],
        unique(found["mock"])
        or f'every number sits in a block that carries a label ("{CLAIMS.PRACTICE_TAG}" or "{CLAIMS.WHATIF_TAG}")',
    )
    if cheats:
        report.add(
            "Try to cheat: the checklist's five steps in order, its wording, its scope",
            not problems["cheat"],
            "; ".join(problems["cheat"][:3])
            or f"{cheats} states: unchanged copy matches; one newline: mismatch, the episode file named, "
            "the 'Say' sentence; unreadable and missing: could not finish; restored: matches, folder deleted; "
            "the key named after the next step each time; the scope on the screen throughout",
        )
    report.add(
        "text contrast (WCAG AA)",
        not found["contrast"],
        unique(found["contrast"])
        or f"lowest ratio {worst['ratio']}:1 over {totals['texts']} text runs",
    )
    report.add(
        "smallest text >= 12 px",
        not found["tiny"],
        unique(found["tiny"], 12) or f"{worst['text']} px: {worst['what']}",
    )
    if on_bench:
        report.add(
            "bench: browser simulator = Python backend (self-check on load)",
            not problems["port"],
            "; ".join(problems["port"][:3])
            or f"{totals['runs']} reference runs, their input fingerprints and {totals['lines']} verdict sentences identical on every load",
        )
        report.add(
            "bench: caption of the display in use is on the screen",
            not problems["caption"],
            "; ".join(problems["caption"][:3])
            or (
                "gauge, every size and state"
                if "jury" in views
                else "gauge and Mars example, every size and state"
            ),
        )
        report.add(
            "bench: the scope's axis is dimensionless",
            not problems["axis"],
            "; ".join(problems["axis"][:3])
            or "'output, dimensionless' over the scope in every state; time in steps",
        )
        report.add(
            f"view of the running app: {' and '.join(sorted(views)) or 'unknown'}",
            len(views) == 1,
            "one view throughout"
            if len(views) == 1
            else f"views seen: {sorted(views)}",
        )
        if "jury" in views:
            report.add(
                "jury view: one controller on the bench, two on offer, nothing ranked, no Mars example",
                not problems["solo"],
                "; ".join(problems["solo"][:3])
                or f"one picker with '{CLAIMS.LEGACY}' and '{CLAIMS.YOU}', one channel, no table, no sentence that ranks, "
                "no Mars example and no display key, in every state",
            )
        report.add(
            "sentence under the display = the numbers of that run",
            not problems["verdict"] and totals["verdicts"] > 0,
            "; ".join(problems["verdict"][:2])
            or (
                f"{totals['verdicts']} sealed states; outcomes seen: {sorted(winners)}; "
                + (
                    "one sentence about one controller, recomputed in the page from the run; text >= 18 px"
                    if "jury" in views
                    else "the table's marks and the winner's badge follow the same rule; headline >= 20 px"
                )
            ),
        )
        report.add(
            "bench: no block of the display runs over its neighbour",
            not problems["clash"],
            "; ".join(problems["clash"][:3])
            or "every block holds its own content in every state, size and theme (hardest case with the longest names included); the score table's heads stay on one line on desktop sizes",
        )
        report.add(
            "bench: the run key is on the first screen at every size",
            not problems["first"],
            "; ".join(problems["first"][:3])
            or "no scrolling before the first run, phone included",
        )
        report.add(
            "output gauge = simulator output, frame-synced with the scope",
            not problems["gauge"] and totals["samples"] > 0,
            "; ".join(problems["gauge"][:2])
            or f"{totals['samples']} needle, reading and target-mark samples equal y(k) and r(k) of the run; at rest the reading is the range since the last event and stays clear of the numerals; "
            + (
                "one dial, 41 ticks, a solid needle as the trace on the scope, mono reading"
                if "jury" in views
                else "two dials, 41 ticks each, A solid and B dashed as on the scope, mono reading"
            ),
        )
        if "developer" in views:
            report.add(
                "Mars example: no label over another, captions on screen, no mission figure",
                not problems["mission"] and totals["frames"] > 0,
                "; ".join(problems["mission"][:2])
                or f"{totals['frames']} frames measured (every half step, every size and theme); no mission figure anywhere",
            )
    report.rows.append(
        {
            "check": "console warnings (not errors)",
            "ok": True,
            "evidence": "; ".join(sorted(warnings)[:8]) or "none",
        }
    )


def keyboard(browser, base, report: Report) -> None:
    ctx, page, _ = open_page(browser, base, "break", "light", SIZES["1440"])
    seen, weak = [], []
    for _ in range(24):
        page.keyboard.press("Tab")
        info = page.evaluate(FOCUS_JS)
        if info is None:
            continue
        seen.append(info["where"] + ":" + info["what"])
        width = float(re.sub(r"[^\d.]", "", info["outline"].split(" ")[-1]) or 0)
        if "solid" not in info["outline"] or width < 2.5:
            weak.append(f"{info['what']} ({info['outline']})")
    in_bench = sum(s.startswith("bench") for s in seen)
    report.add(
        "keyboard: focus ring on every stop",
        not weak and in_bench >= 8,
        f"{len(seen)} stops, {in_bench} inside the bench; weak: {weak[:3] or 'none'}",
    )
    frame = bench(page)
    hints = frame.evaluate(HINTS_JS)
    plain = all(h and len(h) <= 80 and not jargon_in(h) for h in hints)
    report.add(
        "fader hints: one plain line each, on focus",
        len(hints) == 5 and plain and len(set(hints)) == 5,
        " | ".join(hints),
    )
    frame.focus("#p-delay")
    before = frame.evaluate("() => window.FMBench.values().delay")
    page.keyboard.press("ArrowUp")
    page.keyboard.press("ArrowUp")
    after = frame.evaluate("() => window.FMBench.values().delay")
    frame.focus("[data-run]")
    page.keyboard.press("Enter")
    page.wait_for_timeout(600)
    running = frame.evaluate("() => window.FMBench.phase()")
    page.wait_for_timeout(7000)
    done = frame.evaluate("() => window.FMBench.phase()")
    report.add(
        "keyboard: a fader moves with the arrow keys, Enter runs",
        after == before + 2 and running == "running" and done == "sealed",
        f"delay {before} -> {after}; phase {running} -> {done}",
    )
    # the display key exists in the developer view only (the jury view has one display)
    keyed = frame.query_selector('[data-view="mission"]') is not None
    view = None
    if keyed:
        frame.focus('[data-view="mission"]')
        page.keyboard.press("Enter")
        page.wait_for_timeout(400)
        view = frame.evaluate(
            "() => [window.FMBench.state.view, document.querySelector('[data-pane=\"mission\"]').hidden, document.querySelector('[data-view=\"mission\"]').getAttribute('aria-pressed')]"
        )
    frame.select_option('[data-ctrl="a"]', "you")
    frame.focus(".adv summary")
    page.keyboard.press("Enter")
    page.wait_for_timeout(300)
    opened = frame.evaluate("() => document.querySelector('.adv').open")
    page.keyboard.press("Tab")
    inside = frame.evaluate("() => document.activeElement.getAttribute('aria-label')")
    ok = (
        (not keyed or view == ["mission", False, "true"])
        and opened
        and inside == "push (Kp)"
    )
    report.add(
        "keyboard: display key and the advanced disclosure"
        if keyed
        else "keyboard: the advanced disclosure",
        ok,
        (f"Enter on 'mission example' -> {view}; " if keyed else "")
        + f"Enter on 'advanced' -> open {opened}; next stop: {inside}",
    )
    ctx.close()
    ctx, page, _ = open_page(browser, base, "overview", "light", SIZES["1440"])
    page.focus(".st-key-nav-tamper button")
    page.keyboard.press("Enter")
    page.wait_for_selector(".st-key-fm-scr-tamper", timeout=20000)
    page.focus(".st-key-theme-dark button")
    page.keyboard.press("Space")
    page.wait_for_function(
        "() => getComputedStyle(document.documentElement).colorScheme === 'dark'",
        timeout=20000,
    )
    report.add(
        "keyboard: screen and theme keys",
        True,
        "Enter opened Try to cheat, Space switched to the dark theme",
    )
    # Try to cheat with the keyboard alone: Enter on the orange key, to the last step (which
    # deletes the temporary folder); the first two answers are read
    seen = []
    ring = ""
    for state in tuple(CHEAT_STEPS)[1:]:
        page.focus(".st-key-cheat-check button")
        if not ring:
            ring = page.evaluate(
                "() => { const cs = getComputedStyle(document.querySelector('.st-key-cheat-check button'));"
                " return cs.outlineStyle + ' ' + cs.outlineWidth; }"
            )
        page.keyboard.press("Enter")
        cheat_key_says(page, CHEAT_STEPS[state][0])
        # the page run after Enter, before the next key (see enter())
        page.wait_for_timeout(500)
        seen.append(re.sub(r"\s+", " ", page.inner_text(".tam-lcd")))
    report.add(
        "keyboard: Try to cheat (Enter on the orange key)",
        CLAIMS.COPY_MATCHES in seen[0]
        and CLAIMS.COPY_MISMATCH in seen[1]
        and "solid" in ring,
        f"first Enter -> {'match' if CLAIMS.COPY_MATCHES in seen[0] else 'no answer'}, "
        f"second -> {'mismatch' if CLAIMS.COPY_MISMATCH in seen[1] else 'no answer'}; focus ring on the key: {ring}",
    )
    ctx.close()


def reduced_motion(browser, base, report: Report, shots: Path | None) -> None:
    ctx, page, _ = open_page(
        browser, base, "break", "dark", SIZES["1440"], reduced=True
    )
    frame = bench(page)
    frame.click("[data-run]")
    page.wait_for_timeout(250)
    now = frame.evaluate(FRAME_JS)
    points = frame.evaluate(
        "() => document.querySelector('[data-chart] polyline.s-a').getAttribute('points').split(' ').length"
    )
    key = frame.evaluate(
        "() => document.querySelector('[data-play]').textContent.trim()"
    )
    static = now["phase"] == "sealed" and points >= 48 and now["play"] and key == "play"
    shoot(page, shots, "reduced-motion-gauge-1440-dark")
    report.add(
        "reduced motion, gauge: static final frame plus a play key",
        static,
        f"250 ms after the key: phase {now['phase']}, {points} trace points, key '{key}' shown {now['play']}",
    )
    # the Mars example is in the developer view only; the jury view's bench has no key for it
    if show(page, "mission"):
        _reduced_mission(page, frame, report, shots)
    frame.click("[data-play]")
    page.wait_for_timeout(400)
    playing = frame.evaluate("() => window.FMBench.phase()")
    page.wait_for_timeout(6600)
    end = frame.evaluate("() => window.FMBench.phase()")
    report.add(
        "reduced motion: the play key plays the run",
        playing == "running" and end == "sealed",
        f"play: {playing} -> {end}",
    )
    ctx.close()


def _reduced_mission(page, frame, report: Report, shots: Path | None) -> None:
    """Reduced motion on the Mars example (developer view): a static final frame, driven by the run."""
    link = frame.evaluate(LINK_JS)
    still = link["phase"] == "sealed" and link["points"] >= 48
    shoot(page, shots, "reduced-motion-mission-1440-dark")
    report.add(
        "reduced motion, Mars example: static final frame plus a play key",
        still and frame.evaluate("() => !document.querySelector('[data-play]').hidden"),
        f"phase {link['phase']}, flown track of {link['points']} points drawn at once; choosing the other controller does not start motion",
    )
    if link["solo"]:
        # a visitor's bench: one craft, flown by the one controller; no keys to choose and no bars
        ok = (
            link["moves"]
            and link["plume"]
            and link["flownBy"] == "flown path"
            and link["flyKeys"] == 0
            and link["wasteBars"] == 0
        )
        report.add(
            "Mars example is driven by the run",
            ok,
            f"craft moves along the arc: {link['moves']}; plume in proportion to the output: {link['plume']} {link['plumeWas']}; "
            f"keys to choose a craft: {link['flyKeys']}; bars: {link['wasteBars']}",
        )
    else:
        lo, hi = sorted(link["iae"])
        bars = sorted(link["bars"])
        ratio_ok = (
            hi <= 0 or abs(bars[0] / bars[1] - lo / hi) < 0.25 if bars[1] > 0 else True
        )
        ok = (
            link["moves"]
            and link["link"]
            and link["plume"]
            and link["flownBy"] == "flown by B"
            and link["pressed"] == "false,true"
        )
        report.add(
            "Mars example is driven by the run",
            ok and ratio_ok,
            f"craft moves along the arc: {link['moves']}; flown track differs between A and B as their traces do: {link['link']}; plume in proportion to the output: {link['plume']} {link['plumeWas']}; bars {link['bars']} for total errors {[round(v, 3) for v in link['iae']]}",
        )


def parity(browser, base, report: Report, path: Path) -> None:
    cases = json.loads(path.read_text(encoding="utf-8"))
    ctx, page, _ = open_page(browser, base, "break", "light", SIZES["1440"])
    result = bench(page).evaluate(
        r"""(cases) => {
          const d = window.FMBench.data; let runs = 0, same = 0, hashes = 0, lines = 0, linesSame = 0; const bad = [];
          for (const c of cases) {
            const ctrls = d.controllers.map(k => k.id === 'you' ? Object.assign({}, k, {gains: c.gains}) : k);
            const r = window.FMSim.runCase(d, c.episode, c.values, ctrls);
            if (r.sha256 === c.sha256) hashes += 1;
            const byId = {};
            r.runs.forEach((run, i) => { const ref = c.runs[ctrls[i].id]; runs += 1; byId[ctrls[i].id] = run;
              const ok = run.y.length === ref.y.length && run.y.every((v, k) => v === ref.y[k]) && run.u.every((v, k) => v === ref.u[k]) && run.iae === ref.iae;
              if (ok) same += 1; else if (bad.length < 3) bad.push(JSON.stringify(c.values) + ' ' + ctrls[i].id); });
            for (const pair of Object.keys(c.verdicts || {})) {
              const ids = pair.split('>'), want = c.verdicts[pair], v = window.FMSim.verdictFor(byId[ids[0]], byId[ids[1]]);
              lines += 1;
              if (v.winner === want.winner && v.lead === want.lead && v.rest === want.rest && v.wasted === want.wasted) linesSame += 1;
              else if (bad.length < 3) bad.push(pair + ': "' + v.lead + ': ' + v.rest + '" vs "' + want.lead + ': ' + want.rest + '"');
            }
          }
          return {cases: cases.length, runs, same, hashes, lines, linesSame, bad};
        }""",
        cases,
    )
    ok = (
        result["runs"] == result["same"]
        and result["hashes"] == result["cases"]
        and result["lines"] == result["linesSame"]
    )
    report.add(
        "parity sweep: random settings, browser vs Python",
        ok,
        f"{result['same']} of {result['runs']} runs identical to the last bit, {result['hashes']} of {result['cases']} input fingerprints equal, "
        f"{result['linesSame']} of {result['lines']} verdict sentences identical; {result['bad'] or 'no mismatch'}",
    )
    ctx.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8501")
    ap.add_argument(
        "--shots",
        type=Path,
        default=None,
        help="a folder for screenshots (for the reviewer's eyes, not a deliverable)",
    )
    ap.add_argument(
        "--parity", type=Path, default=None, help="cases made by parity_cases.py"
    )
    ap.add_argument(
        "--sizes",
        default=",".join(SIZES),
        help="a subset for a quick look, e.g. 390,1024",
    )
    ap.add_argument("--themes", default=",".join(THEMES))
    ap.add_argument("--screens", default=",".join(SCREENS))
    ap.add_argument(
        "--sweep-only",
        action="store_true",
        help="skip the keyboard and reduced-motion checks",
    )
    ap.add_argument("--out", type=Path, default=HERE / "check-results.json")
    a = ap.parse_args()
    sizes, themes, screens = (v.split(",") for v in (a.sizes, a.themes, a.screens))
    report = Report()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            sweep(browser, a.base, report, a.shots, sizes, themes, screens)
            if not a.sweep_only:
                keyboard(browser, a.base, report)
                reduced_motion(browser, a.base, report, a.shots)
            if a.parity:
                parity(browser, a.base, report, a.parity)
        finally:
            browser.close()
    scope = {"sizes": sizes, "themes": themes, "screens": screens}
    a.out.write_text(
        json.dumps(
            {"scope": scope, "failures": report.failures, "rows": report.rows},
            indent=1,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"\n{sum(r['ok'] for r in report.rows)} of {len(report.rows)} checks passed; {len(report.failures)} failed"
    )
    return 1 if report.failures else 0


if __name__ == "__main__":
    sys.exit(main())
