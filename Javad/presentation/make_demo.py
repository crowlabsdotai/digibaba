"""
Builds the demo soundtrack + timeline for the presentation video.

The person's lines come from a scenario file. Ava's replies are produced live by the voice
engine (amin/agent.py, qwen3.5:0.8b via Ollama, route seeded from amin/seed_route.py) and
spoken in Ava's real voice: the engine's MeloTTS worker on :8788. Nothing Ava says is scripted.

  # terminal 1: Ava's voice
  cd amin && melo_venv/bin/python melo_worker.py
  # terminal 2
  cd amin && venv/bin/python ../Javad/presentation/make_demo.py ../Javad/presentation/scenario_driver.txt
  → Javad/presentation/demo.wav + timeline.js, then render_video.py → ava_demo.mp4

Scenario file: one turn per line, "Driver: …" (any name; it becomes the caption label).
An "Ava: …" line right after a turn overrides the engine's reply. Lines starting with # are skipped.
Options: --ava-voice Samantha   use a macOS voice instead of MeloTTS (pipeline test only)
"""
import argparse
import json
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "amin"))

PERSON_VOICE, SR = "Daniel", 22050
MELO_URL = "http://127.0.0.1:8788/tts"
THINK_S, GAP_S = 0.8, 0.4        # pause while Ava "thinks" (STT → LLM → TTS), pause between turns


def to_mono(path):
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-ar", str(SR), "-ac", "1", wav], check=True)
    a, _ = sf.read(wav)
    return a


def say_tts(text, voice, rate=195):
    aiff = tempfile.mktemp(suffix=".aiff")
    subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", aiff, text], check=True)
    return to_mono(aiff)


def melo_tts(text):
    data = urllib.parse.urlencode({"text": text}).encode()
    with urllib.request.urlopen(urllib.request.Request(MELO_URL, data=data), timeout=120) as r:
        raw = r.read()
    p = tempfile.mktemp(suffix=".wav")
    Path(p).write_bytes(raw)
    a = to_mono(p)
    nz = np.flatnonzero(np.abs(a) > 0.01)            # trim silence so turns don't drift apart
    return a[max(0, nz[0] - 800): nz[-1] + 1600] if len(nz) else a


VOICES = {"driver": "Daniel", "picker": "Reed", "lena": "Karen"}   # person voices (macOS); Ava = MeloTTS
SCENE_GAP_S = 1.2


def load_scenario(path):
    """Lines: '## Scene title | agent=driver|warehouse|guide' starts a scene; 'Name: text' is a turn;
    'Ava: text' right after a turn overrides the reply, or on its own is Ava speaking unprompted."""
    items = []
    for raw in Path(path).read_text().splitlines():
        raw = raw.strip()
        if raw.startswith("##"):
            title, _, opts = raw[2:].partition("|")
            items.append(("scene", title.strip(), opts.strip().removeprefix("agent=").strip() or "driver"))
        elif raw and not raw.startswith("#") and ":" in raw:
            who, text = raw.split(":", 1)
            items.append(("turn", who.strip(), text.strip()))
    return items


def make_agents(model):
    import agent
    import seed_route
    sys.path[:0] = [str(ROOT / "Javad" / "tuned"), str(ROOT / "Javad" / "warehouse"), str(ROOT / "Javad" / "guide")]
    if model:
        agent.PRIMARY_MODEL = model
    driver = agent.default_agent
    driver.model = model or driver.model
    driver.reset()
    driver.seed_route(seed_route.ORDERS)              # fresh order book every run
    agents = {"driver": driver}

    def lazy(name):
        if name not in agents:
            if name == "warehouse":
                import warehouse_agent
                warehouse_agent.install(agent, model)
                agents[name] = agent.WarehouseAgent(model)
            elif name == "guide":
                import guide_agent
                guide_agent.install(agent, model)
                agents[name] = agent.GuideAgent(model)
        return agents[name]
    return lazy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", nargs="?", default=str(HERE / "scenario_driver.txt"))
    ap.add_argument("--ava-voice", default="melo", help="melo (Ava's real voice) or a macOS voice name")
    ap.add_argument("--model", default=None, help="override the engine's model (default: qwen3.5:0.8b)")
    a = ap.parse_args()
    items = load_scenario(a.scenario)
    get_agent = make_agents(a.model)

    plan, cur = [], "driver"                           # plan: ("scene", title) | ("turn", who, line, reply, ms)
    for i, it in enumerate(items):
        if it[0] == "scene":
            cur = it[2]
            plan.append(("scene", it[1]))
            print(f"\n== {it[1]} ({cur})")
            continue
        _, who, text = it
        prev_is_person = i > 0 and items[i - 1][0] == "turn" and items[i - 1][1].lower() != "ava"
        if who.lower() == "ava":
            if not prev_is_person:                     # Ava speaking unprompted (e.g. closing line)
                plan.append(("turn", None, None, text, None))
            continue
        nxt = items[i + 1] if i + 1 < len(items) else None
        if nxt and nxt[0] == "turn" and nxt[1].lower() == "ava":
            reply, ms = nxt[2], None
        else:
            r = get_agent(cur).say(text)
            reply, ms = r["reply"], r.get("ms")
        plan.append(("turn", who, text, reply, ms))
        print(f"{who:>8}: {text}\n     Ava: {reply}   [{ms} ms]")

    ava_tts = melo_tts if a.ava_voice == "melo" else (lambda t: say_tts(t, a.ava_voice))
    track, timeline, t = [np.zeros(int(SR * 0.8))], [], 0.8
    for p in plan:
        if p[0] == "scene":
            if t > 1:
                track.append(np.zeros(int(SR * SCENE_GAP_S)))
                t += SCENE_GAP_S
            timeline.append({"who": "scene", "text": p[1], "start": round(t, 2), "end": round(t, 2)})
            continue
        _, who, line, reply, _ = p
        parts = ([("worker", line)] if line else []) + [("ava", reply)]
        for kind, text in parts:
            if kind == "ava" and line:
                timeline.append({"who": "think", "start": round(t, 2), "end": round(t + THINK_S, 2)})
                track.append(np.zeros(int(SR * THINK_S)))
                t += THINK_S
            audio = ava_tts(text) if kind == "ava" else say_tts(text, VOICES.get(who.lower(), "Daniel"))
            timeline.append({"who": kind, "label": "Ava" if kind == "ava" else who, "text": text,
                             "start": round(t, 2), "end": round(t + len(audio) / SR, 2)})
            track += [audio, np.zeros(int(SR * GAP_S))]
            t += len(audio) / SR + GAP_S
    out = np.concatenate(track)
    sf.write(HERE / "demo.wav", out / max(1e-9, np.abs(out).max()) * 0.9, SR)
    (HERE / "timeline.js").write_text("const TIMELINE = " + json.dumps(timeline, indent=1, ensure_ascii=False) + ";\n")
    lines = []
    for p in plan:
        if p[0] == "scene":
            lines.append(f"\n### {p[1]}\n")
        else:
            _, who, line, reply, ms = p
            if line:
                lines.append(f"**{who}:** {line}  ")
            lines.append(f"**Ava:** {reply}" + (f"  _({ms} ms)_" if ms is not None else "") + "\n")
    (HERE / "transcript.md").write_text("\n".join(lines))
    print(f"\ndemo.wav: {t:.1f} s, {len(timeline)} timeline entries · transcript.md written")


if __name__ == "__main__":
    main()
