"""Record a page of a headless browser to an MP4 for the video fallback.

What is recorded: only the page itself. The frames come from the screencast of
headless Chromium (DevTools protocol, through Playwright) as lossless PNG, each
with the time it arrived, so the timing in the film is the real timing. The
desktop, other windows and notifications cannot get into the picture.

The page fills the whole picture, 1920 x 1080, point for point: nothing is
scaled. Two things are added and are not part of the page: a pointer, drawn
into the page by this script so that the clicks are visible (a screencast
carries no system cursor), and a small plate in the empty left margin with the
label of live runs, laid over the picture by ffmpeg. No audio. Only file: and
localhost addresses are allowed; any other request is blocked and counted.

Usage (a Python with Playwright, e.g. C:\\Projects\\fm-tools\\venv):
  python record_video.py demo <Open-offline-demo.html> <out.mp4> [--screens 3|4]
  python record_video.py dashboard <http://localhost:8501> <out.mp4> [--tamper-only]

Also written next to this script, under build/video/: the raw frames, the time
marks, a text file with what each screen said, and still frames to look at.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.async_api import async_playwright

W, H = 1920, 1080
# the label of live runs, one part on a line; the plate sits in the left margin
LABEL = ("dev split", "illustrative", "not evidence")
PLATE_X, PLATE_GAP = 28, 28
HERE = Path(__file__).resolve().parent
FONT = HERE.parent / "slides" / "fonts" / "MartianMonoSemiCond-Medium.ttf"
BUILD = HERE / "build" / "video"
ALLOWED = ("file:", "data:", "blob:", "about:", "http://localhost:", "ws://localhost:")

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


def say(text: str) -> None:
    print(text.encode("ascii", "replace").decode("ascii"), flush=True)


async def make_plate(browser, out: Path) -> None:
    """The label of live runs as a small plate with a clear background around it."""
    font = base64.b64encode(FONT.read_bytes()).decode("ascii")
    lines = "".join(f"<div>{part}</div>" for part in LABEL)
    page = await browser.new_page(viewport={"width": 400, "height": 200}, device_scale_factor=1)
    await page.set_content(
        '<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
        f'@font-face {{ font-family: "MM"; src: url("data:font/ttf;base64,{font}") format("truetype"); }}'
        "html, body { margin: 0; background: transparent; }"
        "#plate { display: inline-block; background: #E6E6E2; border: 1px solid #A3A4A0; border-radius: 5px;"
        ' padding: 9px 14px 10px 14px; color: #1C1D20; font: 14px/20px "MM", Consolas, monospace; word-spacing: -0.28em; }'
        f'</style></head><body><div id="plate">{lines}</div></body></html>'
    )
    await page.evaluate("document.fonts.ready")
    await page.locator("#plate").screenshot(path=str(out), omit_background=True)
    await page.close()


class Take:
    """One recording: a page, its screencast frames, a drawn pointer, time marks."""

    def __init__(self, raw_dir: Path) -> None:
        self.raw_dir = raw_dir
        self.blocked: list[str] = []
        self.frames: list[tuple[float, str]] = []
        self.marks: list[tuple[float, str]] = []
        self.texts: list[tuple[str, str]] = []
        self.start = 0.0
        self.end = 0.0
        self.pos = (W - 270, H - 150)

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

    async def begin(self) -> None:
        """The picture is ready: start the screencast; what came before is not kept."""
        await self.cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})
        await self.page.evaluate(POINTER_JS, list(self.pos))
        await self.page.wait_for_timeout(900)
        self.start = time.time()

    async def mark(self, name: str) -> None:
        self.marks.append((time.time() - self.start, name))
        self.texts.append((name, await self.page.inner_text("body")))
        say(f"  {time.time() - self.start:6.1f} s  {name}")

    async def hold(self, seconds: float) -> None:
        await self.page.wait_for_timeout(int(seconds * 1000))

    async def click(self, selector: str) -> None:
        box = await self.page.locator(selector).first.bounding_box()
        x, y = box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.66
        await self.page.evaluate("([x, y]) => window.fmRecMove(x, y)", [x, y])
        await self.page.wait_for_timeout(800)
        await self.page.mouse.move(x, y)
        await self.page.wait_for_timeout(350)
        await self.page.evaluate("window.fmRecClick()")
        await self.page.mouse.click(x, y)
        self.pos = (x, y)

    async def park(self, x: float, y: float) -> None:
        """Move the pointer off the part of the screen that is being read."""
        await self.page.evaluate("([x, y]) => window.fmRecMove(x, y)", [x, y])
        await self.page.mouse.move(x, y)
        await self.page.wait_for_timeout(850)
        self.pos = (x, y)

    async def finish(self) -> None:
        self.end = time.time()
        await self.cdp.send("Page.stopScreencast")
        await self.page.wait_for_timeout(200)
        await self.context.close()


async def take_demo(t: Take, page_file: Path, screens: int) -> None:
    p = t.page
    await p.goto(page_file.as_uri())
    await p.wait_for_selector('button[data-show="step"]')
    await p.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
    await p.wait_for_timeout(600)
    await t.begin()
    await t.mark("Reference step")
    await t.hold(15)
    await t.click('button[data-show="disturbance"]')
    await p.wait_for_selector("#disturbance:not([hidden])")
    await t.mark("Temporary disturbance")
    await t.hold(13)
    await t.click('button[data-show="integrity"]')
    await p.wait_for_selector("#integrity:not([hidden])")
    await t.mark("Artifact integrity")
    await t.hold(20)
    if screens == 4:
        await t.click('button[data-show="replay"]')
        await p.wait_for_selector("#replay:not([hidden])")
        await t.mark("Same-host replay")
        await t.hold(12)
    await t.hold(1)


async def take_dashboard(t: Take, base: str, tamper_only: bool) -> None:
    p = t.page
    first = "tamper" if tamper_only else "overview"
    await p.goto(f"{base}/?screen={first}&theme=light", wait_until="networkidle")
    await p.wait_for_selector(".st-key-fm-topbar", timeout=60000)
    ready = ".st-key-tamper-go button" if tamper_only else ".st-key-cta-break button"
    await p.wait_for_selector(ready, timeout=60000)
    await p.wait_for_timeout(1500)
    await t.begin()
    if not tamper_only:
        await t.mark("Overview")
        await t.hold(15)
        await t.click(".st-key-nav-tamper button")
        await p.wait_for_selector(".st-key-tamper-go button", timeout=30000)
        await p.wait_for_timeout(400)
    await t.mark("Tamper check: sealed")
    await t.hold(10)
    await t.click(".st-key-tamper-go button")
    await p.wait_for_selector(".st-key-tamper-reset button", timeout=30000)
    await p.wait_for_timeout(400)
    await t.mark("Tamper check: altered copy")
    reset = await p.locator(".st-key-tamper-reset button").first.bounding_box()
    await t.park(reset["x"] + reset["width"] * 0.5, reset["y"] + reset["height"] + 150)
    await t.hold(16)
    await t.click(".st-key-tamper-reset button")
    await p.wait_for_selector(".st-key-tamper-go button", timeout=30000)
    await p.wait_for_timeout(400)
    await t.mark("Tamper check: reset")
    await t.hold(4)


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


def to_mp4(frame_list: Path, plate: Path, out: Path, seconds: float) -> None:
    """Lay the label plate over the left margin and encode H.264, 30 frames a second, no audio."""
    graph = (
        "[0:v]fps=30,format=rgba[v];[1:v]format=rgba[p];"
        f"[v][p]overlay=x={PLATE_X}:y=main_h-overlay_h-{PLATE_GAP}:format=rgb,"
        f"scale={W}:{H}:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[o]"
    )
    cmd = [
        "ffmpeg", "-loglevel", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(frame_list),
        "-loop", "1", "-framerate", "30", "-i", str(plate),
        "-filter_complex", graph, "-map", "[o]", "-t", f"{seconds:.3f}", "-an",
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
    """Full-size frames to look at: the first, one after each mark, the last."""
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


async def record(a, take: Take, plate: Path) -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        try:
            await make_plate(browser, plate)
            await take.open(browser)
            if a.kind == "demo":
                await take_demo(take, Path(a.source).resolve(), a.screens)
            else:
                await take_dashboard(take, a.source.rstrip("/"), a.tamper_only)
            await take.finish()
        finally:
            await browser.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("demo", "dashboard"))
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--screens", type=int, choices=(3, 4), default=3)
    ap.add_argument("--tamper-only", action="store_true")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    raw_dir = BUILD / "raw" / out.stem
    if raw_dir.exists():
        shutil.rmtree(raw_dir)
    raw_dir.mkdir(parents=True)
    plate = BUILD / "label-plate.png"

    take = Take(raw_dir)
    asyncio.run(record(a, take, plate))
    first = (raw_dir / take.frames[0][1]).read_bytes()[16:24]
    say(f"captured frames: {int.from_bytes(first[:4], 'big')}x{int.from_bytes(first[4:], 'big')} px")

    to_mp4(write_list(take), plate, out, take.end - take.start)
    info = probe(out)
    kinds = [s["codec_type"] for s in info["streams"]]
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    seconds = float(info["format"]["duration"])
    say(f"video: {out.name} | {seconds:.1f} s | {v['width']}x{v['height']} | {v['codec_name']} {v['pix_fmt']} | "
        f"{v['r_frame_rate']} fps | {int(info['format']['size']) / 1e6:.2f} MB | audio streams: {kinds.count('audio')}")
    say(f"frames captured: {len(take.frames)} | blocked requests: {len(take.blocked)}"
        + "".join("\n  " + b for b in take.blocked[:10]))
    marks = [m for m, _ in take.marks]
    stills(out, [0.0] + [m + 2.5 for m in marks] + [max(seconds - 0.4, 0)], out.stem)
    (BUILD / f"{out.stem}-marks.json").write_text(
        json.dumps({"seconds": seconds, "marks": take.marks}, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    text = "\n\n".join(f"=== {name}\n{body}" for name, body in take.texts)
    (BUILD / f"{out.stem}-screens.txt").write_text(text, encoding="utf-8", newline="\n")
    # the raw frames are large and are not needed once the film is made
    for png in raw_dir.glob("f-*.png"):
        png.unlink()


if __name__ == "__main__":
    main()
