# Track A: Brain (Ava server)

**Owner:** _name_
**Status:** done: — · doing: — · blocked: —

You own `server/`: the Pipecat pipeline, models, persona, agent loop, and the `web_search`, `read_page` and `look` tools. Read [../PLAN.md](../PLAN.md) and [../CONTRACT.md](../CONTRACT.md) first.

## P0: Setup
- **A0.1** Install: `brew install ollama uv`, then `ollama pull qwen3-vl:8b`. Test text, an image and a tool call through Ollama's OpenAI-compatible API (`/v1/chat/completions`). If vision or tool calls break, switch to LM Studio (MLX build) and note it here.
- **A0.2** Copy the relevant parts of `kwindla/macos-local-voice-agents` into `server/` (keep its license notice). Get its own web client talking to you **on the laptop** first.
- **A0.3** Set up `server/pyproject.toml` (uv) and `Makefile` targets: `make server`, `make models` (pulls/downloads all weights).

## P1: Talking skeleton
- **A1.1** Pipeline: SmallWebRTC transport → Silero VAD + turn detection → mlx-whisper large-v3-turbo → Ollama Qwen3-VL-8B → Kokoro → transport.
- **A1.2** FastAPI app on `0.0.0.0:8443` with TLS (cert paths from Track B's B0.2). It serves `pwa/dist` at `/` and `POST /api/offer`.
- **A1.3** Persona: `server/ava/persona.md`, loaded as the system prompt. Draft it with Track C. Rules: English only, 1–2 spoken sentences, no markdown or lists (it's spoken aloud), say numbers and addresses naturally, announce slow tools ("one sec, let me look that up").
- **A1.4** Send `ava_state` and `transcript` messages (CONTRACT §3).
- **A1.5** Measure latency (end of speech → first audio) and log it on every turn. Target: under 1.2 s at the desk.

## P2: Agent and tools
- **A2.1** `ToolContext` and auto-registering tools (CONTRACT §4). Make tool calls work in Pipecat's function-calling flow with Ollama. Write a stub tool `ping` to prove it before B's tools land.
- **A2.2** Handle `location` messages: keep the latest location in the session; give the LLM a one-line hint each turn ("User is near Alexanderplatz, heading north").
- **A2.3** `web_search`: SearXNG JSON (`/search?q=...&format=json`), top 5, with the user's city added to local queries.
- **A2.4** `read_page`: fetch with httpx, extract with `trafilatura`, trim to 2,000 chars, 5 s timeout.
- **A2.5** `look(question)`: `ctx.request_frame()` → resize → send the image plus the question to the same model → answer. Also handle a **user-initiated** `frame` (the 👁 button): add it to the next turn's context as "the user is showing you this".
- **A2.6** Interruptions: the user can talk over Ava, and `ui_event: stop` cancels speech.

## P3–P4: Hardening
- **A3.1** Latency pass: stop Qwen3 thinking mode, cap `max_tokens` around 150 for normal replies, warm all models at startup, stream TTS by sentence.
- **A3.2** Failure lines: if a tool fails or times out, Ava says something human ("I couldn't reach the web just now"), never silence.
- **A3.3** Print a QR code of `https://<hotspot-ip>:8443` at startup.
- **A3.4** Run the demo scenario from Track C as a scripted test at the desk (typed text in, check the tools were called).

## Done means
The PLAN's P2 gate passes at the desk, and latency is logged every turn.
