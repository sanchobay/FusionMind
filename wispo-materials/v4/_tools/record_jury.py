"""Record the jury view of the dashboard to an MP4: the fallback films of version 3.

A copy of record_video.py (version 2), changed for the jury view of the new
dashboard. The method is the same: the screencast of a headless Chromium page
(DevTools protocol, through Playwright) as lossless PNG frames, each with the
time it arrived, put together by ffmpeg. Only the page is recorded, never the
desktop. 1920 x 1080 point for point, light theme, no audio.

What changed against record_video.py:
- two takes. "cheat": the screen Try to cheat, timed to demo/TRY-TO-CHEAT-30s.md
  (sealed; 5.2 typed into the field of one case, one character at a time; the
  file check; the answer "seal broken · rejected" with the row "Changed"; the
  sealed copy put back). "bench": the Overview, then the bench with the one
  controller the jury view starts with, the legacy controller, and no run.
  A run is left out on purpose: while it draws, the display says "Running:
  closer to the target is better.", and once it has finished the bench offers
  a "replay" key (bench.js, play() and playKey()); neither may be in the film.
- no plate is laid over the picture. The page itself carries the label
  "dev split · illustrative · not evidence" on both screens.
- the words on the screen are read from the page and from its frames (the bench
  is an iframe): visible text only, at every mark and every 1.5 s. They are
  written to build/video3/<name>-screens.txt and checked for the words of the
  brief (build/video3/<name>-wordcheck.txt).
- the raw frame nearest to a chosen moment is kept as a lossless still (the
  preview picture), and a sheet of stills at a third of their size is made.
- "probe": no film. Opens both screens and prints where their parts are, so
  that the pointer can be parked where it covers no text.

Nothing on the page is changed or hidden. The one thing added to the page is
the pointer, drawn by this script so that the clicks are visible (a screencast
carries no system cursor). Only file: and localhost addresses are allowed; any
other request is blocked and counted.

Usage (C:\\Projects\\fm-tools\\venv\\Scripts\\python.exe -I -B record_jury.py ...):
  record_jury.py probe http://localhost:8501
  record_jury.py cheat http://localhost:8501 <out.mp4> [--still <out.png>]
  record_jury.py bench http://localhost:8501 <out.mp4> [--still <out.png>]
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from playwright.async_api import async_playwright

W, H = 1920, 1080
HERE = Path(__file__).resolve().parent
BUILD = HERE / "build" / "video3"
ALLOWED = ("file:", "data:", "blob:", "about:", "http://localhost:", "ws://localhost:")
CASE = 3  # the practice case whose saved number is changed
TYPED = "5.2"  # typed one character at a time
SAMPLE = 1.5  # seconds between two readings of the words on the screen
# where the pointer rests: the empty right margin (the page's content ends at x = 1683 at this size)
REST = (1775, 300)
# the words of the brief that may not be on the screen, and words to report
CHECKS = (
    r"\breplay\b", r"\bplay\b", r"\bbetter\b", r"\bbest\b", r"\bworse\b", r"\bbeats?\b", r"\bwinner\b",
    r"\bimprov\w*", r"\bmock\b", r"\bpending\b", r"\bTBD\b", r"\bthrust\w*", r"\[wording", r"\bTier 1\b",
    r"Your own settings", r"\bMars\b", r"\bmission\b", r"\bscores?\b", r"\bA and B\b", r"\bgrid\b",
    r"cross-entropy", r"dev split · illustrative · not evidence",
)  # fmt: skip

POINTER_JS = """
(start) => {
  if (document.getElementById('fm-rec-pointer')) return;
  const box = document.createElement('div');
  box.id = 'fm-rec-pointer';
  box.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;pointer-events:none;z-index:2147483647;' +
    'transition:transform .75s cubic-bezier(.3,.1,.2,1);transform:translate(' + start[0] + 'px,' + start[1] + 'px)';
  box.innerHTML =
    '<div id="fm-rec-ring" style="position:absolute;left:-17px;top:-17px;width:34px;height:34px;border-radius:50%;' +
    'border:3px solid #17181B;opacity:0;box-sizing:border-box"></div>' +
    '<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30" viewBox="0 0 30 30" ' +
    'style="position:absolute;left:-5px;top:-3px;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))">' +
    '<path d="M5 3 L5 23 L10.4 18.2 L13.9 26 L17.2 24.5 L13.8 16.9 L21 16.9 Z" fill="#17181B" stroke="#FFFFFF" ' +
    'stroke-width="1.7" stroke-linejoin="round"/></svg>';
  document.body.appendChild(box);
  window.fmRecMove = (x, y) => { box.style.transform = 'translate(' + x + 'px,' + y + 'px)'; };
  window.fmRecClick = () => {
    document.getElementById('fm-rec-ring').animate(
      [{opacity: .9, transform: 'scale(.35)'}, {opacity: 0, transform: 'scale(1.5)'}],
      {duration: 520, easing: 'ease-out'});
  };
}
"""

# The words a document draws: text nodes that are not hidden (no [hidden] above
# them, not display:none, visibility:hidden or opacity 0), what fields show, and
# the one name a closed picker shows (its other options are not drawn). Text for
# screen readers only (.sr-only) is kept apart: it is not drawn either.
WORDS_JS = r"""() => {
  const drawn = [], unseen = [];
  const off = (el) => !!el.closest('script, style, noscript, template, select, [hidden], #fm-rec-pointer')
    || (el.checkVisibility && !el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true}));
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const el = walker.currentNode.parentElement, text = walker.currentNode.textContent.replace(/\s+/g, ' ').trim();
    if (!text || !el || off(el)) continue;
    (el.closest('.sr-only') ? unseen : drawn).push(text);
  }
  for (const f of document.querySelectorAll('input, textarea')) {
    if (['hidden', 'range', 'checkbox', 'radio'].includes(f.type) || off(f)) continue;
    if (f.value) drawn.push('[field shows] ' + f.value);
    else if (f.placeholder) drawn.push('[empty field shows] ' + f.placeholder);
  }
  for (const s of document.querySelectorAll('select')) {
    if (s.closest('[hidden]') || (s.checkVisibility && !s.checkVisibility())) continue;
    const o = s.options[s.selectedIndex];
    drawn.push('[picker shows] ' + (o ? o.textContent.trim() : ''));
  }
  return [drawn.join('\n'), unseen.join('\n')];
}"""

BENCH_STATE_JS = """() => {
  const b = window.FMBench, s = document.querySelector('[data-ctrl="a"]');
  return {solo: b.solo, controller: b.state.a, phase: b.phase(), check: b.check.ok,
          picker: s ? s.options[s.selectedIndex].textContent.trim() : null,
          pickers: document.querySelectorAll('select[data-ctrl]').length};
}"""


def say(text: str) -> None:
    print(text.encode("ascii", "replace").decode("ascii"), flush=True)


class Take:
    """One recording: a page, its screencast frames, a drawn pointer, time marks, the words read."""

    def __init__(self, raw_dir: Path | None) -> None:
        self.raw_dir = raw_dir
        self.blocked: list[str] = []
        self.frames: list[tuple[float, str]] = []
        self.marks: list[tuple[float, str]] = []
        self.texts: list[tuple[float, str, str, str]] = []
        self.readings = 0
        self.start = 0.0
        self.end = 0.0
        self.still_at: float | None = None
        self.pos = REST
        self.sampler: asyncio.Future | None = None

    async def open(self, browser) -> None:
        self.context = await browser.new_context(
            viewport={"width": W, "height": H}, device_scale_factor=1, color_scheme="light", locale="en-US"
        )
        await self.context.route("**/*", self._route)
        self.page = await self.context.new_page()
        self.cdp = await self.context.new_cdp_session(self.page)
        self.cdp.on("Page.screencastFrame", lambda params: asyncio.ensure_future(self._frame(params)))

    async def _route(self, route) -> None:
        url = route.request.url
        if url.startswith(ALLOWED):
            await route.continue_()
        else:
            self.blocked.append(url.split("?")[0][:120])
            await route.abort()

    async def _frame(self, params: dict) -> None:
        name = f"f-{len(self.frames) + 1:05d}.png"
        self.frames.append((time.time(), name))
        (self.raw_dir / name).write_bytes(base64.b64decode(params["data"]))
        await self.cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})

    async def words(self) -> tuple[str, str]:
        drawn, unseen = [], []
        for f in self.page.frames:
            try:
                d, u = await f.evaluate(WORDS_JS)
            except Exception:  # noqa: BLE001 - a frame that a rerun is replacing; the next reading has it
                continue
            if d:
                drawn.append(d if f == self.page.main_frame else "--- inside a frame ---\n" + d)
            if u:
                unseen.append(u)
        return "\n".join(drawn).replace("\u00a0", " "), "\n".join(unseen).replace("\u00a0", " ")

    async def _sample(self) -> None:
        last = None
        while True:
            await asyncio.sleep(SAMPLE)
            words = await self.words()
            self.readings += 1
            if words != last:
                self.texts.append((time.time() - self.start, "reading", *words))
                last = words

    async def begin(self) -> None:
        """The picture is ready: start the screencast; what came before is not kept."""
        await self.cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})
        await self.page.evaluate(POINTER_JS, list(self.pos))
        await self.page.wait_for_timeout(900)
        self.start = time.time()
        self.sampler = asyncio.ensure_future(self._sample())

    def now(self) -> float:
        return time.time() - self.start

    async def mark(self, name: str) -> None:
        now = self.now()
        self.marks.append((now, name))
        drawn, unseen = await self.words()
        self.texts.append((now, name, drawn, unseen))
        say(f"  {now:6.1f} s  {name}")

    async def until(self, seconds: float) -> None:
        """Wait until the film has run this long (no wait if it already has)."""
        left = seconds - self.now()
        if left > 0:
            await self.page.wait_for_timeout(int(left * 1000))

    async def _to(self, x: float, y: float, travel: int = 800) -> None:
        await self.page.evaluate("([x, y]) => window.fmRecMove(x, y)", [x, y])
        await self.page.wait_for_timeout(travel)
        await self.page.mouse.move(x, y)
        self.pos = (x, y)

    async def click(self, target, dy: float = 0.66) -> None:
        """Pointer to the key (0.8 s), a short rest, the click: it lands about 1.15 s after the call."""
        box = await target.bounding_box()
        x, y = box["x"] + box["width"] * 0.5, box["y"] + box["height"] * dy
        await self._to(x, y)
        await self.page.wait_for_timeout(350)
        await self.page.evaluate("window.fmRecClick()")
        await self.page.mouse.click(x, y)
        say(f"  {self.now():6.1f} s  click at {x:.0f},{y:.0f}")

    async def point(self, target, dx: float = 0.5, dy: float = 0.5, off_x: float = 0.0) -> None:
        """Pointer onto a part of the page, no click (a hover may show the page's own hint)."""
        box = await target.bounding_box()
        await self._to(box["x"] + box["width"] * dx + off_x, box["y"] + box["height"] * dy)

    async def park(self, x: float, y: float) -> None:
        """Move the pointer off the part of the screen that is being read."""
        await self._to(x, y, 850)

    async def finish(self) -> None:
        self.end = time.time()
        if self.sampler:
            self.sampler.cancel()
            try:
                await self.sampler
            except (asyncio.CancelledError, Exception):  # noqa: BLE001 - the sampler is stopped either way
                pass
        await self.cdp.send("Page.stopScreencast")
        await self.page.wait_for_timeout(200)
        await self.context.close()


async def box_of(locator) -> list[int] | None:
    try:
        b = await locator.first.bounding_box(timeout=3000)
    except Exception:  # noqa: BLE001 - not on the page: reported as missing
        return None
    return None if b is None else [round(b["x"]), round(b["y"]), round(b["width"]), round(b["height"])]


async def bench_frame(page, timeout_s: float = 90.0):
    """The bench's iframe, once its simulator has checked itself against the backend."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        for f in page.frames:
            if f is page.main_frame:
                continue
            try:
                if await f.evaluate("() => !!(window.FMBench && window.FMBench.check && window.FMBench.check.ok)"):
                    return f
            except Exception:  # noqa: BLE001 - a frame still loading
                pass
        await page.wait_for_timeout(250)
    raise SystemExit("the bench did not start")


async def open_screen(page, base: str, screen: str, ready: str) -> None:
    await page.goto(f"{base}/?screen={screen}&theme=light", wait_until="networkidle")
    await page.wait_for_selector(".st-key-fm-topbar", timeout=90000)
    await page.wait_for_selector(ready, timeout=90000)
    await page.wait_for_timeout(1500)


async def take_probe(t: Take, base: str) -> None:
    p, out = t.page, {}
    await open_screen(p, base, "tamper", ".st-key-cheat-check button")
    for name, sel in (
        ("topbar", ".st-key-fm-topbar"), ("head", ".head"), ("display", ".bezel"), ("side", ".st-key-fm-tam-side"),
        ("case key", f".st-key-cheat-row-{CASE} button"), ("field", ".st-key-cheat-value input"),
        ("change-for-me key", ".st-key-cheat-auto button"), ("check key", ".st-key-cheat-check button"),
        ("foot note", ".foot-note"), ("nameplate", ".nameplate"), ("nameplate status", ".nameplate .status"),
    ):  # fmt: skip
        out[f"cheat: {name}"] = await box_of(p.locator(sel))
    drawn, _ = await t.words()
    out["cheat: words"] = drawn.split("\n")
    await open_screen(p, base, "overview", ".st-key-nav-break button")
    out["overview: nav key to the bench"] = await box_of(p.locator(".st-key-nav-break button"))
    drawn, _ = await t.words()
    out["overview: words"] = drawn.split("\n")
    await open_screen(p, base, "break", "iframe")
    f = await bench_frame(p)
    out["bench: state"] = await f.evaluate(BENCH_STATE_JS)
    for name, sel in (
        ("iframe", "iframe"), ("picker", '[data-ctrl="a"]'), ("label on the display", ".lcd-top .tag"),
        ("verdict line", "[data-verdict]"), ("caveat", ".caveat"), ("run key", "[data-run]"),
        ("slider: disturbance size", ".fader:nth-child(3)"), ("hint", "[data-hint]"), ("views", ".views"),
    ):  # fmt: skip
        out[f"bench: {name}"] = await box_of(p.locator(sel) if name == "iframe" else f.locator(sel))
    drawn, _ = await t.words()
    out["bench: words"] = drawn.split("\n")
    print(json.dumps(out, indent=1, ensure_ascii=True), flush=True)


async def take_cheat(t: Take, base: str) -> None:
    p = t.page
    await open_screen(p, base, "tamper", ".st-key-cheat-check button")
    await p.wait_for_selector(".tam-lcd .stamp", timeout=30000)
    check_key = p.locator(".st-key-cheat-check button").first
    await t.begin()
    await t.mark("sealed")
    # about 4 s: one case on the right is picked
    await t.until(2.6)
    await t.click(p.locator(f".st-key-cheat-row-{CASE} button").first)
    await p.get_by_text(f"New value for case {CASE}").first.wait_for(timeout=20000)
    await p.wait_for_timeout(250)
    # about 5 s: 5.2 typed into the field of that case, one character at a time, then Enter
    await t.until(4.0)
    await t.click(p.locator(".st-key-cheat-value input").first, dy=0.5)
    await p.keyboard.type(TYPED, delay=380)
    await p.wait_for_timeout(450)
    await p.keyboard.press("Enter")
    await p.locator(".st-key-cheat-back button").first.wait_for(timeout=20000)
    await p.wait_for_timeout(300)
    await t.mark("typed")
    key = await check_key.bounding_box()
    rest = (REST[0], key["y"] + key["height"] * 0.5)  # in the right margin, beside the key: no words there
    await t.park(*rest)
    # about 15 s: the file check
    await t.until(13.85)
    await t.click(check_key)
    await p.wait_for_selector(".tam-lcd .stamp.is-bad", timeout=20000)
    await p.wait_for_timeout(300)
    await t.mark("rejected")
    await t.park(*rest)
    t.still_at = t.now() + 3.0  # the preview: the answer, a few seconds after it came
    # about 27 s: the sealed copy put back, shown to the end
    await t.until(25.85)
    await t.click(p.locator(".st-key-cheat-back button").first)
    await p.locator(".st-key-cheat-auto button").first.wait_for(timeout=20000)
    await p.wait_for_selector(".tam-lcd .stamp:not(.is-bad)", timeout=20000)
    await p.wait_for_timeout(300)
    await t.mark("put back: sealed")
    await t.park(*rest)
    await t.until(31.0)


async def take_bench(t: Take, base: str) -> None:
    p = t.page
    # the bench is computed once per server process: open it once in another tab before the take
    warm = await t.context.new_page()
    await open_screen(warm, base, "break", "iframe")
    await bench_frame(warm)
    await warm.close()
    await open_screen(p, base, "overview", ".st-key-nav-break button")
    await t.begin()
    await t.mark("Overview")
    await t.until(3.85)
    await t.click(p.locator(".st-key-nav-break button").first)
    f = await bench_frame(p)
    await p.wait_for_timeout(500)
    state = await f.evaluate(BENCH_STATE_JS)
    say(f"  bench: {json.dumps(state)}")
    if not state["solo"] or state["controller"] != "legacy" or state["pickers"] != 1 or state["phase"] != "idle":
        raise SystemExit("the bench is not the jury view with the legacy controller alone, before a run")
    await t.mark("bench")
    t.still_at = t.now() + 2.0  # the preview: the bench as it opens
    # the one controller (the pointer on the picker's arrow, not on its name), then two sliders' own hints
    await t.until(8.5)
    await t.point(f.locator('[data-ctrl="a"]').first, dx=0.92, dy=0.5)
    await t.until(13.0)
    await t.point(f.locator(".fader:nth-child(3) .slot").first, dx=0.5, dy=0.8)
    await p.wait_for_timeout(600)
    await t.mark("bench: hint of the disturbance slider")
    await t.until(17.5)
    await t.point(f.locator(".fader:nth-child(4) .slot").first, dx=0.5, dy=0.8)
    await p.wait_for_timeout(600)
    await t.mark("bench: hint of the noise slider")
    await t.until(22.0)
    await t.park(REST[0], 560)
    await t.mark("bench: end")
    await t.until(26.0)


def write_list(t: Take) -> Path:
    """The frames with their real durations, from the start mark to the end."""
    before = [f for f in t.frames if f[0] <= t.start]
    after = [f for f in t.frames if t.start < f[0] < t.end]
    if not before and not after:
        raise SystemExit("no frames were captured")
    shown = ([(t.start, before[-1][1])] if before else []) + after
    lines = ["ffconcat version 1.0"]
    for i, (when, name) in enumerate(shown):
        until = shown[i + 1][0] if i + 1 < len(shown) else t.end
        lines += [f"file '{name}'", f"duration {max(until - when, 0.001):.4f}"]
    lines.append(f"file '{shown[-1][1]}'")
    out = t.raw_dir / "frames.ffconcat"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return out


def to_mp4(frame_list: Path, out: Path, seconds: float) -> None:
    """H.264, 30 frames a second, no audio. Same size in and out: the scale filter only converts the colours."""
    graph = f"fps=30,scale={W}:{H}:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
    cmd = [
        "ffmpeg", "-loglevel", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(frame_list),
        "-vf", graph, "-t", f"{seconds:.3f}", "-an",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(out),
    ]  # fmt: skip
    subprocess.run(cmd, check=True, cwd=frame_list.parent)


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )  # fmt: skip
    return json.loads(out.stdout)


def stills(video: Path, times: list[float], stem: str) -> None:
    """Full-size frames of the film to look at, and one sheet of them at a third of their size."""
    folder = BUILD / "frames"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f"{stem}-*.png"):
        old.unlink()
    for i, t in enumerate(times):
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
             str(folder / f"{stem}-{i:02d}-{t:05.1f}s.png")],
            check=True,
        )  # fmt: skip
    picks = "+".join(f"eq(n\\,{round(t * 30)})" for t in times)
    cols = 3
    rows = -(-len(times) // cols)
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", str(video),
         "-vf", f"select={picks},scale=640:360,tile={cols}x{rows}", "-fps_mode", "passthrough", "-frames:v", "1",
         str(folder / f"{stem}-sheet.png")],
        check=True,
    )  # fmt: skip


def word_check(t: Take, stem: str) -> None:
    """Every word of CHECKS, with the first time it was on the screen and the line it was in."""
    lines = [f"{len(t.texts)} readings kept ({t.readings} periodic readings every {SAMPLE} s, plus the marks)"]
    for part, index in (("drawn on the screen", 2), ("screen-reader text, not drawn", 3)):
        lines.append(f"== {part}")
        for pattern in CHECKS:
            hits = [
                (when, line)
                for when, _, *texts in t.texts
                for line in texts[index - 2].split("\n")
                if re.search(pattern, line, re.IGNORECASE)
            ]
            if hits:
                first = min(h[0] for h in hits)
                sample = sorted({h[1][:110] for h in hits})[:3]
                lines.append(f"FOUND {pattern!r}: from {first:.1f} s, in: {sample}")
            else:
                lines.append(f"none  {pattern!r}")
    (BUILD / f"{stem}-wordcheck.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    for line in lines:
        say("  " + line)


async def record(a, take: Take) -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        try:
            await take.open(browser)
            if a.kind == "probe":
                await take_probe(take, a.source.rstrip("/"))
                await take.context.close()
                return
            if a.kind == "cheat":
                await take_cheat(take, a.source.rstrip("/"))
            else:
                await take_bench(take, a.source.rstrip("/"))
            await take.finish()
        finally:
            await browser.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("probe", "cheat", "bench"))
    ap.add_argument("source")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--still", help="a PNG: the raw frame nearest to the chosen moment, lossless")
    a = ap.parse_args()
    if a.kind == "probe":
        asyncio.run(record(a, Take(None)))
        return
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    raw_dir = BUILD / "raw" / out.stem
    if raw_dir.exists():
        shutil.rmtree(raw_dir)
    raw_dir.mkdir(parents=True)

    take = Take(raw_dir)
    asyncio.run(record(a, take))
    first = (raw_dir / take.frames[0][1]).read_bytes()[16:24]
    say(f"captured frames: {int.from_bytes(first[:4], 'big')}x{int.from_bytes(first[4:], 'big')} px")

    to_mp4(write_list(take), out, take.end - take.start)
    info = probe(out)
    kinds = [s["codec_type"] for s in info["streams"]]
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    seconds = float(info["format"]["duration"])
    say(f"video: {out.name} | {seconds:.1f} s | {v['width']}x{v['height']} | {v['codec_name']} {v['pix_fmt']} | "
        f"{v['r_frame_rate']} fps | {int(info['format']['size']) / 1e6:.2f} MB | audio streams: {kinds.count('audio')}")
    say(f"frames captured: {len(take.frames)} | blocked requests: {len(take.blocked)}"
        + "".join("\n  " + b for b in take.blocked[:10]))
    if a.still and take.still_at is not None:
        moment = take.start + take.still_at
        pick = [f for f in take.frames if f[0] <= moment][-1]
        shutil.copyfile(raw_dir / pick[1], Path(a.still).resolve())
        say(f"still: {Path(a.still).name} = raw frame {pick[1]} at {pick[0] - take.start:.2f} s")
    if a.kind == "cheat":
        times = [0.0, 6.0, 16.0, 21.0, 25.0, 29.0]
    else:
        bench_at = next(m for m, name in take.marks if name == "bench")
        times = [0.0, 2.5, bench_at + 1.0, (bench_at + seconds) / 2, seconds - 5.0, seconds - 0.4]
    stills(out, [round(min(x, seconds - 0.2), 2) for x in times], out.stem)
    (BUILD / f"{out.stem}-marks.json").write_text(
        json.dumps({"seconds": seconds, "marks": take.marks, "still_at": take.still_at}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    text = "\n\n".join(
        f"=== {when:6.2f} s  {name}\n{drawn}" + (f"\n--- screen-reader text, not drawn ---\n{unseen}" if unseen else "")
        for when, name, drawn, unseen in take.texts
    )
    (BUILD / f"{out.stem}-screens.txt").write_text(text, encoding="utf-8", newline="\n")
    word_check(take, out.stem)
    # the raw frames are large and are not needed once the film and the still are made
    for png in raw_dir.glob("f-*.png"):
        png.unlink()


if __name__ == "__main__":
    main()
