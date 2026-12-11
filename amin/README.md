# amin/ — local voice agent (STT → LLM/VLM → TTS), fully on-device

A conversational voice agent for **cleany24 staff — drivers and laundry personnel —
to coordinate on a customer's order**. Every model runs on your laptop, no cloud.
Built and tested on a 16GB Apple M1 MacBook. This is **not yet contract-compliant**
with [`docs/CONTRACT.md`](../docs/CONTRACT.md) or [`docs/tracks/A-brain.md`](../docs/tracks/A-brain.md)
— see "How this relates to the spec" below before using it as the official `server/`.

No model weights are included in this folder. Everything downloads on first run
via Ollama / HuggingFace / pip, per the instructions below.

## The exact three models — nothing else

| Component | Model | Status |
|---|---|---|
| STT | **whisper** (`faster-whisper`, `tiny`) | ✅ working, ~0.4–0.6s |
| LLM + VLM | **`qwen3.5:0.8b`** via Ollama (one model, both roles) | ⚠️ **unreliable on this machine** — see below |
| TTS | **MeloTTS** | ✅ working, ~3–7s/call, runs in its own Python 3.9 process |

No fallback models. If `qwen3.5:0.8b` fails or times out, the agent says so
honestly ("Sorry, my local model isn't responding right now") instead of
silently answering from a different model.

### qwen3.5:0.8b's real status — be honest about this before relying on it

This is the correct model choice (confirmed multimodal: Ollama's own page lists
"Text, Image" as supported inputs) but its behavior on at least one M1/Ollama
0.40.16 setup is **non-deterministic and often far too slow for live
conversation**:

- Sometimes completes a short prompt in under a second.
- Often takes 38–180+ seconds for the exact same kind of request, or appears to
  hang indefinitely (confirmed hung as long as 3+ minutes in testing).
- Reproduced with: the model fully isolated (no other model loaded), after a
  full Ollama app restart, and with `OLLAMA_LLM_LIBRARY=llamacpp` forced (had
  no effect — Ollama hardcodes the MLX runner for this model's architecture,
  `Qwen3_5ForConditionalGeneration`, regardless of that env var).
- It is NOT an infinite hang in the literal sense — Ollama's internal log shows
  the underlying completion did finish in some runs (e.g. 38.7s for 5 words) —
  it's just far too slow and unpredictable for a live voice turn.

This was not root-caused in the time available. If you can reproduce reliable,
fast behavior on different hardware or a different Ollama version, that's the
real fix - this build's timeout/no-fallback design will just start working
once the model itself behaves.

## How this relates to the team spec

The contract (`docs/CONTRACT.md`) and brain track (`docs/tracks/A-brain.md`) specify:
Pipecat, WebRTC transport on port 8443 with TLS, `qwen3-vl:8b`, `mlx-whisper large-v3-turbo`,
Kokoro TTS, and a specific tool-call interface (`web_search`, `read_page`, `look`, `ToolContext`).

This build uses plain FastAPI + HTTP (not Pipecat/WebRTC) and the three models above.

**Why it's separate, not in `server/`:** dropping this in as `server/` would make
it look like the contract-compliant implementation when it isn't — Track B/C
code expecting WebRTC + the `ToolContext` interface won't talk to this as-is.
Treat this as a working reference/prototype for the brain logic (the harness,
resilience patterns, and persona design), to port into the real `server/` or to
replace if someone builds the Pipecat version first.

## What the harness actually does (`agent.py`)

- **Conversation memory** across turns (not just one-shot Q&A)
- **Order coordination state**: mentions of "order 4521" carry status (picked up /
  at facility / ready / delivered) and flagged issues (stains, damage, missing
  items) between whoever talks to the agent — a driver's note shows up when
  staff asks about the same order later, and vice versa
- **Hard per-call timeout** (`LLM_TIMEOUT_S`, 15s) + circuit breaker, because a
  hung model (see above) never raises an exception on its own — only a wall-clock
  timeout actually bounds it
- **Persona**: "take the lead" (drives the task forward instead of waiting to be
  asked again) but phrased as a curious coworker, not a supervisor issuing
  checklist commands — see `SYSTEM_PROMPT` in `agent.py` for the exact wording
- **Filler-clip latency masking**: if a reply is taking a while, plays a short
  "one moment..." clip (generated in the same TTS voice) instead of dead air —
  same idea as `asset/audios/gaps/` in the original Wilson project
  (crowlabsdotai/Wilson), but generated locally rather than downloaded
- **Opt-in web search** (DuckDuckGo, no API key) only when the user explicitly
  says "search for" / "look up" — kept out of the default local-only path

See [`EXPERIMENTS.md`](EXPERIMENTS.md) for 50 concrete, metric-driven experiments
to optimize this harness further (success rate, responsiveness, time-to-resolve
a correction/misunderstanding), grouped by STT/LLM/TTS/harness/end-to-end, with
a prioritized top-10 for limited time.

## Prerequisites

- macOS (tested on Apple Silicon M1, 16GB RAM)
- [Homebrew](https://brew.sh)
- [Ollama](https://ollama.com) app installed and running
- `ffmpeg` (`brew install ffmpeg`)

## Setup

### 1. Main environment (Python 3.12 — not whatever `python3` defaults to)

`kokoro` is no longer used, but other deps here still need Python `<3.13`.
If your Mac's default `python3` is newer (3.13+, increasingly common),
`pip install -r requirements.txt` can fail - this was hit and confirmed while
building this. Use Python 3.12 explicitly:

```bash
brew install python@3.12   # skip if already installed
cd amin
/opt/homebrew/bin/python3.12 -m venv venv
source venv/bin/activate
python3 --version   # sanity check: should print 3.12.x
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Pull the LLM/VLM

```bash
ollama pull qwen3.5:0.8b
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

Startup preloads STT, TTS (MeloTTS - raises clearly if its worker isn't up),
generates filler audio clips, and warms the LLM (bounded to 20s - won't block
startup if `qwen3.5:0.8b` is being slow). Confirm with:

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
camera/mic.

## Known issues

- **`qwen3.5:0.8b` is slow/unreliable on this machine.** See above - this is
  the main open problem. Everything else (STT, TTS, harness, persona) works;
  real conversation is currently bottlenecked on this.
- **HuggingFace's Xet CDN can silently stall forever** on constrained networks
  (confirmed: 0 bytes transferred for 7+ minutes, no error raised). Always set
  `HF_HUB_DISABLE_XET=1` before any HF-backed model load/download (MeloTTS's
  unidic download, specifically).
- **MeloTTS is slow** (~3–7s per utterance on CPU). The harness's filler-clip
  system (plays a short "one moment..." clip if a reply takes over 2s) exists
  specifically to cover this.
- **This whole build has only been exercised on one M1/16GB machine.** Numbers
  and the `qwen3.5:0.8b` slowness may not reproduce on different hardware/Ollama
  versions — re-verify before assuming either way.
