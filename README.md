# Ava — A voice assistant on the driver’s own laptop

cleany24 drivers spend the day picking up and delivering laundry across Berlin. Checking order numbers, addresses, item lists, and time windows on a phone between stops is slow, distracting, and easy to get wrong.

## A day on the route

With a headset, the driver can ask Ava for the details they need and hear a short reply without unlocking a phone or reading a screen.

- **“What’s next?”** Ava gives the next stop.
- **“When is the delivery to Frau Keller?”** Ava reads the scheduled window from the order book.
- **“What’s in the Millers’ order?”** Ava reads back the item list.

Ava keeps order context across conversations. When laundry staff later ask about an order the driver discussed, Ava can pick up where the driver left off. The order context is stored locally across server restarts.

## How it works

Whisper transcribes speech, Qwen answers using the local order book, and MeloTTS reads the reply aloud. All three models run on the laptop, so speech and customer order details stay on the device during the demo. The system was tested on a 16 GB Apple M1 MacBook and tuned for short spoken replies.

```mermaid
flowchart LR
    subgraph Laptop["Driver’s laptop"]
        Headset["Hands-free headset client"]
        PWA["Ava PWA · Rust/Yew"]
        Backend["FastAPI voice backend<br/>Whisper speech recognition · MeloTTS voice"]
        LLM["Local LLM · Qwen 3.5 0.8B<br/>Ollama"]
        Orders["Local order book and saved order context"]

        Headset <-->|"Speech in and spoken replies out"| Backend
        PWA <-->|"Local HTTP voice API"| Backend
        Backend <-->|"Order context and replies"| LLM
        Backend <-->|"Order lookup and updates"| Orders
    end
```

## Demo status

Voice conversation, order lookups, and memory across driver and staff conversations work end to end on 20 sample Berlin orders across two days. Camera-based “look and ask” is the next step.

See the [driver demo setup](amin/README.md) and [tested conversations](amin/SAMPLES.md). Run `just mock` to try the PWA with a mock backend at `http://localhost:8787`. [Mock setup](chriamue/mock-server/README.md)

## Screenshots

The PWA connected to the mock backend.

![Ava home screen](docs/screenshots/01-home.png)

![Ava recording with a brighter aurora](docs/screenshots/02-recording.png)

![Ava speaking with a violet aurora](docs/screenshots/03-speaking.png)

![Ava server settings](docs/screenshots/04-settings.png)

Earlier city-guide design and planning · [Architecture](architecture/README.md) · [Build plan](docs/PLAN.md) · [Interfaces](docs/CONTRACT.md) · [Brain](docs/tracks/A-brain.md) · [Phone and maps](docs/tracks/B-phone.md) · [Demo and pitch](docs/tracks/C-story.md)
