"""
Hands-free voice loop: Amin's amin/live.py with three fixes, applied from the outside.

  1. No self-hearing: after Ava speaks, the mic backlog recorded during her reply is thrown away.
     (Before, the loop processed it afterwards, so it heard her own voice and sent "..." to the LLM.)
  2. Empty or noise transcripts are dropped: no LLM call, no reply.
  3. The "one moment" filler no longer blocks: it's cut off as soon as the real reply is ready.

  cd amin && venv/bin/python ../Javad/tuned/live_tuned.py              # MacBook mic
  cd amin && venv/bin/python ../Javad/tuned/live_tuned.py --mic TOZO   # mic by (part of) its name
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import io

AMIN = Path(__file__).resolve().parent.parent.parent / "amin"
sys.path.insert(0, str(AMIN))
os.chdir(AMIN)
import live  # noqa: E402

_proc = None


def find_mic(name_part: str) -> str:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "avfoundation", "-list_devices", "true", "-i", ""],
                         capture_output=True, text=True).stderr
    audio = out.split("audio devices")[-1]
    for idx, name in re.findall(r"\[(\d+)\] (.+)", audio):
        if name_part.lower() in name.lower():
            print(f"[live+] mic: [{idx}] {name.strip()}")
            return f":{idx}"
    sys.exit(f"no microphone matching '{name_part}'. Available:\n{audio}")


def _start_mic_stream():
    global _proc
    _proc = _orig_start()
    return _proc


def _drain_mic():
    """Throw away audio that piled up in the pipe while Ava was talking."""
    if _proc is None:
        return
    fd = _proc.stdout.fileno()
    os.set_blocking(fd, False)
    dropped = 0
    try:
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            dropped += len(chunk)
    except BlockingIOError:
        pass
    finally:
        os.set_blocking(fd, True)
    if dropped:
        print(f"  (dropped {dropped / (2 * live.SAMPLE_RATE):.1f}s of mic audio recorded while Ava spoke)")


def send_utterance(pcm_int16: np.ndarray):
    buf = io.BytesIO()
    sf.write(buf, pcm_int16.astype(np.float32) / 32768.0, live.SAMPLE_RATE, format="WAV")
    t0 = time.time()
    stt_body, _ = live._post_file("/stt", "audio", "utt.wav", "audio/wav", buf.getvalue())
    heard = json.loads(stt_body).get("text", "").strip()
    t_stt = time.time() - t0
    if not re.search(r"[A-Za-z]{2,}", heard):
        print(f"  (no words recognised, ignored; stt {t_stt*1000:.0f} ms)")
        return
    print(f"  you said: {heard}")

    result = {}

    def worker():
        try:
            t1 = time.time()
            body, _ = live._post_form("/chat", {"message": heard})
            result["reply"] = json.loads(body).get("text", "")
            result["t_llm"] = time.time() - t1
            t2 = time.time()
            result["audio"], _ = live._post_form("/tts", {"text": result["reply"]})
            result["t_tts"] = time.time() - t2
        except Exception as e:  # noqa: BLE001
            result["error"] = str(e)

    th = threading.Thread(target=worker)
    th.start()
    th.join(timeout=live.FILLER_MIN_WAIT_S)
    filler = None
    if th.is_alive():
        import glob, random
        clips = glob.glob(os.path.join(live.FILLER_DIR, "*.wav"))
        if clips:
            filler = subprocess.Popen(["afplay", random.choice(clips)])
        th.join()
    if filler and filler.poll() is None:
        filler.wait(timeout=3)           # let a started filler finish its few words, don't stack audio
    if "error" in result:
        print(f"  agent:    [error: {result['error']}]")
        return
    total = time.time() - t0
    print(f"  agent:    {result['reply']}")
    print(f"  timing:   stt {t_stt*1000:.0f} · llm {result['t_llm']*1000:.0f} · tts {result['t_tts']*1000:.0f}"
          f" · total {total*1000:.0f} ms")
    out = "/tmp/live_reply.wav"
    with open(out, "wb") as f:
        f.write(result["audio"])
    subprocess.run(["afplay", out])
    _drain_mic()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mic", default="MacBook Pro Microphone", help="part of the microphone's name")
    a = ap.parse_args()
    live.MIC_DEVICE = find_mic(a.mic)
    live.send_utterance = send_utterance
    live.main()


_orig_start = live.start_mic_stream
live.start_mic_stream = _start_mic_stream

if __name__ == "__main__":
    main()
