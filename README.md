<div align="center">

<img src="chriamue/ava-pwa/assets/images/ava-avatar.png" width="170" alt="Ava">

# Ava

## Your AI coworker. Private by design.

### Talk to her like a colleague. She runs on the laptop in your backpack, not in someone else's cloud.

![100% local AI](https://img.shields.io/badge/AI-100%25%20local-c39bff?style=for-the-badge)
![Zero cloud LLM APIs](https://img.shields.io/badge/cloud%20LLM%20APIs-zero-ff7ac8?style=for-the-badge)
![Replies in 0.8–3 s](https://img.shields.io/badge/replies-0.8--3%20s-7bd88f?style=for-the-badge)
![Rust + Yew + Tauri](https://img.shields.io/badge/app-Rust%20%C2%B7%20Yew%20%C2%B7%20Tauri-f74c00?style=for-the-badge)

### [▶ Watch the 2-minute demo](Javad/media/ava-demo.mp4) &nbsp;·&nbsp; [📑 Pitch deck](Javad/presentation/Ava_pitch.pdf) &nbsp;·&nbsp; [💬 Transcript](Javad/presentation/demo_transcript.md)

<a href="Javad/media/ava-demo.mp4"><img src="Javad/media/ava-demo-poster.jpg" width="100%" alt="Ava demo video: the Ava app next to a live diagram of the local AI pipeline"></a>

<sub>Every reply in the video is Ava answering live, in her real local voice. No scripts, no cloud, no tricks.</sub>

</div>

---

## 💥 Why this changes the game

Voice AI has been stuck with an impossible trade-off: **powerful, or private. Pick one.** Every big assistant streams your voice, your customers and your workday to a data centre. That has shut voice AI out of the places it could help most: the van, the warehouse, the factory floor, the street.

**Ava breaks that trade-off.**

| Cloud voice assistants | **Ava** |
|---|---|
| Your voice goes to a data centre | 🔒 **Your voice never leaves your laptop** |
| Customer data in third-party logs | 🛡️ **Names, addresses and orders stay on the device** |
| No network, no assistant | 📶 **Runs over the phone's own hotspot. A dead zone doesn't matter** |
| Generic answers, confident guesses | 📚 **Answers from your real data, and says so when she doesn't know** |
| Per-request API bills | 💸 **No API bill. Ever.** |

## 🚚 A day on the route

cleany24 drivers pick up and deliver laundry across Berlin all day. Checking order numbers, addresses, items and time windows on a phone between stops is **slow, distracting and easy to get wrong.**

With Ava, the driver puts on a headset and just talks:

> 🧑 **"What's today?"**<br>
> 💜 *"Today you've got 10 stops: 5 pickups and 5 deliveries."*
>
> 🧑 **"What's next?"**<br>
> 💜 *"Next, pick up dirty laundry from the Millers at Bergmannstraße, Kreuzberg. Stop 1 of 10."*
>
> 🧑 **"There's a stain on one of the shirts in order 4523."**<br>
> 💜 *"Okay, flagged: shirt from order 4523 has a stain."*

No unlocking. No scrolling. Eyes stay on the road.

**And Ava remembers.** That stain is saved on the order and survives restarts. When laundry staff ask about order 4523 in the afternoon, Ava already knows, so nobody has to call the driver.

## 🌍 One brain. Every job.

The driver is just the start. The same private pipeline already works across very different jobs:

<table>
<tr>
<td width="50%" valign="top">

### 🚚 Delivery routes
Today's stops, the next stop, order contents, and flags for stains or damage. Hands on the wheel.

</td>
<td width="50%" valign="top">

### 📦 Warehouse picking
*"Aisle 3, shelf B, bin 14, 4 rolls."* Line by line, with safety notes, and overflow stock when a bin is empty.

</td>
</tr>
<tr>
<td valign="top">

### 🧭 A guide for blind users
Finds the pharmacy on Friedrichstraße and walks you there step by step, announcing every crossing, its sound signal and its tactile paving.

</td>
<td valign="top">

### 🏭 Factory floor and smart glasses
Safety and tool instructions where the work happens. Next stop: the same pipeline on glasses, so both hands stay free.

</td>
</tr>
</table>

## ⚙️ Under the hood

Three small models, all on the laptop. **Whisper** hears, **Qwen 3.5 (0.8B)** thinks, and **MeloTTS** speaks. Tested on a 16 GB Apple M1 and an M4 Pro MacBook.

```mermaid
flowchart LR
    subgraph Laptop["Driver's laptop"]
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

**The secret: a tiny model you can trust.**

- ⚡ **Fast paths:** questions where a wrong answer hurts (*what's next?*, *what's today?*, *show me the orders*) are answered straight from the data in **0 ms**.
- 📚 **Grounding:** for everything else, the real route is handed to the model as fact, so it rephrases instead of inventing.
- 🛑 **Honest failure:** no silent fallback model. If something hangs, Ava tells you.

## 📊 Tested, not assumed

<div align="center">

| ⏱️ **0.8–3 s** | 🧪 **150+** | 💬 **8 → 37 / 43** | 🧭 **18 / 18** | 🐛 **3 bugs** |
|:-:|:-:|:-:|:-:|:-:|
| reply time, down from 38–180 s | eval scenarios | basics passing after tuning | blind-guide scenarios passing | found and fixed in 50 live driver tests |

</div>

Our eval suite checks every reply for the right tool use, required and forbidden phrases, length and latency, and fails any reply that states a number missing from Ava's data.

→ [Tested conversations](amin/SAMPLES.md) · [Eval suite](Javad/evals/README.md) · [All use cases](Javad/USE_CASES.md)

## 📱 The Ava app

A progressive web app built in **Rust** (Yew, compiled to WebAssembly) and packaged with **Tauri**. Here it's connected to the mock backend.

| Home | Listening | Speaking | Settings |
|:-:|:-:|:-:|:-:|
| ![Ava home screen](docs/screenshots/01-home.png) | ![Ava recording with a brighter aurora](docs/screenshots/02-recording.png) | ![Ava speaking with a violet aurora](docs/screenshots/03-speaking.png) | ![Ava server settings](docs/screenshots/04-settings.png) |

## 🚀 Try it

| | |
|---|---|
| 🎙️ **Talk to Ava** | [Driver demo setup](amin/README.md) |
| 📱 **Run the app** | `just mock`, then open `http://localhost:8787` · [mock setup](chriamue/mock-server/README.md) |
| 🎬 **Rebuild the demo video** | [Presentation tools](Javad/presentation/) |

**Status:** voice conversation, order lookups and memory across driver and staff conversations work end to end on 20 sample Berlin orders across two days. Camera-based *"look and ask"* is next.

## 🔭 What's next

- 👓 **Smart glasses:** the same Ava, with both hands free
- 👁️ **Vision:** *"what am I looking at?"*, answered by a local vision model
- 🔌 **Real systems:** live order books and warehouse systems instead of sample data
- 🏢 **Any team that can't send its data to the cloud:** logistics, manufacturing, healthcare, accessibility

## 👥 Team

Built in one day at **LocalHack Berlin, December 2026**.

| | |
|---|---|
| **Amin** | Voice engine: speech, agent, voice and server |
| **Christian** | The Ava app and the architecture model |
| **Sofiia** | Ava's look and design |
| **Javad** | Use cases, evals and tuning, warehouse and guide agents, demo video and pitch |

<div align="center">

### 💜 Ava: private, local, hands-free.

<sub>Earlier city-guide design and planning: [Architecture](architecture/README.md) · [Build plan](docs/PLAN.md) · [Interfaces](docs/CONTRACT.md) · [Brain](docs/tracks/A-brain.md) · [Phone and maps](docs/tracks/B-phone.md) · [Demo and pitch](docs/tracks/C-story.md)</sub>

</div>
