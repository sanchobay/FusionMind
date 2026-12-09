/* Browser port of the FusionMind simulation core. NO new model lives here.
 *
 * Each function mirrors one core function, with the same operation order, so that
 * IEEE-754 doubles give the same bits as Python:
 *   pid()          src/fusionmind/controllers/pid.py        (PID.reset / act / observe_applied)
 *   legacy()       src/fusionmind/controllers/legacy_ffp.py (LegacyFFP.act)
 *   runEpisode()   src/fusionmind/sim/runner.py + sim/actuator.py + plants/surrogate.py
 *   applyChange()  dashboard/backend/whatif.py              (apply, window_for)
 *   measure()      src/fusionmind/metrics.py                (measure, step_window)
 *   inputsSha256() src/fusionmind/sim/inputs.py             (EpisodeInputs.compute_sha256)
 *   story()        dashboard/backend/verdict.py             (story: one controller, one run)
 *   verdict()      dashboard/backend/verdict.py             (verdict, wasted, times: two controllers, developer view)
 * selfCheck() repeats the reference runs made by the Python backend
 * (dashboard/backend/bench.py) and reports any difference. The bench shows
 * numbers only when every reference trace, score and sentence is identical.
 */
(function (root) {
  "use strict";

  function clip(value, minimum, maximum) { return Math.max(minimum, Math.min(maximum, value)); }

  /* ---- controllers ---- */
  function pid(gains, ratio) {
    var Kp = gains[0], Ki = gains[1], Kd = gains[2];
    var dt, Tt, TtEff, Tf, a, b, I, D, yPrev, error, command;
    return {
      reset: function (limits, uInit, r0, y0, step) {
        dt = step;
        Tt = null;
        if (Ki > 0) {
          var Ti = Kp / Ki;
          Tt = Kd > 0 ? Math.sqrt(Ti * (Kd / Kp)) : Ti;
        }
        TtEff = Tt !== null ? Math.max(Tt, dt) : null;
        Tf = Kd === 0 ? 0.0 : (Kd / Kp) / ratio;
        a = Tf / (Tf + dt);
        b = Kd / (Tf + dt);
        I = uInit; D = 0.0; yPrev = null; error = 0.0; command = I;
      },
      act: function (k, r, yMeas) {
        error = r - yMeas;
        if (yPrev === null) yPrev = yMeas;
        D = a * D - b * (yMeas - yPrev);
        yPrev = yMeas;
        command = Kp * error + I + D;
        return command;
      },
      observe: function (k, uCmd, uApplied) {
        if (Ki > 0) {
          var integral = dt * Ki * error;
          var tracking = (dt / TtEff) * (uApplied - uCmd);
          I = I + integral + tracking;
        }
      }
    };
  }

  function legacy(kp) {
    return {
      reset: function () {},
      act: function (k, r, yMeas) { return r + kp * (r - yMeas); },
      observe: function () {}
    };
  }

  function build(ctrl, ratio) {
    return ctrl.kind === "legacy" ? legacy(ctrl.kp) : pid(ctrl.gains, ratio);
  }

  /* ---- runner: the normative order of TRD 3.5 ---- */
  function runEpisode(inputs, controller) {
    var p = inputs.plant, n = inputs.setpoint.length, dt = inputs.dt;
    var initialSteps = p.d, queue = [], head = 0;
    var x = inputs.x0, truth = x;
    controller.reset([p.u_min, p.u_max], inputs.u_init, inputs.setpoint[0], truth + inputs.meas_noise[0], dt);
    var y = new Array(n), u = new Array(n), sat = 0, ok = true;
    for (var k = 0; k < n; k++) {
      var measured = truth + inputs.meas_noise[k];
      var command = controller.act(k, inputs.setpoint[k], measured);
      if (!isFinite(command)) { ok = false; break; }
      var applied = clip(command, p.u_min, p.u_max);
      if (applied !== command) sat++;
      controller.observe(k, command, applied);
      var effective;
      queue.push(applied);
      if (initialSteps) { initialSteps -= 1; effective = inputs.u_init; }
      else { effective = queue[head++]; }
      x = x + p.alpha * (p.K * effective - x) + inputs.disturbance[k];
      y[k] = truth; u[k] = applied;
      truth = x;
    }
    return { y: y, u: u, sat: sat, xFinal: truth, ok: ok };
  }

  /* ---- what-if: fader positions -> changed inputs (dashboard/backend/bench.py + whatif.py) ---- */
  function changeFor(values, baseUMax) {
    return {
      gain_factor: values.mismatch,
      extra_delay: values.delay,
      u_max: values.limit >= baseUMax ? null : values.limit,
      pulse_level: values.disturbance,
      noise_factor: values.noise
    };
  }
  function isIdentity(c) {
    return c.gain_factor === 1 && c.extra_delay === 0 && c.u_max === null && c.pulse_level === 0 && c.noise_factor === 1;
  }
  function applyChange(ep, change, pulse) {
    if (isIdentity(change)) return ep;
    var p = ep.plant, kNew = p.K * change.gain_factor;
    var uMax = change.u_max === null ? p.u_max : change.u_max;
    var plant = { alpha: p.alpha, K: kNew, d: p.d + change.extra_delay, u_min: p.u_min, u_max: uMax, state_bounds: p.state_bounds };
    var disturbance = ep.disturbance.slice();
    if (change.pulse_level) {
      var start = Math.min(pulse.start, disturbance.length);
      var stop = Math.min(start + pulse.length, disturbance.length);
      for (var i = start; i < stop; i++) disturbance[i] += change.pulse_level;
    }
    var noise = ep.meas_noise.map(function (v) { return v * change.noise_factor; });
    return {
      key: ep.key, plant: plant, setpoint: ep.setpoint, disturbance: disturbance, meas_noise: noise,
      x0: ep.x0, u_init: clip(ep.x0 / kNew, plant.u_min, plant.u_max), dt: ep.dt,
      window: ep.window, ratio: ep.ratio
    };
  }

  /* ---- metrics (ADR-008) ---- */
  function stepWindow(r, w, minimum) {
    var changes = [], k;
    for (k = 1; k < r.length; k++) if (r[k] !== r[k - 1]) changes.push(k);
    if (!changes.length) return null;
    var start = changes[0];
    for (k = 0; k <= start; k++) if (w[k] !== 0) return null;
    var next = -1;
    for (k = start + 1; k < w.length; k++) if (w[k] !== 0) { next = k; break; }
    var end = Math.min(changes.length > 1 ? changes[1] : r.length, next >= 0 ? next : r.length);
    return end - start < minimum ? null : [start, end];
  }
  function windowFor(ep, inputs, lMin) {
    return ep.window ? stepWindow(inputs.setpoint, inputs.disturbance, lMin) : null;
  }
  /* numpy's pairwise summation for n <= 128 (numpy/_core/src/umath/loops_utils.h.src) */
  function pairwiseSum(a) {
    var n = a.length, i, res;
    if (n < 8) { res = 0.0; for (i = 0; i < n; i++) res += a[i]; return res; }
    var r = a.slice(0, 8);
    for (i = 8; i < n - (n % 8); i += 8) for (var j = 0; j < 8; j++) r[j] += a[i + j];
    res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
    for (; i < n; i++) res += a[i];
    return res;
  }
  function measure(run, inputs, window, epsilon) {
    var r = inputs.setpoint, y = run.y, n = r.length, k;
    var finite = run.ok && isFinite(run.xFinal);
    for (k = 0; finite && k < n; k++) finite = isFinite(y[k]) && isFinite(run.u[k]);
    var none = { iae: null, overshoot: null, settle: null, settled: null, band: null, sat: run.sat };
    if (!finite) { none.failure = "non-finite output or command"; return none; }
    var err = new Array(n);
    for (k = 0; k < n; k++) err[k] = Math.abs(r[k] - y[k]);
    var iae = inputs.dt * pairwiseSum(err), overshoot = null, settle = null, settled = null, band = null;
    if (window) {
      var start = window[0], end = window[1];
      var delta = r[start] - y[start], amplitude = Math.abs(delta);
      if (amplitude >= epsilon) {
        var sign = delta > 0 ? 1 : delta < 0 ? -1 : 0, peak = -Infinity, first = 0;
        band = 0.02 * amplitude;                         /* the core's settle band, in output units */
        for (k = start; k < end; k++) {
          peak = Math.max(peak, sign * (y[k] - r[start]));
          if (Math.abs(y[k] - r[start]) > band) first = k - start + 1;
        }
        overshoot = 100 * (Math.max(0.0, peak) / amplitude);
        settle = first;                                  /* steps; the core's settling_time / dt */
        settled = first !== end - start;
      }
    }
    if (!isFinite(iae) || (overshoot !== null && !isFinite(overshoot))) { none.failure = "metric arithmetic overflow"; return none; }
    return { failure: null, iae: iae, overshoot: overshoot, settle: settle, settled: settled, band: band, sat: run.sat };
  }

  /* ---- the plain verdict (dashboard/backend/verdict.py, same order of operations) ---- */
  var SAME_BELOW = 1.1, SWING_FLOOR = 0.5, NO_SWING_BELOW = 0.05;
  function times(ratio) {
    if (!isFinite(ratio) || ratio >= 100) return "more than 100";
    if (ratio >= 10) return String(Math.floor(ratio + 0.5));
    var tenths = Math.floor(ratio * 10 + 0.5), whole = Math.floor(tenths / 10), frac = tenths % 10;
    return frac === 0 ? String(whole) : whole + "." + frac;
  }
  function compare(a, b) {                               /* lower is better */
    var low = Math.min(a, b), high = Math.max(a, b);
    if (high <= 0) return ["same", 1.0];
    var ratio = low <= 0 ? Infinity : high / low;
    if (ratio < SAME_BELOW) return ["same", ratio];
    return [a < b ? "a" : "b", ratio];
  }
  function other(side) { return side === "a" ? "b" : "a"; }
  function score(run) {
    return { total_error: run.iae, overshoot: run.overshoot, settle_steps: run.settle, settled: run.settled, failed: run.failure !== null };
  }
  function swingOf(a, b) {                               /* [side that swung less or "same", ratio] */
    if (a.overshoot === null || b.overshoot === null) return null;
    if (Math.max(a.overshoot, b.overshoot) < SWING_FLOOR) return ["same", 1.0];
    var noneA = a.overshoot < NO_SWING_BELOW, noneB = b.overshoot < NO_SWING_BELOW;
    if (noneA || noneB) return [noneA ? "a" : "b", Infinity];
    return compare(a.overshoot, b.overshoot);
  }
  function settleOf(a, b) {
    if (a.settled === null || b.settled === null || a.settle_steps === null || b.settle_steps === null) return null;
    if (a.settled && b.settled) {
      var side = compare(a.settle_steps, b.settle_steps)[0];
      return side === "same" ? null : [side, false];
    }
    if (a.settled || b.settled) return [a.settled ? "a" : "b", true];
    return null;
  }
  function verdict(a, b, pushed) {
    var win, won, lost;
    if (a.failed && b.failed) return { winner: "none", lead: "Both failed", rest: "A and B lost control; their output ran away." };
    if (a.failed || b.failed) {
      win = a.failed ? "b" : "a"; won = win.toUpperCase(); lost = other(win).toUpperCase();
      return { winner: win, lead: won + " did better", rest: lost + " lost control (its output ran away); " + won + " completed the run." };
    }
    var error = compare(a.total_error, b.total_error), swing = swingOf(a, b), settle = settleOf(a, b);
    var sc = { a: a, b: b }, parts = [], tail = "", less, more, said, on;
    /* the way to the new target: swing past it, then the time to settle on it */
    if (swing !== null && swing[0] !== "same") {
      less = swing[0].toUpperCase(); more = other(swing[0]).toUpperCase();
      parts.push(!isFinite(swing[1]) ? less + " did not swing past the new target"
        : sc[swing[0]].overshoot < SWING_FLOOR ? less + " barely swung past the new target"
        : more + " swung past the new target " + times(swing[1]) + "× as far as " + less);
    }
    if (settle !== null) {
      on = parts.length ? "it" : "the new target";
      parts.push(settle[1]
        ? "only " + settle[0].toUpperCase() + " settled on " + on
        : settle[0].toUpperCase() + " settled on " + on + " sooner (" + sc[settle[0]].settle_steps + " steps against " + sc[other(settle[0])].settle_steps + ")");
    }
    if (parts.length) {
      said = parts.join(", and ");
      tail = " " + (pushed ? "Before the disturbance, " + said : said.charAt(0).toUpperCase() + said.slice(1)) + ".";
    }
    if (error[0] !== "same") {
      won = error[0].toUpperCase(); lost = other(error[0]).toUpperCase();
      return { winner: error[0], lead: won + " did better", rest: lost + "'s total error was " + times(error[1]) + "× as large as " + won + "'s." + tail };
    }
    return { winner: "tie", lead: "About the same", rest: "total errors less than 10% apart." + tail };
  }
  function wasted(a, b) {
    if (a.failed || b.failed) return "No comparison: a run failed.";
    var c = compare(a.total_error, b.total_error);
    if (c[0] === "same") return "A and B wasted about the same output on corrections.";
    return other(c[0]).toUpperCase() + " wasted " + times(c[1]) + "× as much output on corrections as " + c[0].toUpperCase() + ".";
  }
  /* one sentence about one controller in one run; it compares nothing (verdict.story, same order) */
  function story(run, pushed) {
    var swung, said;
    if (run.failed) return "The controller lost control: its output ran away.";
    if (run.overshoot === null || run.settled === null || run.settle_steps === null) return "The controller completed the run.";
    swung = run.overshoot >= SWING_FLOOR;
    if (run.settled) {
      said = "the output took " + (run.settle_steps === 1 ? "1 step" : run.settle_steps + " steps") + " to reach the new target and stay there";
      if (swung) said += ", after swinging past it by " + times(run.overshoot) + "% of the change";
      else if (run.overshoot < NO_SWING_BELOW) said += ", without swinging past it";
      else said += ", barely swinging past it";
    } else if (swung) {
      said = "the output swung past the new target by " + times(run.overshoot) + "% of the change and did not settle on it";
    } else if (pushed) {
      said = "the output did not settle on the new target: it was still short of it";
    } else {
      said = "the output did not settle on the new target: it ended the run short of it";
    }
    return (pushed ? "Before the disturbance, " + said : said.charAt(0).toUpperCase() + said.slice(1)) + ".";
  }
  function storyFor(run) { return story(score(run), run.pushed === true); }
  function verdictFor(runA, runB) {
    var a = score(runA), b = score(runB), v = verdict(a, b, runA.pushed === true);
    v.wasted = wasted(a, b);
    return v;
  }

  /* ---- input hash: canonical JSON header + float64 bytes, as the core does ---- */
  function pyFloat(x) {
    if (Object.is(x, -0)) return "-0.0";
    var ax = Math.abs(x);
    if (ax !== 0 && (ax < 1e-4 || ax >= 1e16)) {
      var parts = x.toExponential().split("e"), exp = parseInt(parts[1], 10);
      return parts[0] + "e" + (exp < 0 ? "-" : "+") + (Math.abs(exp) < 10 ? "0" : "") + Math.abs(exp);
    }
    return Number.isInteger(x) ? x.toFixed(1) : String(x);
  }
  function headerJson(inputs) {
    var p = inputs.plant, k = inputs.key, n = inputs.setpoint.length;
    function arr(name) { return '{"dtype":"<f8","name":"' + name + '","shape":[' + n + "]}"; }
    return '{"arrays":[' + arr("setpoint") + "," + arr("disturbance") + "," + arr("meas_noise") + "]" +
      ',"dt":' + pyFloat(inputs.dt) +
      ',"key":{"sample_index":' + k.sample_index + ',"scenario_index":' + k.scenario_index +
      ',"split_id":' + k.split_id + ',"suite_version":' + JSON.stringify(k.suite_version) + "}" +
      ',"plant_params":{"K":' + pyFloat(p.K) + ',"alpha":' + pyFloat(p.alpha) + ',"d":' + p.d +
      ',"state_bounds":' + (p.state_bounds === null ? "null" : "[" + p.state_bounds.map(pyFloat).join(",") + "]") +
      ',"u_max":' + pyFloat(p.u_max) + ',"u_min":' + pyFloat(p.u_min) + "}" +
      ',"u_init":' + pyFloat(inputs.u_init) + ',"x0":' + pyFloat(inputs.x0) + "}";
  }
  var K256 = (function () {
    var out = [], n = 2;
    function prime(v) { for (var d = 2; d * d <= v; d++) if (v % d === 0) return false; return true; }
    function frac(v) { return ((v - Math.floor(v)) * 4294967296) >>> 0; }
    var h = [];
    while (out.length < 64) {
      if (prime(n)) { if (h.length < 8) h.push(frac(Math.sqrt(n))); out.push(frac(Math.cbrt(n))); }
      n++;
    }
    return { k: out, h: h };
  })();
  function sha256Hex(bytes) {
    var h = K256.h.slice(), k = K256.k, len = bytes.length;
    var total = ((len + 9 + 63) >> 6) << 6, m = new Uint8Array(total);
    m.set(bytes); m[len] = 0x80;
    var view = new DataView(m.buffer);
    view.setUint32(total - 8, Math.floor((len * 8) / 4294967296)); view.setUint32(total - 4, (len * 8) >>> 0);
    var w = new Uint32Array(64);
    function rotr(v, s) { return (v >>> s) | (v << (32 - s)); }
    for (var off = 0; off < total; off += 64) {
      var i;
      for (i = 0; i < 16; i++) w[i] = view.getUint32(off + i * 4);
      for (i = 16; i < 64; i++) {
        var s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        var s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      var a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (i = 0; i < 64; i++) {
        var S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25), ch = (e & f) ^ (~e & g);
        var t1 = (hh + S1 + ch + k[i] + w[i]) >>> 0;
        var S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22), maj = (a & b) ^ (a & c) ^ (b & c);
        var t2 = (S0 + maj) >>> 0;
        hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0; h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
      h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0; h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
    }
    return h.map(function (v) { return ("00000000" + v.toString(16)).slice(-8); }).join("");
  }
  function inputsSha256(inputs) {
    var header = new TextEncoder().encode(headerJson(inputs) + "\n");
    var n = inputs.setpoint.length, out = new Uint8Array(header.length + 3 * n * 8);
    out.set(header);
    var view = new DataView(out.buffer), off = header.length;
    [inputs.setpoint, inputs.disturbance, inputs.meas_noise].forEach(function (a) {
      for (var i = 0; i < n; i++) { view.setFloat64(off, a[i], true); off += 8; }
    });
    return sha256Hex(out);
  }

  /* ---- one bench run: every chosen controller on the same what-if inputs ---- */
  function runCase(data, epIndex, values, ctrls) {
    var ep = data.episodes[epIndex];
    var inputs = applyChange(ep, changeFor(values, ep.plant.u_max), data.pulse);
    var window = windowFor(ep, inputs, data.l_min);
    /* the measured stretch ended because a disturbance arrived (bench.pushed) */
    var pushed = window !== null && window[1] < inputs.disturbance.length && inputs.disturbance[window[1]] !== 0;
    var runs = ctrls.map(function (c) {
      var run = runEpisode(inputs, build(c, ep.ratio));
      var m = measure(run, inputs, window, data.epsilon);
      return {
        ctrl: c, y: run.y, u: run.u, iae: m.iae, overshoot: m.overshoot, settle: m.settle, settled: m.settled,
        band: m.band, sat: m.sat, failure: m.failure, pushed: pushed
      };
    });
    return { episode: epIndex, inputs: inputs, window: window, pushed: pushed, sha256: inputsSha256(inputs), runs: runs };
  }

  /* ---- self-check against the Python backend's reference runs ---- */
  function selfCheck(data) {
    var runs = 0, same = 0, hashes = 0, hashSame = 0, worstMetric = 0, lines = 0, linesSame = 0, notes = [];
    data.reference.forEach(function (ref, index) {
      var got = runCase(data, ref.episode, ref.values, data.controllers), byId = {};
      hashes++;
      if (got.sha256 === ref.sha256) hashSame++; else notes.push("case " + index + ": input hash differs");
      got.runs.forEach(function (run) {
        var want = ref.runs[run.ctrl.id], k;
        var exact = run.sat === want.sat && run.settle === want.settle && run.settled === want.settled;
        byId[run.ctrl.id] = run;
        runs++;
        for (k = 0; exact && k < want.y.length; k++) exact = run.y[k] === want.y[k] && run.u[k] === want.u[k];
        if (exact) same++; else notes.push("case " + index + " " + run.ctrl.id + ": trace differs");
        [["iae", want.iae], ["overshoot", want.overshoot]].forEach(function (pair) {
          var a = run[pair[0]], b = pair[1];
          if ((a === null) !== (b === null)) { worstMetric = Infinity; return; }
          if (a !== null) worstMetric = Math.max(worstMetric, Math.abs(a - b));
        });
      });
      Object.keys(ref.stories || {}).forEach(function (id) {
        lines++;
        if (byId[id] && storyFor(byId[id]) === ref.stories[id]) linesSame++;
        else notes.push("case " + index + " " + id + ": sentence differs");
      });
      Object.keys(ref.verdicts || {}).forEach(function (pair) {
        var ids = pair.split(">"), want = ref.verdicts[pair], v = verdictFor(byId[ids[0]], byId[ids[1]]);
        lines++;
        if (v.winner === want.winner && v.lead === want.lead && v.rest === want.rest && v.wasted === want.wasted) linesSame++;
        else notes.push("case " + index + " " + pair + ": verdict differs");
      });
    });
    return {
      ok: same === runs && hashSame === hashes && worstMetric <= 1e-9 && linesSame === lines,
      runs: runs, same: same, hashes: hashes, hashSame: hashSame, worstMetric: worstMetric,
      lines: lines, linesSame: linesSame, notes: notes
    };
  }

  root.FMSim = {
    runCase: runCase, selfCheck: selfCheck, inputsSha256: inputsSha256, changeFor: changeFor,
    runEpisode: runEpisode, build: build, applyChange: applyChange, measure: measure, sha256Hex: sha256Hex,
    verdictFor: verdictFor, verdict: verdict, wasted: wasted, score: score, times: times, compare: compare, swingOf: swingOf,
    story: story, storyFor: storyFor
  };
})(typeof window !== "undefined" ? window : globalThis);
