// Record the FusionMind lab (dashboard/lab_app.py, light theme) as two silent 1920x1080 films for the QR site.
// Start the lab first: python dashboard/run_lab.py --headless   (http://localhost:8502)
// Then: node record_lab.js <out folder> steps|check   (Node Playwright; requests not to localhost:8502 are blocked
// and counted). Convert the .webm with ffmpeg, from the printed ss for dur seconds: libx264, crf 23, yuv420p,
// 30 fps, +faststart, no audio (v4/demo/README.md).
const { chromium } = require('playwright');
const OUT = process.argv[2], FILM = process.argv[3];
const BASE = 'http://localhost:8502';
const CURSOR = `(() => { const add = () => { if (document.getElementById('fm-cur')) return;
  const c = document.createElement('div'); c.id = 'fm-cur';
  c.style.cssText = 'position:fixed;left:960px;top:700px;width:26px;height:26px;margin:-4px 0 0 -4px;z-index:2147483647;pointer-events:none;transition:left .7s ease,top .7s ease;';
  c.innerHTML = '<svg width="26" height="26" viewBox="0 0 26 26"><path d="M3 2 L3 21 L8 16 L11.5 24 L15 22.5 L11.5 15 L18.5 15 Z" fill="#111" stroke="#fff" stroke-width="1.6"/></svg>';
  document.documentElement.appendChild(c); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', add); else add(); })()`;
let blocked = 0;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, colorScheme: 'light',
    recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } } });
  await ctx.route('**/*', r => { const u = r.request().url();
    if (u.startsWith(BASE) || u.startsWith('ws://localhost:8502') || u.startsWith('data:') || u.startsWith('blob:')) return r.continue();
    blocked++; return r.abort(); });
  await ctx.addInitScript(CURSOR);
  const t0 = Date.now();
  const p = await ctx.newPage();
  const wait = ms => p.waitForTimeout(ms);
  const pos = async (x, y, instant) => p.evaluate(([x, y, i]) => { const c = document.getElementById('fm-cur');
    if (!c) return; c.style.transition = i ? 'none' : 'left .7s ease,top .7s ease'; c.style.left = x + 'px'; c.style.top = y + 'px'; }, [x, y, !!instant]);
  const press = async (name, after = 3500) => {
    const all = p.locator('button');
    const texts = await all.evaluateAll(bs => bs.map(b => b.innerText.trim()));
    const i = texts.indexOf(name);
    if (i < 0) throw new Error('no button ' + name + ' in ' + JSON.stringify(texts));
    const el = all.nth(i);
    const bb = await el.boundingBox();
    const x = bb.x + bb.width / 2, y = bb.y + bb.height / 2;
    await pos(x, y); await wait(850);
    await p.mouse.move(x, y); await p.mouse.click(x, y);
    await wait(after);
  };
  const settle = async () => { await p.waitForLoadState('networkidle'); await p.locator('[data-testid="stStatusWidget"]').waitFor({ state: 'hidden' }).catch(() => {}); };
  let start;
  if (FILM === 'steps') {
    await p.goto(`${BASE}/?step=rig&theme=light`); await settle(); await wait(2500);
    start = Date.now(); await wait(3000);
    // drag the slider for Method A's tries
    const thumb = p.getByRole('slider').first(); const tb = await thumb.boundingBox();
    let x = tb.x + tb.width / 2; const y = tb.y + tb.height / 2;
    await pos(x, y); await wait(900); await p.mouse.move(x, y); await p.mouse.down();
    for (const dx of [...Array(25).keys()].map(i => (i + 1) * 8)) { await p.mouse.move(x + dx, y); await pos(x + dx, y, true); await wait(40); }
    await p.mouse.up(); await wait(3500);
    await press('score on the cases it was tuned on', 4000);
    await press('keep only the luckiest run', 4000);
    await press('see the fair re-run', 5500);
    await press('next: the certificate', 2500);
    await press("random search (the bench's example)", 3500);
    await press('change one byte', 5000);
    await press('undo the change', 4000);
  } else {
    await p.goto(`${BASE}/?step=check&theme=light`); await settle(); await wait(2500);
    start = Date.now(); await wait(1500);
    await press('a fair comparison', 5000);
    await press('more tries for one', 5000);
    await press('scored on tuning data', 5000);
    const det = p.getByText('More detail: what the judge found').first(); const db = await det.boundingBox();
    await pos(db.x + 60, db.y + db.height / 2); await wait(850); await det.click(); await wait(4500);
    await press('a fair comparison', 4500);
  }
  const end = Date.now();
  const v = p.video(); await ctx.close(); await b.close();
  console.log(JSON.stringify({ film: FILM, video: await v.path(), ss: (start - t0) / 1000, dur: (end - start) / 1000, blocked }));
})();
