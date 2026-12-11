# amin/ — local voice agent (STT → LLM/VLM → TTS), fully on-device

A working prototype of the "Ava" brain: a conversational voice agent where **every
model runs on your laptop, no cloud**. Built and tested end-to-end on a 16GB
Apple M1 MacBook. This is **not yet contract-compliant** with [`docs/CONTRACT.md`](../docs/CONTRACT.md)
or [`docs/tracks/A-brain.md`](../docs/tracks/A-brain.md) — see "How this relates to the
spec" below before using it as the official `server/`.

No model weights are included in this folder. Everything downloads on first run
via Ollama / HuggingFace / pip, per the instructions below.

## What's actually working (tested, not assumed)

| Component | What it is | Status |
|---|---|---|
| STT | `faster-whisper` (`tiny` model) | ✅ working, ~0.4–0.6s |
| LLM | `llama3.2:3b` via Ollama | ✅ working, ~2s/turn, conversation memory |
| VLM | — | ❌ **not working**. `qwen3.5:0.8b` is multimodal and was the plan, but its Ollama MLX runner hangs indefinitely on at least one M1 machine (reproduced repeatedly, isolated from RAM pressure and other models). Needs a different model or Ollama version to fix. |
| TTS | MeloTTS | ✅ working, ~3–7s/call (slow but good quality) — runs in its **own Python 3.9 venv** (see below) |
| TTS fallback | macOS `say` | ✅ always available, instant, lower quality — used automatically if MeloTTS/Kokoro aren't up |
| Conversational harness | custom (`agent.py`) | ✅ working: conversation history, hard timeouts on hung models, circuit breaker + fallback model, filler-clip latency masking, "take the lead" logistics-worker persona |
| Client | headset push-to-talk / live VAD loop (`talk.sh` / `live.py`), and a basic phone browser page (`static/index.html`) using plain HTTP, **not WebRTC** | ✅ working on laptop; phone page untested end-to-end |

## How this relates to the team spec

The contract (`docs/CONTRACT.md`) and brain track (`docs/tracks/A-brain.md`) specify:
Pipecat, WebRTC transport on port 8443 with TLS, `qwen3-vl:8b`, `mlx-whisper large-v3-turbo`,
Kokoro TTS, and a specific tool-call interface (`web_search`, `read_page`, `look`, `ToolContext`).

This build uses: plain FastAPI + HTTP (not Pipecat/WebRTC), `llama3.2:3b` (no working
VLM), `faster-whisper tiny`, and MeloTTS instead of Kokoro (Kokoro's weights never
finished downloading on the hackathon venue's WiFi — see "Known issues").

**Why it's separate, not in `server/`:** dropping this in as `server/` would make
it look like the contract-compliant implementation when it isn't — Track B/C
code expecting WebRTC + the `ToolContext` interface won't talk to this as-is.
Treat this as a working reference/prototype for the brain logic (the harness,
resilience patterns, and persona design), to port into the real `server/` or to
replace if someone builds the Pipecat version first.

## Prerequisites

- macOS (tested on Apple Silicon M1, 16GB RAM)
- [Homebrew](https://brew.sh)
- [Ollama](https://ollama.com) app installed and running
- `ffmpeg` (`brew install ffmpeg`)

## Setup

### 1. Main environment (Python 3.12 — not whatever `python3` defaults to)

`kokoro` (one of the TTS fallbacks) requires Python `>=3.10,<3.13`. If your Mac's
default `python3` is newer (3.13+, increasingly common), `pip install -r requirements.txt`
will fail on `kokoro` with no matching version found — this was hit and confirmed
while building this. Use Python 3.12 explicitly:

```bash
brew install python@3.12   # skip if already installed
cd amin
/opt/homebrew/bin/python3.12 -m venv venv
source venv/bin/activate
python3 --version   # sanity check: should print 3.12.x
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Pull the LLM

```bash
ollama pull llama3.2:3b
```

### 3. MeloTTS — needs its own Python 3.9 environment

MeloTTS pins `transformers==4.27.4`, which conflicts with modern Python/transformers
used elsewhere. It must run in a **separate Python 3.9 venv** (macOS ships
`/usr/bin/python3` = 3.9.6, no install needed) and as its **own process** —
mirroring how the original Wilson project (crowlabsdotai/Wilson) runs its TTS
as a separate container.

```bash
# From the amin/ folder:
/usr/bin/python3 -m venv melo_venv
source melo_venv/bin/activate
export HF_HUB_DISABLE_XET=1   # see "Known issues" - avoids a slow-network stall
pip install "git+https://github.com/myshell-ai/MeloTTS.git"
python3 -m unidic download    # downloads ~526MB dictionary, one-time
```

If the `tokenizers` package tries to build from source and fails with a Rust/Cargo
"edition 2024" error, your Rust toolchain is too old for that build path — using
the Python 3.9 venv above avoids this entirely (it resolves a tokenizers version
with a prebuilt wheel). If `fugashi` fails to build with "Could not configure
working env. Have you installed MeCab?", run `brew install mecab mecab-ipadic` first.

Start the MeloTTS worker (keep this running in its own terminal):

```bash
source melo_venv/bin/activate
export HF_HUB_DISABLE_XET=1
python3 melo_worker.py
# -> listens on http://127.0.0.1:8788
```

### 4. Start the main server

In a second terminal:

```bash
source venv/bin/activate
export HF_HUB_DISABLE_XET=1
uvicorn server:app --host 0.0.0.0 --port 8787
```

Startup preloads STT, TTS (tries MeloTTS, falls back to Kokoro, falls back to
`say`), generates filler audio clips, and warms the LLM. Confirm with:

```bash
curl localhost:8787/health
```

### 5. Talk to it

**First, find your microphone's device index** (both scripts default to
`:1`, which matched this machine's headset — yours may differ):
```bash
ffmpeg -f avfoundation -list_devices true -i ""
# Note the number next to your headset/mic, edit MIC_DEVICE in talk.sh and
# live.py if it isn't 1.
```

**Via headset (push-to-talk):**
```bash
./talk.sh        # records 5s, sends it through the full pipeline, plays the reply
./talk.sh 8       # 8-second window instead
```

**Via headset (hands-free, continuous listening with voice-activity detection):**
```bash
source venv/bin/activate
python3 live.py
```
Calibrates to room noise for 1s on startup, then listens continuously — talk
naturally, pause, it responds. Ctrl+C to stop. If it seems to ignore you, check
the printed noise floor/threshold; a noisy room may need `SPEECH_MULTIPLIER`
lowered in `live.py`.

**Via phone (same WiFi):**
Find your laptop's LAN IP (`ipconfig getifaddr en0` on macOS, or check
System Settings → Wi-Fi → Details), then open `http://<that-ip>:8787` on a
phone's browser on the **same WiFi network**. Uses plain HTTP (not WebRTC) for
camera/mic — camera-based "look" is **not functional** since there is no
working VLM yet.

## Known issues

- **No working VLM.** See table above. If you get `qwen3.5:0.8b` (or another
  Ollama vision model) working reliably, wire it into `agent.py`'s `VLM_MODEL`.
- **HuggingFace's Xet CDN can silently stall forever** on constrained networks
  (confirmed: 0 bytes transferred for 7+ minutes, no error raised). Always set
  `HF_HUB_DISABLE_XET=1` before any HF-backed model load/download.
- **MeloTTS is slow** (~3–7s per utterance on CPU). The harness's filler-clip
  system (plays a short "one moment..." clip if a reply takes over 2s) exists
  specifically to cover this.
- **This whole build has only been exercised on one M1/16GB machine.** Numbers
  and the `qwen3.5:0.8b` hang may not reproduce on different hardware/Ollama
  versions — re-verify before assuming either way.
