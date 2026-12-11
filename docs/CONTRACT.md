# Contract between Track A (server) and Track B (PWA + map tools)

Change this file only with both owners agreeing. Bump the version line when you change it.

**Version: 0.1**

## 1. Transport

- One origin: the Ava server (FastAPI + Pipecat) serves the PWA **and** the WebRTC signalling at `https://<laptop-ip>:8443`.
  - `GET /`: PWA static files (from `pwa/dist`)
  - `POST /api/offer`: SmallWebRTC SDP offer/answer (from the Pipecat template)
- Audio: WebRTC, both directions. The browser has echo cancellation, noise suppression and auto gain **on**.
- Messages: RTVI client/server messages over the WebRTC data channel. Every message has the shape `{ "type": string, "data": object }`.

## 2. Phone → server

| type | data | when |
|---|---|---|
| `location` | `{ lat, lon, accuracy_m, heading_deg \| null, speed_mps \| null, ts }` | Every 3 s, or after moving more than 10 m (`watchPosition`) |
| `frame` | `{ request_id \| null, jpeg_b64, width, height, ts }` | Reply to `capture_frame`, or when the user taps the 👁 button (`request_id: null`) |
| `ui_event` | `{ name: "ptt_down" \| "ptt_up" \| "look_button" \| "stop" }` | User taps a button |

## 3. Server → phone

| type | data | meaning |
|---|---|---|
| `ava_state` | `{ state: "idle" \| "listening" \| "thinking" \| "speaking" \| "tool", tool?: string }` | Drives the orb/animation |
| `transcript` | `{ role: "user" \| "ava", text, final: bool }` | Live captions |
| `capture_frame` | `{ request_id, max_side: 1024, quality: 0.7 }` | The server needs a camera frame now. The phone must answer within 3 s. |
| `route` | `{ destination_name, distance_m, duration_s, geometry: [[lat, lon], ...], steps: [{ instruction, distance_m, lat, lon }] }` | Show the route card and map |
| `nav_update` | `{ step_index, distance_to_next_m, instruction, arrived: bool }` | Live navigation progress |
| `error` | `{ message }` | Show a small toast |

## 4. Tool interface (server, Python)

Each tool is a module in `server/ava/tools/`. It exports:

```python
SCHEMA = {  # OpenAI-style function schema, passed to the LLM
  "name": "directions",
  "description": "Walking directions from the user's current location to a place.",
  "parameters": {"type": "object", "properties": {"destination": {"type": "string"}}, "required": ["destination"]},
}

async def run(args: dict, ctx: "ToolContext") -> dict:   # returns JSON-serialisable result for the LLM
    ...
```

`ToolContext` is provided by Track A:

```python
class ToolContext:
    location: Location | None              # latest `location` message
    async def request_frame(self) -> bytes # sends capture_frame, awaits `frame`, returns JPEG bytes
    async def send(self, type: str, data: dict)  # push a server→phone message (e.g. route)
    settings: Settings                     # URLs of SearXNG / GraphHopper / Nominatim / Ollama
```

Tools are registered automatically: every module in `server/ava/tools/` that has `SCHEMA` and `run` is loaded.

| Tool | Owner | Returns (keep it short; the LLM reads it) |
|---|---|---|
| `where_am_i()` | B | `{ address, neighbourhood, nearby_landmarks: [..3] }` |
| `find_nearby(what, limit=3)` | B | `[{ name, distance_m, address, lat, lon }]` |
| `directions(destination)` | B | `{ destination_name, distance_m, duration_min, first_instruction }`. Also sends `route` to the phone and starts navigation |
| `stop_navigation()` | B | `{ ok }` |
| `web_search(query)` | A | `[{ title, url, snippet }]` (top 5) |
| `read_page(url)` | A | `{ title, text }` (≤ 2,000 chars, cleaned) |
| `look(question)` | A | `{ answer }` (grabs a frame via `ctx.request_frame()` and asks the vision model) |

## 5. Ports (laptop)

| Service | Port |
|---|---|
| Ava server (HTTPS, PWA + WebRTC) | 8443 |
| Ollama | 11434 |
| SearXNG | 8888 |
| GraphHopper | 8989 |
| Nominatim | 8080 |
