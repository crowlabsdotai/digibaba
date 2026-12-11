# Track B: Body and map (PWA, network, map tools)

**Owner:** _name_
**Status:** done: — · doing: — · blocked: —

You own `pwa/`, `infra/` and the map tools in `server/ava/tools/` (`where_am_i`, `find_nearby`, `directions`, `stop_navigation`) plus live navigation. Read [../PLAN.md](../PLAN.md) and [../CONTRACT.md](../CONTRACT.md) first.

## P0: Network, HTTPS and services (the whole team is blocked on B0.1–B0.2)
- **B0.1** Connect the laptop to the phone hotspot and find the laptop's IP. Check the phone can reach a test server on the laptop. Note the hotspot IP range for iPhone and Android here.
- **B0.2** HTTPS. Pick one in 30 minutes and write down the steps:
  - **mkcert**: `mkcert -install`, then make a cert for the hotspot IP (or IPs). Install the root CA on the phone. On iOS: install the profile, then Settings → General → About → Certificate Trust Settings → enable it.
  - **Tailscale**: Tailscale app on the phone and laptop, then `tailscale cert` gives a real `*.ts.net` cert. No trust fiddling, but you need an account and the hotspot must have data.

  Put the cert files in `infra/certs/` (git-ignored) and give A the paths.
- **B0.3** `infra/docker-compose.yml` with:
  - SearXNG on :8888 (settings: `formats: [html, json]`, limiter off)
  - GraphHopper on :8989 (`foot` profile, `berlin-latest.osm.pbf` from Geofabrik)
  - Nominatim on :8080 (Berlin extract)

  Add `make up` and `make map-data` (downloads the PBF). Set Docker Desktop memory to 4 GB.
- **B0.4** Test lid-closed operation: `sudo pmset -a disablesleep 1` + `caffeinate`, lid closed, phone still connects.

## P1: PWA skeleton
- **B1.1** `pwa/`: Vite + TypeScript, `manifest.webmanifest`, icons from C, `npm run build` → `pwa/dist` (served by A's server).
- **B1.2** Connect using `@pipecat-ai/client-js` + the small-webrtc transport. Mic constraints: `echoCancellation`, `noiseSuppression` and `autoGainControl` all true.
- **B1.3** A single big **Start** button. iOS needs a user gesture before audio and permissions. Request mic, then location, then camera (camera can be lazy, on first use).
- **B1.4** Screen Wake Lock. Reconnect automatically if the connection drops.
- **B1.5** Show `ava_state` (a placeholder orb for now) and `transcript` captions.

## P2: Senses and map tools
- **B2.1** GPS: `watchPosition` with high accuracy → `location` message (CONTRACT §2). Add compass `heading` if available (iOS needs `DeviceOrientationEvent.requestPermission`).
- **B2.2** Camera: a hidden rear-camera `<video>` (`facingMode: "environment"`). On `capture_frame`, draw it to a canvas and send a JPEG at ≤1024 px. Also add the 👁 button for user-initiated frames. Keep each frame under ~200 KB.
- **B2.3** `where_am_i`: Nominatim reverse geocoding + 3 nearby named places.
- **B2.4** `find_nearby(what)`: Nominatim search bounded to ~1.5 km around the user, sorted by distance. Map common words to OSM tags (café → `amenity=cafe`, toilet, pharmacy, ATM, U-Bahn…).
- **B2.5** `directions(destination)`: resolve the place (from a `find_nearby` result or Nominatim), call GraphHopper `foot` with `instructions=true`, send `route` to the phone and return a short summary to the LLM.

## P3: Live navigation
- **B3.1** Server-side navigator. On each `location` message, find the current step and the distance to the next turn. At 40 m and 10 m before a turn, make Ava **speak proactively** (needs a hook from A to inject speech, which you should agree together). Send `nav_update`. If the user is more than 30 m off the route, re-route. Detect arrival.
- **B3.2** Route card in the PWA: next instruction, distance, small map (Leaflet + OSM tiles over the hotspot data are fine for the demo, or draw just the route polyline).

## P4: Polish
- **B4.1** Implement C's UI design: orb states, captions, push-to-talk, 👁, route card.
- **B4.2** Test on an iPhone **and** an Android phone outdoors.
- **B4.3** Write the "how to run" section in the README.

## Done means
The PLAN's P3 gate passes on a real Berlin street.
