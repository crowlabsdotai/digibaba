"""
Start Amin's server (amin/server.py) with the tuning applied, without editing his files.

  cd amin && venv/bin/python ../Javad/tuned/serve.py --stt base.en
  cd amin && venv/bin/python ../Javad/tuned/serve.py --model qwen3.5:9b --stt small.en --no-tuning

Same endpoints as his server (:8787), so his live.py, phone page and our live_tuned.py all work with it.
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AMIN = HERE.parent.parent / "amin"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="LLM (default: the engine's PRIMARY_MODEL)")
    ap.add_argument("--stt", default="base.en", help="faster-whisper model: tiny, base.en, small.en, …")
    ap.add_argument("--stt-device", default="mps", help="mps (Apple GPU, ~2x faster) or cpu")
    ap.add_argument("--temperature", type=float, default=0.3)
    ap.add_argument("--no-tuning", action="store_true", help="his persona and settings, only change STT/model")
    ap.add_argument("--port", type=int, default=8787)
    a = ap.parse_args()

    os.chdir(AMIN)                       # his server uses relative paths (static/, fillers)
    sys.path[:0] = [str(AMIN), str(HERE)]
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

    import agent
    if a.no_tuning:
        if a.model:
            agent.PRIMARY_MODEL = a.model
            agent.default_agent = agent.ConversationAgent(model=a.model)
        print(f"[tuned] his settings, model {agent.PRIMARY_MODEL}")
    else:
        import tuning
        print("[tuned]", tuning.apply(agent, model=a.model, temperature=a.temperature))

    import server                        # picks up the tuned agent.default_agent
    server.MODEL = agent.PRIMARY_MODEL   # what /health reports
    if a.stt != "tiny":
        from faster_whisper import WhisperModel
        print(f"[tuned] loading faster-whisper {a.stt} on {a.stt_device} ...")
        try:
            server._whisper_model = WhisperModel(a.stt, device=a.stt_device,
                                                 compute_type="float16" if a.stt_device == "mps" else "int8")
        except Exception as e:  # noqa: BLE001
            print(f"[tuned] {a.stt_device} failed ({e}); using cpu")
            server._whisper_model = WhisperModel(a.stt, device="cpu", compute_type="int8")

    import uvicorn
    uvicorn.run(server.app, host="0.0.0.0", port=a.port)


if __name__ == "__main__":
    main()
