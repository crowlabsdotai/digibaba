# digibaba: Ava

**Ava** is a private voice companion for walking a city. You talk to her through your phone: she hears you, sees what your camera sees, knows where you are, looks things up and walks you there. All of her AI (speech recognition, reasoning, vision and voice) runs on a laptop in your backpack. No cloud AI.

- Plan: [docs/PLAN.md](docs/PLAN.md)
- Interfaces: [docs/CONTRACT.md](docs/CONTRACT.md)
- Tracks: [A: Brain](docs/tracks/A-brain.md) · [B: Body and map](docs/tracks/B-phone.md) · [C: Story](docs/tracks/C-story.md)

## Run (coming in P1)

```
make models      # download local models
make map-data    # Berlin OSM extract
make up          # SearXNG, GraphHopper, Nominatim
make server      # Ava on https://<laptop-ip>:8443 (scan the QR code with your phone)
```
