# Ava: a private voice assistant that runs in your backpack

<!--
  DEMO VIDEO GOES HERE.
  On github.com: edit this file, drag ava_demo.mp4 into the editor, and GitHub
  inserts a https://github.com/user-attachments/assets/... link that plays inline.
  Put that link on the line below and delete the poster image.
-->
<p align="center">
  <a href="media/ava-demo.mp4"><img src="media/ava-demo-poster.jpg" alt="Ava demo: the Ava app on a phone next to a live diagram of the local AI pipeline" width="100%"></a><br>
  <sub>▶ Click to watch the demo (2 min)</sub>
</p>

<p align="center">
  <b>Talk to her. She listens, thinks and answers, and none of it leaves your hardware.</b><br>
  Phone = ears and voice · Laptop in the backpack = the brain · No cloud AI
</p>

---

## Why

Voice assistants send everything you say to someone else's servers. That rules them out for the people who would benefit most: drivers and warehouse workers handling customer data, and blind or low-vision people who need a guide all day, not just for one query.

Ava does the same job locally. The phone is only a microphone, speaker, camera and GPS. Speech recognition, reasoning and the voice all run on a laptop in a backpack, connected over the phone's hotspot. **No cloud LLM, speech or vision APIs.** The only thing allowed online is web search, and only when you ask for it.

## The demo: a delivery driver's day

A driver for a laundry pickup-and-delivery service has 10 stops on a Friday across Berlin: 5 pickups and 5 deliveries, each with a customer, address, items, time window and notes. With both hands on the wheel or full of laundry bags, they just talk:

- *"What's today?"* gives the day at a glance. *"What's next?"* gives the next stop, its address and its place in the route.
- *"What's in the order for the Millers?"* or *"When is the delivery to Frau Keller?"*: Ava answers from the real order book.
- *"There's a stain on one of the shirts in order 4523"*: Ava flags it on the order, so the laundry staff see it later without calling the driver.

Every reply in the video is the live engine's answer, generated from the order book. Nothing she says is scripted. Ava speaks in her real local voice (MeloTTS), and her replies come from qwen3.5 0.8B. The video then shows the same Ava in a warehouse and guiding a blind person ([transcript](presentation/demo_transcript.md)).

## Where else she works

| | |
|---|---|
| **Warehouse picking** | Walks a worker through an order line by line: aisle, shelf, bin, quantity. If a bin is empty, she flags it and offers the overflow location. |
| **Street guide for blind users** | Finds a shop, pharmacy or cash machine on a Berlin main street and guides step by step, announcing each crossing and whether it has a sound signal and tactile paving. |
| **Smart glasses** | The same pipeline, with the phone swapped for glasses, so hands stay free. |

## How it works

```
 PHONE (Ava app)                        LAPTOP · ALL LOCAL
 ┌───────────────┐   audio   ┌──────────────┐   ┌─────────────────┐   ┌────────────────────┐
 │ mic · speaker │ ────────▶ │ Speech→text  │ ─▶│ Ava agent       │ ─▶│ Tools              │
 │ camera · GPS  │           │ Whisper      │   │ qwen3.5 0.8B    │   │ route & order book │
 └───────────────┘           └──────────────┘   │ via Ollama      │   │ web search (opt-in)│
         ▲                                      └────────┬────────┘   └────────────────────┘
         │            voice           ┌──────────────┐   │
         └─────────────────────────── │ Text→voice   │ ◀─┘
                                      │ MeloTTS      │
                                      └──────────────┘
```

Exactly three local models, with no fallback to the cloud. If a model hangs, Ava says so honestly.

- **Ava app:** a progressive web app written in Rust (Yew, compiled to WebAssembly), packaged with Tauri as a native app. It runs on any phone browser.
- **Speech to text:** Whisper (faster-whisper), with voice activity detection and noise reduction tuned for a noisy room.
- **The agent:** qwen3.5 0.8B through Ollama. Questions where a wrong answer would hurt (*what's next*, *what's today*, *show me the orders*) go through deterministic fast paths that answer straight from the order book in 0 ms. Free-form questions go to the model, with the real route data injected as ground truth, so it rephrases facts instead of inventing them.
- **Memory that matters:** order status and flags are kept per order and persist across restarts. What the driver reports in the morning is there when staff ask in the afternoon.
- **Text to voice:** MeloTTS, running locally. Replies are kept to one or two sentences, and short filler clips in the same voice cover the thinking time.

The full architecture model (C4, Structurizr) is in [`architecture/`](../architecture/).

## Tested, not assumed

- **50 driver interactions** were written and run against the live system. They found and fixed three real bugs: a wrong "last stop" answer, a dropped time, and an incomplete pickup list.
- **The big speed fix:** turning off the model's hidden "thinking" mode cut replies from 38–180 s to **0.8–3 s**.
- **A scenario-based eval suite** (130+ scenarios) checks tool calls, required and forbidden phrases, reply length, latency, and that Ava never states a number missing from her data. Tuning against it took the basics set (greeting, small talk, honesty, asking for clarification) from 8/31 to 37/43, and the blind-user guide to 18/18.

## Hardware

- A MacBook in a backpack (built on an M1 with 16 GB and an M4 Pro with 24 GB)
- Any smartphone, connected over its own hotspot

## Docs

- Plan and decisions: [docs/PLAN.md](../docs/PLAN.md)
- Phone ↔ laptop interface: [docs/CONTRACT.md](../docs/CONTRACT.md)
- Team tracks: [Brain](../docs/tracks/A-brain.md) · [Body and map](../docs/tracks/B-phone.md) · [Story](../docs/tracks/C-story.md)

## Team

Built in one day at LocalHack Berlin, December 2026.

- **Amin**: the voice engine (speech, agent, voice, server) and the driver scenario
- **Christian**: the Ava app and the architecture model
- **Sofiia**: Ava's look and design
- **Javad**: use cases, evals and tuning, the guide and warehouse agents, the demo
