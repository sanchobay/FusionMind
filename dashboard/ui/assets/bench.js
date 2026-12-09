/* The bench: scope, output gauge, picker, faders, run key, seal (and, in the developer
 * view, the Mars example).
 * Numbers come from FMSim (sim.js), the browser port of the core, and only after
 * FMSim.selfCheck has matched the Python backend's reference runs.
 * One key runs a practice case: it sweeps the scope, drives the needle (or flies
 * the craft of the Mars example) from the same trace, says in one sentence what
 * happened in that run and seals the run with the hash of its inputs.
 * Two views, chosen by the payload (backend/mode.py). SOLO, what a visitor sees:
 * one controller, one trace, one dial, one sentence about that run, no comparison,
 * no picture but the scope and the gauge.
 * Otherwise the developer view: two channels, A and B, a paired sentence, a
 * score table and the Mars example. The markup of the other view is not in the
 * document at all, so a display is offered only when its pane is there. */
(function () {
  "use strict";
  var DATA = JSON.parse(document.getElementById("fm-data").textContent);
  var SVG = "http://www.w3.org/2000/svg";
  var STEPS = DATA.episodes[0].setpoint.length;      /* 48 */
  var XMAX = 48, YMIN = 1, YMAX = 5, NX = 8, NY = 8;  /* 6 steps and 0.5 per division */
  var SWEEP = 120;                                    /* the dial: 240 degrees for the same 1..5 scale */
  var DURATION = 6200;                                /* ms for one run */
  var SOLO = DATA.solo === true, SLOTS = SOLO ? ["a"] : ["a", "b"];
  var STORE = SOLO ? "fm-bench-solo-v1" : "fm-bench-v3";
  var RUN_LABEL = "Hit it with a disturbance", CALM_LABEL = "Run it with no disturbance", SKIP_LABEL = "Skip to the end";
  var RUNNING = "Running: closer to the target is better.";
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

  function q(s) { return document.querySelector(s); }
  function qa(s) { return Array.prototype.slice.call(document.querySelectorAll(s)); }
  function el(name, attrs, parent) {
    var node = document.createElementNS(SVG, name);
    for (var k in attrs) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }
  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function fmt(v, digits) { return v.toFixed(digits).replace("-", "−"); }
  function nb(text) { return text.replace(/(\d) (steps?|of)\b/g, "$1 $2").replace(/\b(step|run|case|of) (\d)/g, "$1 $2"); }
  function ctrlById(id) { return DATA.controllers.filter(function (c) { return c.id === id; })[0]; }

  /* ---- state ---- */
  var faders = DATA.faders.map(function (f) {
    var n = Math.round(Math.abs(f.top - f.bottom) / f.step);
    function value(i) { return Number((f.bottom + ((f.top - f.bottom) * i) / n).toFixed(4)); }
    var start = 0;
    for (var i = 0; i <= n; i++) if (value(i) === f.value) start = i;
    return { def: f, n: n, value: value, start: start, index: start };
  });
  var you = ctrlById("you");
  var state = { a: DATA.controllers[0].id, b: ctrlById("cem") ? "cem" : DATA.controllers[0].id, gains: you.gains.slice(), next: 0, shown: -1, hasRun: false, view: "gauge", fly: "a", adv: false };
  var last = null, prev = null, phase = "idle", armed = false, raf = 0, cursor = 0, started = 0;
  var EV = { first: -1, dist: -1 };                   /* steps of the new target and of the disturbance in the run shown */
  var check = null;

  function values() {
    var out = {};
    faders.forEach(function (f) { out[f.def.id] = f.value(f.index); });
    return out;
  }
  function chosen(slot) {
    var c = ctrlById(state[slot]);
    return c.id === "you" ? { id: c.id, label: c.label, kind: c.kind, gains: state.gains.slice() } : c;
  }
  function save() {
    try {
      sessionStorage.setItem(STORE, JSON.stringify({
        a: state.a, b: state.b, gains: state.gains, next: state.next, shown: state.shown, hasRun: state.hasRun,
        view: state.view, fly: state.fly, adv: state.adv,
        idx: faders.map(function (f) { return f.index; })
      }));
    } catch (e) { /* storage is optional */ }
  }
  function restore() {
    try {
      var s = JSON.parse(sessionStorage.getItem(STORE) || "null");
      if (!s) return;
      if (ctrlById(s.a)) state.a = s.a;
      if (ctrlById(s.b)) state.b = s.b;
      if (Array.isArray(s.gains) && s.gains.length === 3) state.gains = s.gains.map(Number);
      state.next = s.next | 0; state.shown = s.shown | 0; state.hasRun = !!s.hasRun;
      if (s.view === "mission" && q('[data-pane="mission"]')) state.view = "mission";
      if (!SOLO && s.fly === "b") state.fly = "b";
      state.adv = !!s.adv;
      (s.idx || []).forEach(function (i, n) { if (faders[n]) faders[n].index = clamp(i | 0, 0, faders[n].n); });
    } catch (e) { /* start fresh */ }
  }

  /* ---- controls ---- */
  function faderText(f) {
    var v = f.value(f.index), u = f.def.unit;
    if (u === "steps") return "+" + v + (v === 1 ? " step" : " steps");
    if (u === "x") return "×" + fmt(v, 2);
    return f.def.id === "limit" ? fmt(v, 1) : fmt(v, 2);
  }
  function hint(text) {
    var h = q("[data-hint]");
    h.textContent = text || h.getAttribute("data-default");
  }
  function focusedHint() {
    var hit = faders.filter(function (f) { return f.input === document.activeElement; })[0];
    return hit ? hit.def.hint : "";
  }
  function buildControls() {
    qa("[data-ctrl]").forEach(function (sel) {
      DATA.controllers.forEach(function (c) {
        var o = document.createElement("option"); o.value = c.id; o.textContent = c.label; sel.appendChild(o);
      });
      sel.value = state[sel.getAttribute("data-ctrl")];
      sel.addEventListener("change", function () {
        state[sel.getAttribute("data-ctrl")] = sel.value; arm(); names(); trims();
      });
    });
    var box = q("[data-faders]");
    faders.forEach(function (f) {
      var id = "p-" + f.def.id, wrap = document.createElement("div");
      wrap.className = "fader";
      var words = f.def.label.length > 1
        ? f.def.label.map(function (w) { return "<span>" + w + "</span>"; }).join(" ") : f.def.label[0];
      wrap.innerHTML = '<output for="' + id + '" aria-live="off"></output><div class="slot"><svg aria-hidden="true"></svg>' +
        '<input id="' + id + '" type="range" min="0" max="' + f.n + '" step="1" aria-describedby="h-' + f.def.id + '"></div>' +
        '<label for="' + id + '">' + words + '</label><span class="sr-only" id="h-' + f.def.id + '"></span>';
      box.appendChild(wrap);
      wrap.lastChild.textContent = f.def.hint;
      f.input = wrap.querySelector("input"); f.out = wrap.querySelector("output"); f.slot = wrap.querySelector(".slot");
      f.input.value = f.index;
      f.input.addEventListener("input", function () { f.index = +f.input.value; faderOut(f); arm(); });
      wrap.addEventListener("pointerenter", function () { hint(f.def.hint); });
      wrap.addEventListener("pointerleave", function () { hint(focusedHint()); });
      f.input.addEventListener("focus", function () { hint(f.def.hint); });
      f.input.addEventListener("blur", function () { hint(""); });
      faderOut(f);
    });
    qa("[data-gain]").forEach(function (inp) {
      var i = +inp.getAttribute("data-gain"), b = you.bounds[i];
      var what = ["Push: how hard it reacts to the error right now.", "Memory: how much it corrects error that has added up.", "Damping: how much it brakes fast changes."][i];
      var allowed = what + " Allowed: " + b[0] + " to " + b[1] + ".";
      var told = document.createElement("span");
      told.className = "sr-only"; told.id = "g-" + i; told.textContent = allowed;
      inp.parentNode.appendChild(told); inp.setAttribute("aria-describedby", told.id);
      inp.min = b[0]; inp.max = b[1]; inp.step = 0.05; inp.value = state.gains[i];
      inp.addEventListener("focus", function () { hint(allowed); });
      inp.addEventListener("blur", function () { hint(""); });
      inp.addEventListener("change", function () {
        var typed = inp.value === "" ? NaN : +inp.value, v = clamp(isFinite(typed) ? typed : state.gains[i], b[0], b[1]);
        state.gains[i] = Number(v.toFixed(2)); inp.value = state.gains[i]; arm();
        if (typed !== state.gains[i]) { hint(allowed + " Set to " + state.gains[i] + "."); announce("Set to " + state.gains[i] + ". " + allowed); }
      });
    });
    var adv = q("[data-trims]");
    adv.open = state.adv;
    adv.addEventListener("toggle", function () { state.adv = adv.open; save(); layout(); });
    q("[data-reset]").addEventListener("click", function () {
      faders.forEach(function (f) { f.index = f.start; f.input.value = f.index; faderOut(f); });
      arm();
    });
    q("[data-run]").addEventListener("click", function () {
      if (phase !== "running") run(true);
      else if (performance.now() - started > 450) finish();          /* a second press: skip to the end */
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && phase === "running") finish(); });
    q("[data-play]").addEventListener("click", function () { if (last && phase !== "running") play(); });
    qa("[data-view]").forEach(function (b) {
      b.addEventListener("click", function () { setView(b.getAttribute("data-view")); });
    });
    qa("[data-fly]").forEach(function (b) {
      b.addEventListener("click", function () { setFly(b.getAttribute("data-fly")); });
    });
  }
  function faderOut(f) {
    var text = faderText(f);
    f.out.textContent = text; f.input.setAttribute("aria-valuetext", text);
  }
  function names() {
    SLOTS.forEach(function (k, i) {
      /* inside the display a name belongs to the run on show; a new choice in a picker names the next run */
      var label = last ? last.runs[i].ctrl.label : ctrlById(state[k]).label, fly = q('[data-fly="' + k + '"]');
      qa('[data-name="' + k + '"]').forEach(function (n) { n.textContent = label; });
      if (fly) fly.setAttribute("aria-label", "Fly the craft with controller " + k.toUpperCase() + ", " + label);
    });
  }
  function usesYou() { return SLOTS.some(function (k) { return state[k] === "you"; }); }
  function trims() { q("[data-trims]").hidden = !usesYou(); layout(); }
  /* the key says what it will do: with the disturbance fader at zero there is nothing to hit the run with */
  function runLabel() { return values().disturbance > 0 ? RUN_LABEL : CALM_LABEL; }
  function idleLine() { return "No run yet. Press “" + runLabel() + "”."; }
  function words() {
    if (phase !== "running") q("[data-run-label]").textContent = runLabel();
    if (!last && phase === "idle" && check && check.ok) q("[data-verdict-rest]").textContent = idleLine();
  }
  function arm() {
    armed = state.hasRun;
    q("[data-armed]").hidden = !armed;
    words();
    save();
  }
  function pressed() {
    qa("[data-view]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-view") === state.view)); });
    qa("[data-fly]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-fly") === state.fly)); });
    qa("[data-pane]").forEach(function (p) { p.hidden = p.getAttribute("data-pane") !== state.view; });
  }
  function setView(view) {
    if (view === state.view || !q('[data-pane="' + view + '"]')) return;
    state.view = view; pressed(); save();
    sized = ""; layout();
  }
  function setFly(k) {
    if (k === state.fly) return;
    state.fly = k; pressed(); save();
    track(); frame(cursor);
    if (last && phase === "sealed" && !reduced.matches) play();   /* watch the other controller fly the same run */
  }

  /* ---- geometry shared by the scope and the dials: one output scale, 1 to 5 ---- */
  var G = { w: 0, h: 0, l: 28, t: 22, b: 26, pw: 0, ph: 0 };
  function xPix(k) { return G.l + (G.pw * k) / XMAX; }
  function yPix(v) { return G.t + G.ph * (1 - (v - YMIN) / (YMAX - YMIN)); }

  function drawTicks() {
    faders.forEach(function (f) {
      var svg = f.slot.firstChild, H = f.slot.clientHeight, half = 22;
      if (!H || svg.getAttribute("data-h") === String(H)) return;
      svg.setAttribute("data-h", H); svg.setAttribute("viewBox", "0 0 44 " + H);
      clear(svg);
      for (var i = 0; i <= 10; i++) {
        var y = Math.round(half + ((H - 2 * half) * i) / 10) + 0.5, long = i % 5 === 0;
        el("line", { x1: long ? 0 : 4, x2: 10, y1: y, y2: y, "class": "tick" }, svg);
        el("line", { x1: 34, x2: long ? 44 : 40, y1: y, y2: y, "class": "tick" }, svg);
      }
      var home = Math.round(half + (H - 2 * half) * (1 - f.start / f.n)) + 0.5;      /* where Reset puts the cap */
      el("path", { d: "M-7 " + (home - 4) + " L-1 " + home + " L-7 " + (home + 4) + " Z", "class": "tick-home" }, svg);
    });
  }

  var parts = {}, UNITS = "output, dimensionless";
  function buildScope() {
    var svg = q("[data-chart]"), box = svg.parentNode;
    G.w = Math.max(160, Math.floor(box.clientWidth)); G.h = Math.max(150, Math.floor(box.clientHeight));
    G.pw = G.w - G.l - 2; G.ph = G.h - G.t - G.b;
    svg.setAttribute("width", G.w); svg.setAttribute("height", G.h); svg.setAttribute("viewBox", "0 0 " + G.w + " " + G.h);
    clear(svg);
    var defs = el("defs", {}, svg), cp = el("clipPath", { id: "plot" }, defs);
    el("rect", { x: G.l, y: G.t, width: G.pw, height: G.ph }, cp);
    var i, x, y, small = G.pw < 420;
    for (i = 1; i < NX; i++) { x = Math.round(G.l + (G.pw * i) / NX) + 0.5; el("line", { x1: x, x2: x, y1: G.t, y2: G.t + G.ph, "class": "ch-grat" }, svg); }
    for (i = 1; i < NY; i++) { y = Math.round(G.t + (G.ph * i) / NY) + 0.5; el("line", { x1: G.l, x2: G.l + G.pw, y1: y, y2: y, "class": "ch-grat" }, svg); }
    el("rect", { x: G.l + 0.5, y: G.t + 0.5, width: G.pw - 1, height: G.ph - 1, "class": "ch-frame" }, svg);
    parts.title = el("text", { x: G.l, y: 14, "class": "ch-tick" }, svg);
    parts.title.textContent = UNITS;
    for (i = 0; i <= NX; i += small ? 4 : 2) {
      var tx = el("text", { x: xPix((XMAX * i) / NX), y: G.t + G.ph + 18, "class": "ch-tick", "text-anchor": i === 0 ? "start" : i === NX ? "end" : "middle" }, svg);
      tx.textContent = String((XMAX * i) / NX) + (i === NX ? " time steps" : "");
    }
    for (i = YMIN; i <= YMAX; i++) {
      var ty = el("text", { x: G.l - 8, y: yPix(i) + 5, "class": "ch-tick", "text-anchor": "end" }, svg);
      ty.textContent = String(i);
    }
    parts.marks = el("g", {}, svg);
    parts.ghost = el("g", { "clip-path": "url(#plot)" }, svg);
    var tr = el("g", { "clip-path": "url(#plot)" }, svg);
    parts.sp = el("polyline", { "class": "ch-line s-sp" }, tr);
    SLOTS.forEach(function (k) { parts[k] = el("polyline", { "class": "ch-line s-" + k }, tr); });
    parts.labels = el("g", {}, svg);                     /* names sit over the traces, on a rim of the screen's colour */
  }
  function mark(k, label) {
    var x = Math.round(xPix(k)) + 0.5;
    el("line", { x1: x, x2: x, y1: G.t, y2: G.t + G.ph, "class": "ch-mark" }, parts.marks);
    var t = el("text", { x: x + 6, y: G.t + 16, "class": "ch-mark-label" }, parts.labels);
    t.textContent = label;
  }
  function points(series, upto) {
    var full = Math.floor(upto), out = [], k;
    for (k = 0; k <= full && k < series.length; k++) out.push(xPix(k).toFixed(1) + "," + yPix(series[k]).toFixed(1));
    if (upto > full && full + 1 < series.length) {
      var f = upto - full, v = series[full] + (series[full + 1] - series[full]) * f;
      out.push(xPix(upto).toFixed(1) + "," + yPix(v).toFixed(1));
    }
    return out.join(" ");
  }
  function at(series, t) {
    var k = Math.floor(t), f = t - k;
    return k + 1 < series.length ? series[k] + (series[k + 1] - series[k]) * f : series[series.length - 1];
  }

  /* ---- the output gauge: one dial per controller, same scale as the scope ---- */
  var dials = {};
  function ang(v) { return ((clamp(v, YMIN - 0.06, YMAX + 0.06) - (YMIN + YMAX) / 2) / ((YMAX - YMIN) / 2)) * SWEEP; }
  function pt(cx, cy, r, a) { var rad = (a * Math.PI) / 180; return [cx + r * Math.sin(rad), cy - r * Math.cos(rad)]; }
  function arc(cx, cy, r, a0, a1) {
    var p0 = pt(cx, cy, r, a0), p1 = pt(cx, cy, r, a1);
    return "M" + p0[0].toFixed(2) + " " + p0[1].toFixed(2) + " A" + r + " " + r + " 0 " + (a1 - a0 > 180 ? 1 : 0) + " 1 " + p1[0].toFixed(2) + " " + p1[1].toFixed(2);
  }
  function buildGauges() {
    var svg = q("[data-gauges]"), box = svg.parentNode;
    var W = Math.max(120, Math.floor(box.clientWidth)), H = Math.max(120, Math.floor(box.clientHeight));
    svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    clear(svg);
    var count = SLOTS.length, stacked = count > 1 && H >= 1.5 * W;   /* a tall box: A above B */
    var cw = stacked ? W : W / count, ch = stacked ? H / count : H;
    var R = clamp(Math.floor(Math.min(cw / 2 - 6, ch / 2 - 3)), 48, 200);
    SLOTS.forEach(function (k, i) {
      var cx = stacked ? W / 2 : cw * i + cw / 2, cy = stacked ? ch * i + ch / 2 : H / 2;
      dials[k] = dial(svg, k, Math.round(cx), Math.round(cy), R);
    });
  }
  function dial(svg, k, cx, cy, R) {
    var g = el("g", { "class": "g-dial g-" + k }, svg), rs = R - 11, small = R < 76, i, p0, p1;
    el("circle", { cx: cx, cy: cy, r: R - 0.5, "class": "g-bezel" }, g);
    el("path", { d: arc(cx, cy, rs, -SWEEP, SWEEP), "class": "g-arc" }, g);
    for (i = 0; i <= 40; i++) {
      var a = -SWEEP + (2 * SWEEP * i) / 40, major = i % 10 === 0, mid = i % 5 === 0;
      p0 = pt(cx, cy, rs, a); p1 = pt(cx, cy, rs - (major ? 11 : mid ? 8 : 5), a);
      el("line", { x1: p0[0].toFixed(2), y1: p0[1].toFixed(2), x2: p1[0].toFixed(2), y2: p1[1].toFixed(2), "class": major ? "g-tick g-major" : "g-tick" }, g);
      if (major) {
        var pn = pt(cx, cy, rs - (small ? 20 : 23), a);
        var num = el("text", { x: pn[0].toFixed(1), y: pn[1].toFixed(1), "class": "g-num", "text-anchor": "middle", "dominant-baseline": "central" }, g);
        num.textContent = String(YMIN + i / 10);
      }
    }
    var sweep = el("path", { "class": "g-sweep" }, g);
    var bug = el("g", {}, g);
    var band = el("path", { "class": "g-band" }, bug);
    el("path", { d: "M" + cx + " " + (cy - rs - 1.5) + " L" + (cx - 5) + " " + (cy - R + 1.5) + " L" + (cx + 5) + " " + (cy - R + 1.5) + " Z", "class": "g-bug" }, bug);
    var face = small ? null : el("text", { x: cx, y: cy + Math.round(0.27 * R), "class": "g-face", "text-anchor": "middle" }, g);
    var base = cy + Math.round((small ? 0.66 : 0.53) * R);           /* a small dial: below the end numerals, not between them */
    var val = el("text", { x: cx, y: base, "class": "g-val", "text-anchor": "middle" }, g);
    var tgt = el("text", { x: cx, y: base + (small ? 15 : 17), "class": "g-tgt", "text-anchor": "middle" }, g);
    var needle = el("g", {}, g);
    el("line", { x1: cx, y1: cy + 9, x2: cx, y2: cy - rs + 4, "class": "g-needle" }, needle);
    el("circle", { cx: cx, cy: cy, r: 4.5, "class": "g-hub" }, g);
    if (!SOLO) {                                         /* two dials: each carries its controller's letter */
      el("rect", { x: cx - R + 0.5, y: cy - R + 0.5, width: 21, height: 21, rx: 3, "class": "g-badge" }, g);
      var letter = el("text", { x: cx - R + 11, y: cy - R + 11.5, "class": "g-letter", "text-anchor": "middle", "dominant-baseline": "central" }, g);
      letter.textContent = k.toUpperCase();
    }
    /* room for the reading: the chord of the dial at its baseline, less the bezel;
       on a full dial the reading sits between the end numerals (1 and 5), so the gap between them */
    var dy = base - cy, room = 2 * Math.sqrt(Math.max(0, (R - 6) * (R - 6) - dy * dy)) - 8;
    if (!small) room = Math.min(room, 2 * (Math.sin((SWEEP * Math.PI) / 180) * (rs - 23) - 9));
    return { cx: cx, cy: cy, R: R, rs: rs, sweep: sweep, bug: bug, band: band, val: val, tgt: tgt, needle: needle, face: face, small: small, room: room };
  }
  /* one dial at one moment: needle = output y, mark = target r, thick arc = range since the last event.
     While the run moves, the reading is the output now. Once it is sealed, the needle rests where the
     run ended and the reading gives the range (lowest and highest output since the last event): the
     value of the last step is not a result (UI_RULES R-14). The face says "range", not "swing":
     "swings past the target" is the overshoot's name in the table and the verdict. */
  function setDial(k, y, r, lo, hi, rest) {
    var d = dials[k];
    d.needle.setAttribute("transform", "rotate(" + ang(y).toFixed(2) + " " + d.cx + " " + d.cy + ")");
    d.bug.setAttribute("transform", "rotate(" + ang(r).toFixed(2) + " " + d.cx + " " + d.cy + ")");
    d.sweep.setAttribute("d", hi - lo > 1e-9 ? arc(d.cx, d.cy, d.rs, ang(lo), ang(hi)) : "");
    d.val.textContent = rest ? fmt(lo, 1) + "–" + fmt(hi, 1) : fmt(y, 2);
    d.val.setAttribute("class", "g-val");
    if (rest && d.val.getComputedTextLength() > d.room) d.val.setAttribute("class", "g-val is-tight");
    if (d.face) d.face.textContent = rest ? "range" : "output";
    d.tgt.textContent = !rest && (y > YMAX || y < YMIN) ? "off the scale" : "target " + fmt(r, 2);
  }
  /* the events of the run on the screen: the step where the target changes, the step where the disturbance starts */
  function findEvents(inp, withDisturbance) {
    var k; EV.first = -1; EV.dist = -1;
    for (k = 1; k < inp.setpoint.length; k++) if (EV.first < 0 && inp.setpoint[k] !== inp.setpoint[k - 1]) EV.first = k;
    if (withDisturbance) for (k = 0; k < inp.disturbance.length; k++) if (EV.dist < 0 && inp.disturbance[k] !== 0) EV.dist = k;
  }
  function since(t) { return EV.dist >= 0 && t >= EV.dist ? EV.dist : EV.first >= 0 && t >= EV.first ? EV.first : 0; }
  /* lowest and highest value since the last event, up to moment t */
  function range(series, t) {
    var lo = Infinity, hi = -Infinity, full = Math.floor(t), k, v = at(series, t);
    for (k = since(t); k <= full && k < series.length; k++) { lo = Math.min(lo, series[k]); hi = Math.max(hi, series[k]); }
    return [Math.min(lo, v), Math.max(hi, v)];
  }

  /* ---- the Mars example: Sun, two orbits, a planned arc, one craft. Illustration only. ---- */
  var MS = null;
  function mXY(p) { return [MS.cx + MS.S * p[0], MS.cy - MS.S * MS.ky * p[1]]; }
  function arcPoint(f) { var E = Math.PI * f; return [MS.aT * (Math.cos(E) - MS.eT), MS.bT * Math.sin(E)]; }
  function circlePoint(radius, phi) { return [radius * Math.cos(phi), radius * Math.sin(phi)]; }
  /* The key under the drawing sits in its empty corners. A narrow drawing has none, and a key that takes two
     rows reaches up into the orbit: both get a strip of their own, and the display then needs that much more
     height (--strip). The key is measured as tall as it can get: the longer scale note, either craft's letter. */
  var TILTED = "orbits roughly to scale (tilted view)", FLAT = "orbits roughly to scale", strip = 0;
  function flownText(k) { return SOLO ? "flown path" : "flown by " + k.toUpperCase(); }
  function keyRoom() {
    var foot = q("[data-mission-foot]"), note = q("[data-scale-note]"), flownBy = q("[data-key-text]"), tall = 0;
    var was = [note.textContent, flownBy.textContent];
    note.textContent = TILTED + "; drift not to scale";
    SLOTS.forEach(function (k) { flownBy.textContent = flownText(k); tall = Math.max(tall, foot.offsetHeight); });
    note.textContent = was[0]; flownBy.textContent = was[1];
    strip = (foot.parentNode.clientWidth < 480 || tall > 1.5 * parseFloat(getComputedStyle(foot).lineHeight)) ? tall + 4 : 0;
    q(".m-row").style.setProperty("--strip", strip + "px");
  }
  function buildMission() {
    var svg = q("[data-mission]"), box = svg.parentNode, note = q("[data-scale-note]");
    var W = Math.max(200, Math.floor(box.clientWidth)), H = Math.max(140, Math.floor(box.clientHeight) - strip);
    svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    clear(svg);
    var RM = 1.524, padX = 44, padY = 20;               /* Mars's mean distance from the Sun, Earth's = 1 */
    var S = (W / 2 - padX) / RM, ky = (H / 2 - padY) / (S * RM);
    if (ky > 1) ky = 1;                                 /* a square box: seen from above */
    if (ky < 0.36) { ky = 0.36; S = (H / 2 - padY) / (ky * RM); }
    var aT = (1 + RM) / 2, eT = (RM - 1) / (RM + 1);
    var years = 0.5 * Math.pow(aT, 1.5);                /* Kepler's third law: time along half of the arc's ellipse */
    MS = {
      W: W, H: H, S: S, ky: ky, cx: Math.round(W / 2), cy: Math.round(H / 2), RM: RM, aT: aT, eT: eT, bT: aT * Math.sqrt(1 - eT * eT),
      earthTurn: 2 * Math.PI * years, marsTurn: (2 * Math.PI * years) / Math.pow(RM, 1.5),
      drift: clamp(S * 0.075, 6, 16), plume: clamp(S * 0.045, 4, 9), track: []
    };
    note.textContent = (ky < 0.95 ? TILTED : FLAT) + "; drift not to scale";
    el("ellipse", { cx: MS.cx, cy: MS.cy, rx: (S).toFixed(1), ry: (S * ky).toFixed(1), "class": "m-orbit" }, svg);
    el("ellipse", { cx: MS.cx, cy: MS.cy, rx: (S * RM).toFixed(1), ry: (S * RM * ky).toFixed(1), "class": "m-orbit" }, svg);
    var pts = [], i, p;
    for (i = 0; i <= 60; i++) { p = mXY(arcPoint(i / 60)); pts.push(p[0].toFixed(1) + "," + p[1].toFixed(1)); }
    el("polyline", { points: pts.join(" "), "class": "m-plan" }, svg);
    p = mXY(arcPoint(0)); el("circle", { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: 7, "class": "m-end" }, svg);
    p = mXY(arcPoint(1)); el("circle", { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: 7, "class": "m-end" }, svg);
    MS.events = el("g", {}, svg);
    el("circle", { cx: MS.cx, cy: MS.cy, r: 9, "class": "m-orbit" }, svg);
    el("circle", { cx: MS.cx, cy: MS.cy, r: 4.5, "class": "m-sun" }, svg);
    /* the Sun's name sits below it on the left: the craft leaves on the right, and the name of the run's
       first event needs the room between the Sun and Earth's orbit there */
    var sun = el("text", { x: MS.cx - 13, y: MS.cy + 15, "class": "m-text", "text-anchor": "end" }, svg); sun.textContent = "Sun";
    MS.path = el("polyline", { "class": "m-path" }, svg);
    MS.earth = planet(svg, 4.5, "m-earth", "Earth");
    MS.mars = planet(svg, 3.5, "m-mars", "Mars");
    MS.craft = el("g", {}, svg);
    MS.jet = el("line", { x1: -5, y1: 0, x2: -5, y2: 0, "class": "m-jet" }, MS.craft);
    el("path", { d: "M7 0 L-5 -4.5 L-2.5 0 L-5 4.5 Z", "class": "m-body" }, MS.craft);
  }
  function planet(svg, r, cls, name) {
    var g = el("g", {}, svg);
    el("circle", { cx: 0, cy: 0, r: r, "class": cls }, g);
    var t = el("text", { "class": "m-text" }, g); t.textContent = name;
    return { g: g, t: t };
  }
  /* a planet and its name; the name sits on the side away from the Sun, so it never meets the labels inside */
  function place(body, p) {
    var dx = p[0] - MS.cx, dy = p[1] - MS.cy, n = Math.sqrt(dx * dx + dy * dy) || 1;
    dx /= n; dy /= n;
    body.g.setAttribute("transform", "translate(" + p[0].toFixed(1) + " " + p[1].toFixed(1) + ")");
    body.t.setAttribute("x", (dx * 11).toFixed(1)); body.t.setAttribute("y", (dy * 11 + (dy > 0.3 ? 9 : dy < -0.3 ? -1 : 4)).toFixed(1));
    body.t.setAttribute("text-anchor", dx > 0.35 ? "start" : dx < -0.35 ? "end" : "middle");
  }
  /* the craft at fraction f of the planned arc, pushed sideways by the output error at that moment */
  function craftAt(f, err) {
    var p = mXY(arcPoint(f)), a = mXY(arcPoint(Math.max(0, f - 0.004))), b = mXY(arcPoint(Math.min(1, f + 0.004)));
    var tx = b[0] - a[0], ty = b[1] - a[1], n = Math.sqrt(tx * tx + ty * ty) || 1;
    tx /= n; ty /= n;
    var nx = -ty, ny = tx;
    if (nx * (p[0] - MS.cx) + ny * (p[1] - MS.cy) < 0) { nx = -nx; ny = -ny; }   /* outward: away from the Sun */
    var off = clamp(err * MS.drift, -1.6 * MS.drift, 1.6 * MS.drift);
    return { x: p[0] + nx * off, y: p[1] + ny * off, tx: tx, ty: ty, nx: nx, ny: ny };
  }
  function flown() { return last ? last.runs[state.fly === "a" ? 0 : 1] : null; }
  /* everything of the Mars view that depends on the run: the flown track, the events, the totals */
  function track() {
    if (!MS) return;
    clear(MS.events); MS.track = []; MS.cum = { a: [0], b: [0] }; MS.most = 0;
    var inp = last ? last.inputs : DATA.episodes[0], k;
    findEvents(inp, !!last);
    /* The two events are moments of the run, not places: they are set like the chart's labels, not like
       the planets' names. A name goes inside Earth's orbit, on the way from the arc to the Sun: the one
       part of the display that no planet, no planet's name and no flown track ever crosses. */
    function place(c, lines) {
      var t = el("text", { "class": "m-event", "text-anchor": "middle" }, MS.events), wide = 0;
      var spans = lines.map(function (w) { var s = el("tspan", {}, t); s.textContent = w; wide = Math.max(wide, s.getComputedTextLength()); return s; });
      var half = wide / 2 + 4, hh = 8 * lines.length - 1, rx = MS.S - 7, ry = MS.S * MS.ky - 7, s, x, y, nearX, nearY, ok = false;
      function inside(px, py) { var u = (px - MS.cx) / rx, v = (py - MS.cy) / ry; return u * u + v * v <= 1; }
      for (s = 0.1; s <= 0.8 && !ok; s += 0.02) {
        x = c.x + (MS.cx - c.x) * s; y = c.y + (MS.cy - c.y) * s;
        nearX = clamp(c.x, x - half, x + half); nearY = clamp(c.y, y - hh, y + hh);
        var gap = Math.sqrt((nearX - c.x) * (nearX - c.x) + (nearY - c.y) * (nearY - c.y));
        var sun = (x - half < MS.cx + 12 && x + half > MS.cx - 12 && y - hh < MS.cy + 12 && y + hh > MS.cy - 12) ||    /* the Sun */
          (x - half < MS.cx - 10 && x + half > MS.cx - 44 && y - hh < MS.cy + 20 && y + hh > MS.cy + 3);                 /* its name */
        ok = wide > 0 && rx > 0 && ry > 0 && !sun && gap >= MS.drift + 8 &&
          inside(x - half, y - hh) && inside(x + half, y - hh) && inside(x - half, y + hh) && inside(x + half, y + hh);
      }
      if (!ok) { MS.events.removeChild(t); return false; }
      var ux = nearX - c.x, uy = nearY - c.y, un = Math.sqrt(ux * ux + uy * uy) || 1;
      el("line", { x1: (c.x + (ux / un) * 6).toFixed(1), y1: (c.y + (uy / un) * 6).toFixed(1), x2: (nearX - (ux / un) * 3).toFixed(1), y2: (nearY - (uy / un) * 3).toFixed(1), "class": "m-tick" }, MS.events);
      spans.forEach(function (sp, i) { sp.setAttribute("x", x.toFixed(1)); sp.setAttribute("y", (y + 4 - (lines.length - 1) * 8 + i * 16).toFixed(1)); });
      return true;
    }
    [[EV.first, ["new output target"], ["new output", "target"]], [EV.dist, ["disturbance"], null]].forEach(function (ev) {
      if (ev[0] < 0) return;
      var c = craftAt(ev[0] / (STEPS - 1), 0);
      var tick = el("line", { x1: (c.x - c.nx * 5).toFixed(1), y1: (c.y - c.ny * 5).toFixed(1), x2: (c.x + c.nx * 5).toFixed(1), y2: (c.y + c.ny * 5).toFixed(1), "class": "m-tick" }, MS.events);
      /* one line if it fits, two if not; with no room at all (a phone) the mark goes too: no mark without its name */
      if (!(place(c, ev[1]) || (ev[2] && place(c, ev[2])))) MS.events.removeChild(tick);
    });
    if (!last) return;
    var run = flown();
    for (k = 0; k < STEPS; k++) {
      var c = craftAt(k / (STEPS - 1), run.y[k] - inp.setpoint[k]);
      MS.track.push(c.x.toFixed(1) + "," + c.y.toFixed(1));
    }
    SLOTS.forEach(function (key, i) {
      var y = last.runs[i].y, sum = 0, out = [];
      for (var n = 0; n < STEPS; n++) { sum += Math.abs(inp.setpoint[n] - y[n]) * inp.dt; out.push(sum); }
      MS.cum[key] = out; MS.most = Math.max(MS.most, sum);
    });
  }
  function missionFrame(t) {
    var f = last ? t / (STEPS - 1) : 0, ep = DATA.episodes[0];
    var e = mXY(circlePoint(1, MS.earthTurn * f)), m = mXY(circlePoint(MS.RM, Math.PI - MS.marsTurn * (1 - f)));
    place(MS.earth, e); place(MS.mars, m);
    var run = flown(), y = run ? at(run.y, t) : ep.x0, r = last ? at(last.inputs.setpoint, t) : ep.setpoint[0];
    var c = craftAt(f, y - r), full = Math.floor(t);
    MS.path.setAttribute("points", run ? MS.track.slice(0, full + 1).concat([c.x.toFixed(1) + "," + c.y.toFixed(1)]).join(" ") : "");
    MS.craft.setAttribute("transform", "translate(" + c.x.toFixed(1) + " " + c.y.toFixed(1) + ") rotate(" + ((Math.atan2(c.ty, c.tx) * 180) / Math.PI).toFixed(1) + ")");
    MS.craft.setAttribute("class", "m-craft m-" + state.fly);
    MS.path.setAttribute("class", "m-path m-" + state.fly);
    q("[data-key-flown]").setAttribute("class", "trace m-k-flown m-" + state.fly);
    q("[data-key-text]").textContent = flownText(state.fly);
    MS.jet.setAttribute("x2", (-5 - Math.max(0, y) * MS.plume).toFixed(1));
    SLOTS.forEach(function (key) {                      /* the bars exist in the developer view only */
      var cum = MS.cum[key], v = cum.length > 1 ? at(cum, t) : 0, bar = q('[data-waste="' + key + '"] .w-fill');
      if (bar) bar.setAttribute("width", (MS.most > 0 ? (100 * v) / MS.most : 0).toFixed(2));
    });
  }

  /* ---- drawing a moment t (in steps) of the run ---- */
  function frame(t) {
    cursor = t;
    if (state.view === "mission") { if (MS) missionFrame(t); return; }
    if (!last) {
      var ep = DATA.episodes[0];
      parts.sp.setAttribute("points", points(ep.setpoint, STEPS - 1));
      SLOTS.forEach(function (k) { parts[k].setAttribute("points", ""); setDial(k, ep.x0, ep.setpoint[0], ep.x0, ep.x0, false); });
      return;
    }
    var inp = last.inputs, r = at(inp.setpoint, t), rest = phase === "sealed" && t >= STEPS - 1;
    parts.sp.setAttribute("points", points(inp.setpoint, STEPS - 1));
    SLOTS.forEach(function (k, i) {
      var y = last.runs[i].y, span = range(y, t);
      parts[k].setAttribute("points", points(y, t));
      setDial(k, at(y, t), r, span[0], span[1], rest);
    });
  }
  function targetSpot(inp, first) {
    var wide = 44, yT = yPix(inp.setpoint[first >= 0 ? first : 0]), x0 = xPix(first >= 0 ? first + 1 : 0) + 4, x1 = G.l + G.pw - 6 - wide;
    var spots = [], i, n, k;
    for (i = x0; i <= x1; i += 6) spots.push([i, yT - 7]);            /* above the line first, then below it */
    for (i = x0; i <= x1; i += 6) spots.push([i, yT + 17]);
    if (!last || !spots.length) return [x0, yT - 7];
    for (i = 0; i < spots.length; i++) {
      var free = true;
      for (n = 0; n < last.runs.length && free; n++) {
        for (k = 0; k <= (STEPS - 1) * 4 && free; k++) {              /* every quarter step of every trace */
          var px = xPix(k / 4), py = yPix(at(last.runs[n].y, k / 4));
          if (px > spots[i][0] - 3 && px < spots[i][0] + wide + 3 && py > spots[i][1] - 14 && py < spots[i][1] + 5) free = false;
        }
      }
      if (free) return spots[i];
    }
    return spots[0];
  }
  function staticParts() {
    var inp = last ? last.inputs : DATA.episodes[0];
    findEvents(inp, !!last);
    var first = EV.first, dist = EV.dist;
    if (state.view === "mission") {
      track();
      q("[data-mission]").setAttribute("aria-label", "Example view, illustration only: the Sun, the orbits of Earth and Mars, a planned arc from Earth to Mars and one small craft" +
        (!last ? ". No run yet." : SOLO ? ". Its drift off the arc follows the output error of " + flown().ctrl.label + "."
          : " flown by controller " + state.fly.toUpperCase() + ", " + flown().ctrl.label + "."));
      return;
    }
    parts.title.textContent = last ? nb(UNITS + " · " + runName() + " of " + DATA.episodes.length) : UNITS;
    clear(parts.marks); clear(parts.ghost); clear(parts.labels);
    if (first >= 0) mark(first, "new target");
    if (dist >= 0) mark(dist, "disturbance");
    /* the target line is named where no trace of this run crosses the word */
    var spot = targetSpot(inp, first);
    var tl = el("text", { x: spot[0], y: spot[1], "class": "ch-mark-label" }, parts.labels);
    tl.textContent = "target";
    if (prev) {
      prev.runs.forEach(function (run, i) {
        el("polyline", { "class": "ch-line s-ghost" + (i ? " s-ghost-b" : ""), points: points(run.y, STEPS - 1) }, parts.ghost);
      });
      var gl = el("text", { x: G.l + G.pw - 6, y: G.t + G.ph - 8, "class": "ch-mark-label", "text-anchor": "end" }, parts.labels);
      gl.textContent = SOLO ? "thin line: before your change" : "thin lines: before your change";
    }
    SLOTS.forEach(function (key, i) {
      var half = last && last.runs[i].band !== null ? last.runs[i].band * (SWEEP / ((YMAX - YMIN) / 2)) : 0, d = dials[key];
      d.band.setAttribute("d", half > 0 ? arc(d.cx, d.cy, d.rs, -half, half) : "");
    });
    var label = "Chart: output over " + STEPS + " time steps. ";
    if (!last) label += "No run yet; the target is drawn.";
    else if (SOLO) label += last.runs[0].ctrl.label + " (solid line), with the target (dotted line).";
    else label += "Controller A, " + last.runs[0].ctrl.label + " (solid line), and controller B, " + last.runs[1].ctrl.label + " (dashed line), with the target (dotted line).";
    q("[data-chart]").setAttribute("aria-label", label);
    var event = dist >= 0 ? "the disturbance" : "the new target";
    var g = "Output gauge: " + (SOLO ? "one dial" : "one dial per controller") + ", scale 1 to 5. The needle shows the output now, the mark on the rim shows the target, the thick arc shows the range since " + event + ".";
    if (last && phase !== "running") {
      var ra = range(last.runs[0].y, STEPS - 1), rb = SOLO ? null : range(last.runs[1].y, STEPS - 1);
      g += " Since " + event + (SOLO ? ", the output ranged from " + fmt(ra[0], 2) + " to " + fmt(ra[1], 2)
        : ", A's output ranged from " + fmt(ra[0], 2) + " to " + fmt(ra[1], 2) + " and B's from " + fmt(rb[0], 2) + " to " + fmt(rb[1], 2)) +
        "; the target is " + fmt(inp.setpoint[STEPS - 1], 2) + ".";
    }
    q("[data-gauges]").setAttribute("aria-label", g);
    var key = q("[data-gauge-key]");
    key.setAttribute("data-default", "Needle: output now. Rim mark: target. Thick arc: range since " + event + ".");
    if (!key.classList.contains("is-note")) key.textContent = key.getAttribute("data-default");
  }

  /* ---- readouts, verdict, seal, notes ---- */
  function setMetric(key, text) { q('[data-metric="' + key + '"]').textContent = text; }
  function scores(show) {
    if (SOLO) return;                                  /* no score table in front of a visitor */
    ["a", "b"].forEach(function (k, i) {
      var r = show && last ? last.runs[i] : null;
      setMetric("iae-" + k, r ? (r.failure ? "failed" : fmt(r.iae, 2)) : "–");
      setMetric("os-" + k, r ? (r.overshoot === null ? "n/a" : fmt(r.overshoot, 1) + "%") : "–");
      setMetric("sat-" + k, r ? r.sat + " of " + STEPS + " steps" : "–");
    });
    var S = window.FMSim, A = show && last ? last.runs[0] : null, B = show && last ? last.runs[1] : null, low = { iae: "", os: "", sat: "" };
    if (A && B && !A.failure && !B.failure) {
      var swing = S.swingOf(S.score(A), S.score(B));
      low.iae = S.compare(A.iae, B.iae)[0]; low.os = swing ? swing[0] : ""; low.sat = S.compare(A.sat, B.sat)[0];
    }
    ["iae", "os", "sat"].forEach(function (m) {
      ["a", "b"].forEach(function (k) {
        var cell = q('[data-cell="' + m + "-" + k + '"]');
        cell.classList.toggle("lower", low[m] === k);
        cell.querySelector("[data-low]").hidden = low[m] !== k;
      });
    });
  }
  function verdict(lead, rest, winner) {
    var side = winner === "a" || winner === "b" ? winner : "", badge = q("[data-verdict-badge]");
    q("[data-verdict]").className = "verdict" + (side ? " v-" + side : "") + (lead ? "" : " no-lead");
    badge.hidden = !side; badge.textContent = side.toUpperCase();
    /* "B did better": the letter goes into the controller's badge, the words follow it */
    q("[data-verdict-lead]").textContent = lead ? (side ? lead.slice(1) : lead) + ": " : "";
    q("[data-verdict-rest]").textContent = nb(rest);
  }
  function offscale() {
    var note = q("[data-gauge-key]"), out = [];
    if (last && phase !== "running") {
      last.runs.forEach(function (r, i) {
        for (var k = 0; k < r.y.length; k++) {
          if (r.y[k] > YMAX || r.y[k] < YMIN) { out.push((SOLO ? "The output" : i ? "B" : "A") + " went off the scale at step\u00a0" + k + "."); break; }
        }
      });
    }
    /* the note takes the place of the reading key, so the display keeps its size */
    note.classList.toggle("is-note", out.length > 0);
    note.textContent = out.length ? out.join(" ") : note.getAttribute("data-default");
  }
  function stamp(kind, top, hash) {
    var s = q("[data-stamp]");
    s.className = "stamp" + (kind === "open" ? " is-open" : kind === "bad" ? " is-bad" : "");
    q("[data-stamp-top]").textContent = top; q("[data-stamp-hash]").textContent = hash;
    if (kind === "sealed") { void s.offsetWidth; s.classList.add("is-pressed"); }
  }
  function shortHash(h) { return h.slice(0, 4) + "…" + h.slice(-4); }
  function runName() { return last ? nb(DATA.episodes[last.episode].label) : "this run"; }
  function announce(text) { q("[data-announce]").textContent = text; }
  function playKey() {
    var b = q("[data-play]");
    b.hidden = !(last && phase === "sealed");
    b.textContent = reduced.matches ? "play" : "play again";
  }

  /* ---- running ---- */
  function compute(epIndex) {
    return window.FMSim.runCase(DATA, epIndex, values(), SLOTS.map(chosen));
  }
  function seal() {
    phase = "sealed";
    var again = window.FMSim.inputsSha256(last.inputs), ok = again === last.sha256;
    stamp(ok ? "sealed" : "bad", ok ? "sealed · unchanged" : "seal broken", "inputs " + shortHash(last.sha256));
    q("[data-seal-note]").textContent = !ok ? "The fingerprint of the inputs changed during the run. Do not trust this run."
      : SOLO ? "The fingerprint of this run's inputs, rechecked after the run, is unchanged."
      : "A and B got identical inputs. The fingerprint of those inputs, rechecked after the run, is unchanged.";
    /* a visitor reads what happened in this run, one controller, nothing compared; the developer view compares A and B */
    var v = SOLO ? { winner: "", lead: "", rest: window.FMSim.storyFor(last.runs[0]) } : window.FMSim.verdictFor(last.runs[0], last.runs[1]);
    last.verdict = v;
    verdict(v.lead, v.rest, v.winner);
    /* the bars keep their name once they carry a result */
    var waste = q("[data-waste-line]");
    if (waste) waste.textContent = (v.wasted.indexOf("No comparison") === 0 ? "" : "Bars: ") + v.wasted;
    scores(true); staticParts(); offscale(); frame(STEPS - 1);
    var b = q("[data-run]"); b.classList.remove("is-running"); b.removeAttribute("aria-busy");
    q("[data-run-label]").textContent = runLabel();
    playKey();
    announce(runName() + (ok ? ", sealed. " : ", seal broken: do not trust this run. ") + (v.lead ? v.lead + ": " : "") + v.rest);
    relayout();                                        /* the verdict may take a line more or less than before */
  }
  /* a press on the key (or Escape) during a run: straight to its end */
  function finish() {
    if (phase !== "running") return;
    cancelAnimationFrame(raf);
    seal();
  }
  function play() {
    cancelAnimationFrame(raf);
    phase = "running";
    var b = q("[data-run]"); b.classList.add("is-running"); b.setAttribute("aria-busy", "true");
    q("[data-run-label]").textContent = SKIP_LABEL;
    playKey();
    scores(false); offscale(); verdict("", RUNNING, "");
    q("[data-seal-note]").textContent = SOLO ? "The run is using its recorded inputs. The seal follows at the end."
      : "A and B are getting identical inputs. The seal follows at the end.";
    var waste = q("[data-waste-line]");
    if (waste) waste.textContent = "Bars: output wasted on corrections so far.";
    stamp("open", "running", "step\u00a00 of\u00a0" + STEPS);
    relayout();
    var t0 = performance.now(), shownStep = -1;
    started = t0;
    (function tick(now) {
      var f = clamp((now - t0) / DURATION, 0, 1), t = f * (STEPS - 1);
      frame(t);
      var step = Math.floor(t) + 1;
      if (step !== shownStep) { shownStep = step; q("[data-stamp-hash]").textContent = "step\u00a0" + step + " of\u00a0" + STEPS; }
      if (f < 1) raf = requestAnimationFrame(tick); else seal();
    })(t0);
  }
  function run(animate) {
    if (!check || !check.ok) return;
    /* Settings changed since the last run: the same practice run again, so the only difference is the change.
       Nothing changed: the next practice run, and no thin lines (they would compare two different runs). */
    var again = armed && last && state.shown >= 0, index = again ? state.shown : state.next;
    prev = again ? last : null;
    last = compute(index);
    names();
    state.shown = index; state.next = (index + 1) % DATA.episodes.length; state.hasRun = true;
    armed = false; q("[data-armed]").hidden = true;
    var title = q("[data-scores-title]");
    if (title) title.textContent = "Scores for " + runName() + ", lower is better";
    staticParts(); save();
    if (animate && !document.documentElement.classList.contains("fit")) {
      /* a long page (phone): bring the display into view before it moves */
      try { q(".pane:not([hidden])").scrollIntoView({ block: "nearest", behavior: reduced.matches ? "auto" : "smooth" }); } catch (e) { /* optional */ }
    }
    if (animate && !reduced.matches) play(); else seal();
  }

  /* ---- layout: one viewport on a desktop, content height elsewhere ---- */
  var FIT = "(min-width: 1200px) and (min-height: 700px)";
  function fitMode() {
    try { return window.parent.matchMedia(FIT).matches; } catch (e) { return window.matchMedia("(min-width: 1100px) and (min-height: 480px)").matches; }
  }
  var sized = "";
  function overflows() {
    var c = q(".controls"), l = q(".sim .lcd");
    return document.documentElement.scrollHeight > window.innerHeight + 1 || c.scrollHeight > c.clientHeight + 1 || l.scrollHeight > l.clientHeight + 1;
  }
  function boxKey(sel) { var b = q(sel).parentNode; return b.clientWidth + "x" + b.clientHeight; }
  function layout() {
    var root = document.documentElement, fit = fitMode(), fe = null;
    try { fe = window.frameElement; } catch (e) { fe = null; }
    if (fe) fe.style.removeProperty("height");
    root.classList.toggle("fit", fit);
    if (state.view === "mission") keyRoom();
    /* a window too short for the whole bench: give up one viewport and let the page scroll */
    if (fit && overflows()) { fit = false; root.classList.remove("fit"); }
    if (fe && !fit) {
      /* as tall as the content. Measured again after setting it: a style rule that depends on the frame's
         height (larger type in a tall frame) may have changed the content, and nothing may be cut off */
      for (var pass = 0, tall = ""; pass < 4; pass++) {
        var need = Math.ceil(q(".sim").getBoundingClientRect().height) + "px";
        if (need === tall) break;
        tall = need; fe.style.setProperty("height", need, "important");
      }
    }
    var key = state.view === "mission" ? "m/" + boxKey("[data-mission]") : "g/" + boxKey("[data-chart]") + "/" + boxKey("[data-gauges]");
    if (key !== sized) {
      sized = key;
      if (state.view === "mission") buildMission(); else { buildScope(); buildGauges(); }
      staticParts(); frame(phase === "running" ? cursor : last ? STEPS - 1 : 0);
    }
    drawTicks();
  }

  /* ---- start ---- */
  document.documentElement.classList.toggle("solo", SOLO);
  restore();
  buildControls(); names(); pressed();
  q("[data-trims]").hidden = !usesYou();
  check = window.FMSim.selfCheck(DATA);
  var port = q("[data-port]");
  if (check.ok) {
    q("[data-port-text]").textContent = nb("Simulator check: " + check.same + " of " + check.runs + " runs match the study's code.");
  } else {
    port.classList.add("is-bad"); q("[data-port-fill]").setAttribute("visibility", "hidden");
    q("[data-port-text]").textContent = nb("Simulator check failed: " + check.same + " of " + check.runs + " runs match the study's code.");
    var blocked = q("[data-blocked]"); blocked.hidden = false;
    blocked.textContent = "This page's copy of the simulator does not match the study's code. No numbers are shown.";
    q("[data-run]").disabled = true;
  }
  window.FMBench = {
    check: check, solo: SOLO, state: state, values: values, data: DATA, scale: { min: YMIN, max: YMAX, sweep: SWEEP, steps: STEPS },
    last: function () { return last; }, phase: function () { return phase; }, setView: setView, setFly: setFly,
    events: function () { return { first: EV.first, dist: EV.dist }; },
    /* for the checks: draw step t of the sealed run (the scope, the gauges and the example all read the same t) */
    seek: function (t) { if (phase === "sealed") frame(clamp(t, 0, STEPS - 1)); }
  };
  layout();
  if (check.ok && state.hasRun && state.shown >= 0) {
    /* coming back to the screen: show the last run again, without motion */
    state.next = state.shown; run(false);
  } else { scores(false); verdict("", check.ok ? idleLine() : "", ""); words(); }
  var pending = 0;
  function relayout() {
    if (!document.defaultView) return;                 /* the frame was replaced */
    if (!pending) pending = requestAnimationFrame(function () { pending = 0; layout(); });
  }
  window.addEventListener("resize", relayout);
  try { window.parent.addEventListener("resize", relayout); } catch (e) { /* not embedded */ }
  if (window.ResizeObserver) { var ro = new ResizeObserver(relayout); ro.observe(q(".controls")); ro.observe(q(".sim .lcd")); }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { sized = ""; relayout(); });
})();
