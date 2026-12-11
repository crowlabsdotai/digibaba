"""
Start Ava in blind-guide mode (Friedrichstraße, mock maps). Separate from the everyday assistant
(Javad/tuned/serve.py). Same endpoints on :8787, so live_tuned.py and Amin's phone page work with it.

  cd amin && venv/bin/python ../Javad/guide/serve_guide.py
  cd amin && venv/bin/python ../Javad/guide/serve_guide.py --model qwen3.5:9b
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AMIN = HERE.parent.parent / "amin"
TUNED = HERE.parent / "tuned"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="LLM for free conversation (default: the engine's PRIMARY_MODEL)")
    ap.add_argument("--stt", default="base.en")
    ap.add_argument("--stt-device", default="mps")
    ap.add_argument("--port", type=int, default=8787)
    a = ap.parse_args()

    os.chdir(AMIN)
    sys.path[:0] = [str(AMIN), str(TUNED), str(HERE)]
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

    import agent
    import tuning
    import guide_agent
    tuning.apply(agent, model=a.model)                 # model settings, no fallback model
    print("[guide]", guide_agent.install(agent, model=a.model))

    import server                                      # picks up agent.default_agent = GuideAgent
    server.MODEL = agent.PRIMARY_MODEL
    import serve as tuned_serve                        # reuse the Whisper setup from the tuned launcher
    from faster_whisper import WhisperModel
    try:
        server._whisper_model = WhisperModel(a.stt, device=a.stt_device,
                                             compute_type="float16" if a.stt_device == "mps" else "int8")
    except Exception as e:  # noqa: BLE001
        print(f"[guide] {a.stt_device} failed ({e}); using cpu")
        server._whisper_model = WhisperModel(a.stt, device="cpu", compute_type="int8")
    tuned_serve._harden_whisper(server)

    import uvicorn
    uvicorn.run(server.app, host="0.0.0.0", port=a.port)


if __name__ == "__main__":
    main()
