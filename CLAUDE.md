# CLAUDE.md: notes for Claude Code sessions in this repo

Project: **Ava**, a voice city companion. A PWA on the phone (mic, GPS, camera) connects over a phone hotspot to a MacBook Pro (M4 Pro, 24 GB) in the user's backpack, which runs all the AI locally. **No cloud LLM, STT, TTS or vision APIs, ever.** Web search goes through self-hosted SearXNG.

Before working, read `docs/PLAN.md`, `docs/CONTRACT.md` and the track file for your task in `docs/tracks/`.

## Layout
- `server/`: Python (uv), Pipecat, FastAPI. Track A. Map tools in `server/ava/tools/` are Track B's.
- `pwa/`: intended location for the Ava PWA. Rust / Yew 0.23 (CSR), WebAssembly, Trunk, and Tauri 2 native packaging. Track B. The current scaffold is temporarily nested elsewhere pending relocation.
- `infra/`: docker-compose (SearXNG, GraphHopper, Nominatim), certs (git-ignored), map data (git-ignored). Track B.
- `design/`, `pitch/`: Track C.

## Rules
- Temporary contributor folders are placeholders that will be removed. Do not use their names or paths in documentation or architecture models; refer to the Ava PWA by name and use `pwa/` only for its intended location.
- Ava speaks **English only**. Her replies are spoken, so write no markdown and keep them short.
- Don't change `docs/CONTRACT.md` without saying so clearly in the PR, because both tracks depend on it.
- Never commit model weights, `.osm.pbf` files, certs or `.env`.
- Work on a branch named `a/…`, `b/…` or `c/…`, and keep PRs small. `main` must always run with `make up && make server`.
- Update the **Status** line at the top of your track file when you finish a task.
