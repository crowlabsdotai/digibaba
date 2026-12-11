# amin/ — Ava: cleany24 driver voice assistant, fully on-device

A working, tested voice assistant for a **cleany24 delivery driver** running a
route of laundry pickups/deliveries around Berlin. Every model (STT, LLM/VLM,
TTS) runs on your laptop, no cloud. Built and tested on a 16GB Apple M1
MacBook. Not yet contract-compliant with [`docs/CONTRACT.md`](../docs/CONTRACT.md)
or [`docs/tracks/A-brain.md`](../docs/tracks/A-brain.md) - see "How this
relates to the spec" below.

No model weights are included. Everything downloads on first run via Ollama /
HuggingFace / pip. No mock customer data beyond the sample route in
`seed_route.py`, which stands in for what a real cleany24 backend/SaaS API
would return - swapping that script for a real API call is a drop-in
replacement; nothing in the harness logic needs to change.

## Objectives, and status against each (as actually tested, not claimed)

| Objective | Status |
|---|---|
| Voice assistant, local models: STT, LLM (maybe VLM), TTS, with a conversational agent + harness | ✅ built and running: whisper, `qwen3.5:0.8b`, MeloTTS, `agent.py`'s `ConversationAgent` |
| Mock data: cleany24 online booking, driver has 10 orders/day (id/type/time/person/address/items/notes) | ✅ `seed_route.py` - 40 orders, 10/day across Fri/Sat/Sun/Mon, every field present, varied statuses/notes (not uniformly fresh) |
| Optimized to NOT be talkative, answer pickup/delivery questions helpfully based on the mock data | ✅ enforced via `num_predict` cap + sentence truncation + an explicit "speaking is the slow part" persona note; verified against real test cases in [`SAMPLES.md`](SAMPLES.md) |
| Smooth, coherent conversation | ⚠️ mostly - `think=False` fixed the real latency problem (38-180s+ → 0.8-3s). Coherence is good on tested cases after two real bugs were found and fixed (wrong "last stop" claim, a dropped fact, an incomplete pickup list - see `SAMPLES.md`). Residual gaps remain at 0.8B scale: no fuzzy-matching for a misheard order number, no handling for an order number that doesn't exist. Honest, not polished. |
| VLM | ❌ confirmed broken even with the `think=False` fix (tested with a real image, 23s then timeout) - not root-caused |

See [`SAMPLES.md`](SAMPLES.md) for 50 generated driver↔Ava interactions
across these categories, with real test results and the fixes each one
drove - this is how the objectives above were actually verified, not
asserted.

## The scenario

The driver has orders to pick up (customer → laundry center, dirty items) and
deliver (laundry center → customer, clean items), scattered across Berlin,
across multiple days. `seed_route.py` seeds 40 sample orders across four
days (Fri/Sat/Sun/Mon), 10/day, 5 pickups + 5 deliveries each, each with a
customer, address, item list, scheduled time window, and notes. Today
(Friday) is seeded mid-route on purpose - 3 stops already done, 4 flagged
with real stain/damage notes - so testing reflects an actual shift in
progress, not a freshly-reset one.

Ava is the hands-free interface to that order book - she carries state across
separate conversations (so what a driver says now is there if staff asks about
the same order later), and answers questions about the route by voice.

## The exact three models - nothing else

| Component | Model | Status |
|---|---|---|
| STT | **whisper** (`faster-whisper`, `tiny`) | working, ~0.4-0.6s |
| LLM + VLM | **`qwen3.5:0.8b`** via Ollama (one model, both roles) | LLM working well (see fix below); VLM confirmed broken on this machine |
| TTS | **MeloTTS** | working, ~1.5-7s/call, own Python 3.9 process |

No fallback models. If `qwen3.5:0.8b` fails or times out, the agent says so
honestly instead of silently answering from a different model.

### The real fix that made this usable: `think=False`

`qwen3.5:0.8b` appeared to hang 38-180+ seconds per call, reproduced
repeatedly (isolated, after a full Ollama restart, with an
`OLLAMA_LLM_LIBRARY` override - none of it helped). The actual cause: its
default "thinking" mode burns enormous hidden time on internal reasoning
tokens before the visible reply. Passing `think=False` to every `ollama.chat`
call dropped this to a steady **~0.8-3s**, every time. This is applied in
`agent.py`'s `_chat_once`/`_chat_once_vision` and `server.py`'s LLM warmup.

**VLM is still broken** even with `think=False` - tested with a real image,
23s then timeout. The fix only helped the text path; vision hits a different,
still-slow code path. Not root-caused in the time available.

## How Ava actually answers - deterministic fast paths + AI grounding

Two complementary mechanisms in `agent.py`'s `ConversationAgent.say()`:

1. **Exact-phrase fast paths** (`what's next`, `what's today`/`what's
   tomorrow`, `show me the orders`) bypass the LLM entirely - a direct,
   deterministic lookup against the seeded route. Zero hallucination risk,
   0ms. These exist because getting a route stop wrong (skip/repeat a real
   stop) is a much worse failure than losing conversational fluency on these
   specific, high-stakes questions.
2. **Everything else order-related** goes through the real AI (not a
   template): if the message looks order-related (keyword check) but didn't
   match an exact fast path, the LLM gets the real route data - every stop's
   customer, address, items, time, status, notes - injected as ground-truth
   context, and answers in its own words. This is what makes "what is my
   first order number and the location, what are the items, is there any
   notes on it" work correctly even though it matches no fast path: the AI
   reasons over real data instead of guessing.

Neutral conversation (greetings, small talk) gets neither - an explicit
counter-instruction stops the model from forcing order-talk onto unrelated
turns (found as a real bug: it would drag "hey, how's it going" into asking
about orders).

## What the harness does (`agent.py`)

- **Conversation memory** across turns, with ground-truth re-injection for
  generic item mentions (found as a real bug: at 0.8B params the model does
  NOT reliably recall facts from raw history - it said "gloves are on the
  list," then later said "gloves aren't on the list," contradicting its own
  prior turn. Re-injecting the fact every turn as explicit context fixed it.)
- **Order/route coordination state** (`self.orders`, `self.route`), **persisted
  to `agent_state.json`** across server restarts - without this, every
  restart wiped the one thing this agent exists to carry across separate
  conversations.
- **Hard per-call timeout** (`LLM_TIMEOUT_S`) + circuit breaker, because a
  hung model never raises an exception on its own.
- **Brevity enforcement**: `num_predict` token cap + sentence-count
  truncation, because the "keep it to 1-2 sentences" prompt instruction alone
  was confirmed ignored in practice.
- **Persona**: a coworker-style, curious-not-demanding, "take the lead"
  driver assistant - explicitly told that speaking the reply aloud (TTS) is
  the slow part of the pipeline, not hearing/understanding, so it should
  favor fewer, richer exchanges over rapid back-and-forth.
- **Filler-clip latency masking** (`server.py`): a short "one moment..."
  clip (10 varied phrases, generated locally in the real TTS voice) plays if
  a reply is taking a while - same idea as Wilson's (crowlabsdotai/Wilson)
  `asset/audios/gaps/`.

## What `live.py` does (the headset client)

- **Energy-based VAD** with auto-calibration to room noise, tuned after a
  real false-trigger bug (too-strict threshold silently discarded short
  utterances with no explanation - now logs why).
- **Spectral noise reduction** (`noisereduce`, the same library Wilson lists
  as a dependency) using the real calibration-time room noise sample - helps
  in crowded/noisy venues.
- **Stale-audio pipe drain** after each reply: `afplay` blocks the whole
  loop, but ffmpeg keeps writing mic PCM to its pipe in the background during
  that block - without draining it, the next turn processes several seconds
  of backlogged, stale audio as if it just happened. Mirrors what Wilson's
  `is_playing_tts` flag guards against, via a different mechanism (we don't
  have a separate audio-reading thread, so there's nothing to race, but the
  backlog still needs clearing).
- **Sentence-pipelined TTS playback**: plays sentence 1 the instant it's
  ready and synthesizes sentence 2 while sentence 1 is still playing
  (overlapped, not sequential) - MeloTTS's per-call synthesis time couldn't
  be reduced further (GPU/MPS fails outright on this model with a real
  PyTorch error, CPU thread count has no measurable effect, text length isn't
  a clean predictor either), so this is what actually makes a multi-sentence
  reply feel faster.
- **Startup greeting** that asks `what's today` for real - the actual route
  summary, not a generic LLM greeting that could hallucinate.

## How this relates to the team spec

The contract/brain-track spec: Pipecat, WebRTC on port 8443 with TLS,
`qwen3-vl:8b`, `mlx-whisper large-v3-turbo`, Kokoro TTS, a `ToolContext`
interface. This build: plain FastAPI + HTTP (not Pipecat/WebRTC), the three
models above. **Why it's separate, not in `server/`:** dropping this in as
`server/` would make it look like the contract-compliant implementation when
it isn't - Track B/C code expecting WebRTC + `ToolContext` won't talk to this
as-is. Treat this as a working reference for the brain logic (the harness,
resilience patterns, persona, and the deterministic-fast-path + AI-grounding
pattern for reliable + flexible order Q&A), to port into the real `server/`.

See [`EXPERIMENTS.md`](EXPERIMENTS.md) for 50 metric-driven optimization
experiments and [`SCENARIOS.md`](SCENARIOS.md) for ~24 concrete harness
behavior scenarios (local-serving constraints + the cleany24 driver/staff
use case), both written against real bugs found while building this, not
hypotheticals.

## Prerequisites

- macOS (tested on Apple Silicon M1, 16GB RAM)
- [Homebrew](https://brew.sh)
- [Ollama](https://ollama.com) app installed and running
- `ffmpeg` (`brew install ffmpeg`)

## Setup

### 1. Main environment (Python 3.12 - not whatever `python3` defaults to)

Some dependencies need Python `<3.13`. If your Mac's default `python3` is
newer (3.13+, increasingly common), `pip install -r requirements.txt` can
fail - confirmed while building this. Use Python 3.12 explicitly:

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

### 3. MeloTTS - needs its own Python 3.9 environment

MeloTTS pins `transformers==4.27.4`, which conflicts with modern
Python/transformers used elsewhere. It must run in a **separate Python 3.9
venv** (macOS ships `/usr/bin/python3` = 3.9.6, no install needed) and as its
**own process** - mirroring how Wilson (crowlabsdotai/Wilson) runs its TTS as
a separate container.

```bash
# From the amin/ folder:
/usr/bin/python3 -m venv melo_venv
source melo_venv/bin/activate
export HF_HUB_DISABLE_XET=1   # see "Known issues" - avoids a slow-network stall
pip install "git+https://github.com/myshell-ai/MeloTTS.git"
python3 -m unidic download    # downloads ~526MB dictionary, one-time
```

If `tokenizers` tries to build from source and fails with a Rust/Cargo
"edition 2024" error, your Rust toolchain is too old for that build path -
the Python 3.9 venv above avoids this entirely. If `fugashi` fails with
"Could not configure working env. Have you installed MeCab?", run
`brew install mecab mecab-ipadic` first.

Start the MeloTTS worker (keep running in its own terminal):

```bash
source melo_venv/bin/activate
export HF_HUB_DISABLE_XET=1
python3 melo_worker.py
# -> listens on http://127.0.0.1:8788
```

### 4. Seed the driver's route

```bash
source venv/bin/activate
python3 seed_route.py
```

### 5. Start the main server

In a second terminal:

```bash
source venv/bin/activate
export HF_HUB_DISABLE_XET=1
uvicorn server:app --host 0.0.0.0 --port 8787
```

Confirm with `curl localhost:8787/health`.

### 6. Talk to it

Find your mic's device index first (both scripts default to `:1`):
```bash
ffmpeg -f avfoundation -list_devices true -i ""
```

**Push-to-talk:** `./talk.sh` (5s window) or `./talk.sh 8` (8s).

**Hands-free, continuous:**
```bash
source venv/bin/activate
python3 live.py
```
Ctrl+C to stop. Try: "what's today", "what's next", "what's tomorrow", "show
me the orders", or just ask about an order in your own words.

**Via phone (same WiFi):** find your LAN IP (`ipconfig getifaddr en0`), open
`http://<that-ip>:8787` on a phone browser on the same network. Plain HTTP,
not WebRTC.

## Known issues

- **VLM is broken** on this machine - see above. Not root-caused.
- **HuggingFace's Xet CDN can silently stall forever** on constrained
  networks (confirmed: 0 bytes for 7+ minutes, no error). Always set
  `HF_HUB_DISABLE_XET=1` before any HF-backed download.
- **MeloTTS is slow** (~1.5-7s/call on CPU, highly variable). The filler-clip
  system exists specifically to cover this.
- **Order-number misrecognition isn't handled**: if STT mishears an order
  number (e.g. "4521" → "4621"), it silently creates a new, wrong order
  rather than fuzzy-matching to the real one. Known gap, not fixed.
- **No barge-in**: the driver can't interrupt Ava mid-reply to redirect her -
  same limitation Wilson has. Would need concurrent mic reading during
  playback instead of the current blocking design.
- **This has only been exercised on one M1/16GB machine.** Re-verify numbers
  and the `qwen3.5:0.8b`/VLM behavior on different hardware before assuming
  either way.
