# Ava — A city guide in your backpack

**Explore a city by talking to Ava.** Ask about a landmark, check whether it’s open, or get walking directions without switching between your camera, browser, and map.

## One walk in Berlin

1. **Get your bearings.** Ask “Where am I?” Ava uses your phone’s location.
2. **Look around.** Point your camera at a building and ask “What’s this?” Follow up with “Is it open today?”
3. **Keep walking.** Say “Take me to the nearest café” and hear the turns as you walk.

## Planned demo architecture

The phone captures audio, location, and camera snapshots on demand. A laptop in your backpack runs speech recognition, reasoning, vision, voice synthesis, and Berlin map queries. Optional web lookups send search queries and page requests over the internet.

```mermaid
flowchart LR
    PWA["Phone PWA · Rust/Yew<br/>Mic, camera, GPS, captions, and routes"]

    subgraph Laptop["Backpack laptop"]
        Backend["Ava backend · FastAPI + Pipecat<br/>Whisper speech recognition · Kokoro voice"]
        LLM["Local LLM · Qwen3-VL-8B<br/>Ollama in Docker · reasoning and vision"]
        Maps["Berlin maps · OpenStreetMap<br/>Nominatim + GraphHopper"]
    end

    PWA <-->|"WebRTC over local Wi-Fi<br/>Audio and data"| Backend
    Backend <-->|"Conversation, images, and tool calls"| LLM
    Backend <-->|"Places and walking routes"| Maps
    Backend -->|"Optional search via SearXNG and page fetches"| Web["Public web"]
```

Run `just mock` to test the UI with a mock backend at `http://localhost:8787`. [Mock setup](chriamue/mock-server/README.md)

## Screenshots

![Ava home screen](docs/screenshots/01-home.png)

![Ava recording with a brighter aurora](docs/screenshots/02-recording.png)

![Ava speaking with a violet aurora](docs/screenshots/03-speaking.png)

![Ava server settings](docs/screenshots/04-settings.png)

[Architecture](architecture/README.md) · [Build plan](docs/PLAN.md) · [Interfaces](docs/CONTRACT.md) · [Brain](docs/tracks/A-brain.md) · [Phone and maps](docs/tracks/B-phone.md) · [Demo and pitch](docs/tracks/C-story.md)
