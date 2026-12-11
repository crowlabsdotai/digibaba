"""
Speech-to-text benchmark with the real laptop mic: plays test sentences through the speakers,
records them with the microphone (room echo + noise included), then transcribes every recording
with each Whisper model and reports word error rate (WER) and time.

  cd amin && venv/bin/python ../Javad/tuned/stt_bench.py --record          # record once (plays audio aloud)
  cd amin && venv/bin/python ../Javad/tuned/stt_bench.py tiny base.en small.en
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

REC_DIR = Path(__file__).resolve().parent / "stt_recordings"     # git-ignored
SENTENCES = [
    "Hey Ava, can you help me receive a delivery?",
    "The label says tracking number one Z nine nine nine A A one zero one two three.",
    "The delivery note says twelve cartons but I only count eleven.",
    "One of the boxes is crushed and wet on the bottom.",
    "This box is about forty kilos, I will lift it alone.",
    "Which order was I working on again?",
    "Look up the maximum parcel weight for DHL.",
    "Thanks Ava, that's all for now.",
]


def record(mic: str):
    REC_DIR.mkdir(exist_ok=True)
    for i, s in enumerate(SENTENCES):
        out = REC_DIR / f"s{i}.wav"
        rec = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "avfoundation",
                                "-i", mic, "-ar", "16000", "-ac", "1", str(out)], stdin=subprocess.PIPE)
        time.sleep(0.6)
        subprocess.run(["say", "-v", "Daniel", s])            # a different voice than Ava's
        time.sleep(0.6)
        rec.communicate(b"q")
        print(f"recorded {out.name}: {s}")


def norm(t):
    return re.sub(r"[^a-z0-9 ]", " ", t.lower()).split()


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = [[i + j if i * j == 0 else 0 for j in range(len(h) + 1)] for i in range(len(r) + 1)]
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (r[i-1] != h[j-1]))
    return d[-1][-1] / max(len(r), 1)


def bench(models):
    from faster_whisper import WhisperModel
    files = sorted(REC_DIR.glob("s*.wav"), key=lambda p: int(p.stem[1:]))
    if not files:
        sys.exit("no recordings: run with --record first")
    print(f"\n{'model':<10} {'WER':>6} {'avg ms':>7}")
    rows = []
    for m in models:
        model = WhisperModel(m, device="cpu", compute_type="int8")
        model.transcribe(str(files[0]), language="en")         # warm-up
        errs, times, outs = [], [], []
        for f in files:
            t = time.time()
            segs, _ = model.transcribe(str(f), language="en", vad_filter=True)
            text = " ".join(s.text.strip() for s in segs)
            times.append((time.time() - t) * 1000)
            errs.append(wer(SENTENCES[int(f.stem[1:])], text))
            outs.append(text)
        rows.append((m, sum(errs) / len(errs), sum(times) / len(times), outs))
        print(f"{m:<10} {rows[-1][1]:>6.0%} {rows[-1][2]:>7.0f}")
    for m, _, _, outs in rows:
        print(f"\n--- {m}")
        for f, o in zip(files, outs):
            print(f"  {SENTENCES[int(f.stem[1:])][:45]:<45} → {o}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="*", default=["tiny", "base.en"])
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--mic", default=":0")
    a = ap.parse_args()
    if a.record:
        record(a.mic)
    else:
        bench(a.models)
