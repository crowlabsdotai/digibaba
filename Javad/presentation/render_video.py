"""Render the presentation page to an MP4 with Ava's soundtrack, no screen recording needed.

Headless Chrome opens index.html (served on :8090, PWA on :1420), we step the page
through the timeline with window.renderAt(t), screenshot every frame over the DevTools
protocol, then ffmpeg joins the frames with demo.wav. Picture and voice are frame-exact.

    python3 -m http.server 8090 &          # in this folder
    trunk serve                            # in the PWA folder (port 1420)
    ../../amin/venv/bin/python render_video.py            # -> ava_demo.mp4

Options: --fps 15 --size 1920x1080 --url http://localhost:8090/ --out ava_demo.mp4
Needs: Google Chrome, ffmpeg, the `websockets` package (in amin/venv).
"""
import argparse, asyncio, base64, json, shutil, subprocess, tempfile, time, urllib.request, wave
from pathlib import Path

import websockets

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9333


def wav_seconds(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


async def render(url, w, h, fps, total, frames_dir):
    for _ in range(50):
        try:
            targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list"))
            page = next(t for t in targets if t["type"] == "page")
            break
        except Exception:
            time.sleep(0.2)
    async with websockets.connect(page["webSocketDebuggerUrl"], max_size=None) as ws:
        n = 0

        async def cmd(method, **params):
            nonlocal n
            n += 1
            await ws.send(json.dumps({"id": n, "method": method, "params": params}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get("id") == n:
                    return msg.get("result", {})

        await cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        await cmd("Page.navigate", url=url)
        await asyncio.sleep(5)  # page + PWA iframe (wasm) load
        count = int(total * fps)
        for i in range(count):
            await cmd("Runtime.evaluate", expression=f"renderAt({i / fps:.4f})")
            shot = await cmd("Page.captureScreenshot", format="jpeg", quality=92)
            (frames_dir / f"{i:05d}.jpg").write_bytes(base64.b64decode(shot["data"]))
            if i % (fps * 10) == 0:
                print(f"  frame {i}/{count}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8090/")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--audio", default=str(HERE / "demo.wav"))
    ap.add_argument("--tail", type=float, default=1.5, help="seconds held after the last line")
    ap.add_argument("--out", default=str(HERE / "ava_demo.mp4"))
    a = ap.parse_args()
    w, h = map(int, a.size.split("x"))
    total = wav_seconds(a.audio) + a.tail
    tmp = Path(tempfile.mkdtemp(prefix="ava_render_"))
    frames = tmp / "frames"
    frames.mkdir()
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}",
                               f"--user-data-dir={tmp / 'profile'}", "--hide-scrollbars",
                               "--autoplay-policy=no-user-gesture-required", f"--window-size={w},{h}",
                               "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        print(f"rendering {total:.1f}s at {a.fps} fps ({w}x{h})")
        asyncio.run(render(a.url, w, h, a.fps, total, frames))
    finally:
        chrome.terminate()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(frames / "%05d.jpg"),
                    "-i", a.audio, "-af", f"apad=pad_dur={a.tail}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", a.out],
                   check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
