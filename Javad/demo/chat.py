# /// script
# requires-python = ">=3.10"
# dependencies = ["ollama>=0.4"]
# ///
"""
Talk to Ava from the terminal: Amin's engine (amin/agent.py), his persona and his model.
Type a message and Ava answers in text and out loud (macOS `say`).

  uv run Javad/demo/chat.py                     # default: his model (llama3.2:3b)
  uv run Javad/demo/chat.py --model qwen3.5:9b  # try another local model
  uv run Javad/demo/chat.py --mute              # text only

Commands while chatting:
  /reset        forget the conversation
  /down         toggle "looking down at an item" phone context
  /where        toggle a fake GPS location (Berlin warehouse)
  /voice NAME   change the macOS voice (list them: say -v '?')
  /quit         exit
"""
import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load_engine(engine_dir: Path):
    spec = importlib.util.spec_from_file_location("ava_engine_agent", engine_dir / "agent.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(engine_dir))
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine-dir", default=str(REPO / "amin"))
    ap.add_argument("--model")
    ap.add_argument("--voice", default="Samantha")
    ap.add_argument("--mute", action="store_true")
    a = ap.parse_args()

    eng = load_engine(Path(a.engine_dir))
    agent = eng.ConversationAgent(model=a.model or eng.PRIMARY_MODEL)
    ctx = {"looking_down": False, "gps": False}
    voice = a.voice
    speaker = None

    print(f"Ava (engine: amin/agent.py, model: {agent.model}). Type /quit to exit.")
    print("Loading the model… (first answer can take a while)\n")
    while True:
        try:
            text = input("you › ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text == "/reset":
            agent.reset(); print("  (conversation cleared)"); continue
        if text == "/down":
            ctx["looking_down"] = not ctx["looking_down"]; print(f"  (looking down: {ctx['looking_down']})"); continue
        if text == "/where":
            ctx["gps"] = not ctx["gps"]; print(f"  (GPS: {'Berlin warehouse' if ctx['gps'] else 'off'})"); continue
        if text.startswith("/voice"):
            voice = text.split(maxsplit=1)[1] if " " in text else voice; print(f"  (voice: {voice})"); continue

        c = {}
        if ctx["looking_down"]:
            c["looking_down"] = True
        if ctx["gps"]:
            c.update(lat=52.4870, lon=13.4560, heading=90)
        if speaker and speaker.poll() is None:
            speaker.terminate()             # interrupt Ava if she's still talking
        r = agent.say(text, context=c or None)
        tag = f"{r['ms']} ms" + (f", FALLBACK {r['model_used']}" if r.get("degraded") else "")
        print(f"ava › {r['reply']}   [{tag}]\n")
        if not a.mute:
            speaker = subprocess.Popen(["say", "-v", voice, r["reply"]])


if __name__ == "__main__":
    main()
