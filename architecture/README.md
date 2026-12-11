# Ava architecture

Run `just structurizr` from the repository, then open <http://localhost:8081>.
Requires Docker and just. The first run downloads the Structurizr image.
Stop with Ctrl-C. The workspace directory is mounted writable so layout edits persist.
The Docker command follows the [Structurizr local quickstart](https://docs.structurizr.com/local/quickstart).

`workspace.dsl` contains system context, container, voice conversation, full deployment,
and focused local LLM deployment views.
Edit the DSL and refresh the browser to see changes.

The Ava PWA technology reflects the new app scaffold:
Rust with Yew 0.23 client-side rendering, compiled to WebAssembly using Trunk,
and Tauri 2 for native packaging. The phone deployment and backend connections
describe the intended demo; the new app currently provides the starting scaffold.

The architecture uses the local-device, phone-input, and backend-visibility ideas from
the Obsidian `Hackathons/LocalHack2026/Ideas/` notes, refined by the current
[build plan](../docs/PLAN.md) and [interface contract](../docs/CONTRACT.md).
The repository plan selects laptop-side transcription rather than the early
phone-side transcription idea. Glasses, logistics, and note-to-skill conversion
are separate early ideas and are outside the current Ava demo scope.

The PWA device and backend host connect to a shared router over Wi-Fi or Ethernet.
All AI inference and map queries run on the laptop. Qwen3-VL runs locally inside
an Ollama Docker container, reached by the backend on port 11434. This deployment
replaces the earlier native Ollama / phone-hotspot arrangement in the build plan.
Web search and page fetching use the router's internet uplink and disclose their queries/requests to the
public web. Whisper and Kokoro are shown separately for clarity but run as
libraries within the server process, as indicated in the deployment view.

Structurizr uses host port 8081 to avoid the planned Nominatim service on 8080.
