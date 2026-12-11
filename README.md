# Ava: a private voice assistant that runs in your backpack

<!--
  DEMO VIDEO GOES HERE.
  On github.com: edit this file, drag ava_demo.mp4 into the editor, and GitHub
  inserts a https://github.com/user-attachments/assets/... link that plays inline.
  Put that link on the line below and delete the poster image.
-->
<p align="center">
  <img src="docs/media/ava-demo-poster.jpg" alt="Ava demo: the Ava app on a phone next to a live diagram of the local AI pipeline" width="100%">
</p>

<p align="center">
  <b>Talk to her. She listens, thinks and answers, and none of it leaves your hardware.</b><br>
  Phone = ears and voice · Laptop in the backpack = the brain · No cloud AI
</p>

---

## Why

Voice assistants send everything you say to someone else's servers. That rules them out for the people who would benefit most: warehouse and factory workers handling company data, and blind or low-vision people who need a guide all day, not just for one query.

Ava does the same job locally. The phone is only a microphone, speaker, camera and GPS. Speech recognition, reasoning and the voice all run on a MacBook in a backpack, connected over the phone's hotspot. **No cloud LLM, speech or vision APIs.** The only thing allowed online is web search, and only when you ask for it.

## What she does

| | |
|---|---|
| **Warehouse picking** | Walks a worker through an order line by line: what to pick, which aisle, shelf and bin, how many. If a bin is empty, she flags it and offers the overflow location. Hands-free, so both hands stay on the cart. |
| **Street guide for blind users** | Finds a shop, pharmacy or cash machine on a Berlin main street. She guides step by step and announces each crossing, including whether it has a sound signal and tactile paving. |
| **Everyday companion** | Small talk, questions, reminders. She is honest about her limits: if she didn't catch you, or can't do something, she says so and asks, instead of making something up. |

## How it works

```
 PHONE (Ava app)                        LAPTOP · ALL LOCAL
 ┌───────────────┐   audio   ┌──────────────┐   ┌─────────────────┐   ┌────────────────────┐
 │ mic · speaker │ ────────▶ │ Speech→text  │ ─▶│ Ava agent       │ ─▶│ Tools              │
 │ camera · GPS  │           │ Whisper      │   │ Llama 3.2 3B    │   │ warehouse system · │
 └───────────────┘           │ Apple GPU    │   │ via Ollama      │   │ maps · web search  │
         ▲                   └──────────────┘   └────────┬────────┘   └────────────────────┘
         │            voice           ┌──────────────┐   │
         └─────────────────────────── │ Text→voice   │ ◀─┘
                                      │ local TTS    │
                                      └──────────────┘
```

- **Ava app:** a progressive web app written in Rust (Yew, compiled to WebAssembly), packaged with Tauri. It runs on any phone browser.
- **Speech to text:** Whisper `base.en` on the Apple GPU, tuned to drop silence and stop hallucinating. About **0.2 s** per utterance.
- **The agent:** Llama 3.2 3B through Ollama, with a short, honest persona. Clear requests (next pick, where is X, is it safe to cross) go through a fast intent router that answers instantly from tool data. Everything else goes to the model.
- **Tools, not guesses:** locations, stock and routes come from tools: a warehouse system, a maps service and, when asked, web search. The agent is tested to never invent a number that isn't in a tool result.
- **Text to voice:** a local TTS engine, with filler sounds to hide thinking time.

The full architecture model (C4, Structurizr) is in [`architecture/`](architecture/).

## Tested, not assumed

We built a scenario-based eval suite and tuned Ava against it. Each scenario is a user line plus checks: which tools she calls, what she must and must not say, how long she takes, and no invented numbers.

| Test set | Before tuning | After tuning |
|---|---|---|
| Basics: greeting, introduction, small talk, honesty, asking for clarification (43 scenarios) | 8 / 31 * | **37 / 43** |
| Warehouse and logistics (28 scenarios) | 14 / 28 | **19 / 28** |
| Blind-user street guide (18 scenarios) | | **18 / 18** |
| Speech to text, average latency | 3.6 s worst case | **0.19 s avg · 0.24 s worst** |

\* Measured on the first 31 scenarios of the set. Median reply time on the logistics set dropped from 0.95 s to 0.47 s.

## Hardware

- MacBook Pro M4 Pro, 24 GB RAM, in a backpack
- Any smartphone, connected over its own hotspot
- Next step: the same pipeline on smart glasses, so the worker's hands and the user's cane hand stay free

## Docs

- Plan and decisions: [docs/PLAN.md](docs/PLAN.md)
- Phone ↔ laptop interface: [docs/CONTRACT.md](docs/CONTRACT.md)
- Team tracks: [Brain](docs/tracks/A-brain.md) · [Body and map](docs/tracks/B-phone.md) · [Story](docs/tracks/C-story.md)

## Team

Built in one day at LocalHack Berlin, December 2026.

- **Amin**: the voice engine (speech, agent, TTS, server)
- **Christian**: the Ava app and the architecture model
- **Sofiia**: Ava's look and design
- **Javad**: use cases, evals and tuning, the guide and warehouse agents, the demo
