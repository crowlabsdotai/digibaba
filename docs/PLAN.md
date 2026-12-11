# Ava: build plan

**Ava** is a voice city companion. You talk to her through your phone. She hears you, sees what your camera sees, knows where you are, searches the web, and walks you to places. All of the AI runs on a laptop in your backpack. No cloud LLM, speech or vision APIs are used.

## The setup

```
PHONE: PWA in the browser (any phone)          LAPTOP: MacBook Pro M4 Pro, 24 GB (in the backpack)
  mic ──► WebRTC audio ───────────────────────►  Ava server (Python, Pipecat)
  GPS ──► data channel: location ─────────────►    VAD/turn-taking → STT (mlx-whisper large-v3-turbo)
  camera ► data channel: frame (on request) ──►    → Agent LLM (Qwen3-VL-8B, Ollama): text + vision + tool calls
  speaker ◄─ WebRTC audio ◄────────────────────    → TTS (Kokoro, voice picked by Track C)
  UI ◄──── data channel: state/transcript/route ◄  Tools: web_search, read_page, look, where_am_i,
                                                          find_nearby, directions (+ live navigation)
            Phone hotspot ◄──── Wi-Fi ────►       Local services (Docker): SearXNG, GraphHopper, Nominatim
            (the web search goes out over the hotspot's mobile data; everything else stays on the laptop)
```

## Decisions (locked)

| Topic | Decision |
|---|---|
| Client | **PWA** (runs on iOS and Android). One screen. |
| Server | MacBook Pro M4 Pro, 24 GB, in the backpack. The phone hotspot is the network. |
| Voice pipeline | **Pipecat** with the SmallWebRTC transport. Start from `kwindla/macos-local-voice-agents`. |
| Language | English only |
| STT | mlx-whisper `large-v3-turbo` (fall back to `distil`/`small` if it's slow) |
| LLM + vision | **One model**: Qwen3-VL-8B-Instruct (Q4) via Ollama. Fallback: LM Studio (MLX) if Ollama vision or tool calls misbehave. |
| TTS | Kokoro 82M (US/UK English voices) |
| Web search | SearXNG (Docker, JSON API on) |
| Maps | OSM Berlin extract (Geofabrik). GraphHopper `foot` profile for routes, Nominatim for addresses and places. |
| HTTPS | Required for mic, camera and GPS. Pick mkcert or Tailscale in P0 (see Track B). |
| Persona | Ava: warm, brief, curious. 1–2 sentences per reply unless asked for more. Says "one sec, checking…" before slow tools. |

## Team and tracks

There are three people, and each owns one track. Each track file is written so that a Claude Code cloud session can be pointed at it: *"Read CLAUDE.md and docs/tracks/B-phone.md, do task B3."*

| Track | Owner | Owns | File |
|---|---|---|---|
| **A: Brain** | engineer 1 | Ava server, models, persona, agent loop, `web_search`, `read_page`, `look` (server side), latency | [tracks/A-brain.md](tracks/A-brain.md) |
| **B: Body and map** | engineer 2 | PWA (audio, GPS, camera, UI), HTTPS and hotspot setup, map services, `where_am_i`, `find_nearby`, `directions`, live navigation | [tracks/B-phone.md](tracks/B-phone.md) |
| **C: Story** | designer | Ava's identity and voice, PWA visual design, demo scenario, **2-minute pitch**, backup demo video, **submission** | [tracks/C-story.md](tracks/C-story.md) |

A and B only meet at **[CONTRACT.md](CONTRACT.md)**, which covers the data-channel messages and the tool interface. Neither changes it without telling the other.

## Phases and gates

Map these onto the hackathon clock. Each gate is a hard check-in, done together in 5 minutes.

| Phase | Goal | Gate (everyone sees it work) |
|---|---|---|
| **P0 Setup** (first ~2 h) | Repo layout, models downloaded, Docker services up, HTTPS on the phone | Phone opens `https://<laptop>:8443` on the hotspot and the mic permission prompt appears. `ollama run qwen3-vl:8b` answers. C has the demo scenario draft. |
| **P1 Talking skeleton** | Phone ↔ laptop voice loop with Ava's persona | You speak on the phone, Ava answers out loud in under ~1.5 s. Transcript shows in the PWA. |
| **P2 Senses and tools** | GPS, camera and search work as tools | "Where am I?", "What am I looking at?" and "Is this place open today?" all work at a desk. |
| **P3 Walking** | Directions and live navigation outdoors | Real walk on the demo route: "Take me to the nearest café" with spoken turns. |
| **P4 Polish** | UI to C's design, latency tuning, fallbacks | Full demo scenario runs end-to-end **3 times in a row** outdoors. |
| **Freeze** (last ~3 h) | No new features. Record the backup video, finish the submission | Video recorded, submission filled in, pitch rehearsed twice with a timer. |

## Laptop memory budget (24 GB)

| Item | ~RAM |
|---|---|
| macOS + browser + editor | 6 GB |
| Qwen3-VL-8B Q4 + context | 7–8 GB |
| mlx-whisper large-v3-turbo | 1.6 GB |
| Kokoro | 0.5 GB |
| Docker VM (set it to **4 GB**): SearXNG + GraphHopper (Berlin) + Nominatim (Berlin) | 4 GB |
| **Total** | **~20 GB** (OK; don't run a second LLM) |

Run Ollama **natively** (not in Docker) so it uses the Metal GPU.

## Top risks and how we handle them

1. **The laptop sleeps when the lid closes in the backpack.** Run `sudo pmset -a disablesleep 1` before the walk (undo with `0` afterwards), plus `caffeinate -dimsu`. Test this in P0.
2. **Heat and battery in the backpack.** Use a USB-C PD power bank (≥65 W), keep the bag ventilated and close other apps.
3. **Street noise and echo.** Demo with **wired or Bluetooth earbuds** with a mic, so the browser's echo cancellation works. Provide a push-to-talk button as a fallback to voice detection.
4. **iOS stops the mic/GPS when the screen locks.** Keep the screen on with the Wake Lock API. That's acceptable for the demo.
5. **The hotspot's IP changes.** Bind to `0.0.0.0` and show the URL as a QR code in the server console.
6. **The live demo fails on stage.** C's backup video is mandatory, not optional.
7. **Latency too high.** Short replies, stream TTS, stop Qwen "thinking", use a smaller Whisper and send camera frames at ≤1024 px.

## Out of scope (say "next steps" in the pitch)

Wake word, public-transport routing (OpenTripPlanner + VBB GTFS), on-phone fallback model, native app, other languages, memory across sessions.

## Working agreement

- Branches: `a/<topic>`, `b/<topic>` and `c/<topic>`. Open small PRs into `main` and merge them yourself once they run. If you touch another track's folder, ping its owner.
- `main` must always start: `make up && make server`.
- Write **status lines** at the top of your track file (done / doing / blocked), so a teammate or a cloud session can catch up in 30 seconds.
- Any change to `CONTRACT.md` → message the team.
