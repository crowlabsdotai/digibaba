# Tuned Ava (owner: Javad)

Amin's engine (`amin/`) with fixes applied **from the outside**: his files are untouched. Every change is backed by an eval. Once a change is proven, Amin can upstream it into `amin/`.

## Run it

```bash
cd amin   # needs his venv (see amin/README.md), Ollama, llama3.2:3b
venv/bin/python ../Javad/tuned/serve.py --stt base.en      # server on :8787 (same API as his)
venv/bin/python ../Javad/tuned/live_tuned.py               # hands-free, MacBook mic
venv/bin/python ../Javad/tuned/live_tuned.py --mic TOZO    # or any mic by part of its name
```

macOS: the terminal app needs microphone permission (System Settings → Privacy & Security → Microphone).

## What changed, and what it bought us

| Fix | Where | Result |
|---|---|---|
| **Persona v3**: greets and introduces herself, explains her job, small talk, honest about what she can't do (no camera, no order/tracking system, no calls), asks to repeat instead of guessing, never invents numbers. Short example exchanges included. | `tuning.py` | Basics test set: **8 → 25 of 31** (same model) |
| temperature 0.3, max 90 tokens, `think=False` | `tuning.py` | Replies **~2× faster** (median 0.9 s → 0.5 s); Qwen models usable at all |
| No fallback model; a fixed "Sorry, that took too long" line instead | `tuning.py` | No more 39 s waits for a nonsense answer from smollm2 |
| Empty or noise transcripts are dropped (no LLM call) | `tuning.py`, `live_tuned.py` | No replies to "..." |
| **Whisper `tiny` → `base.en` on the Apple GPU** | `serve.py` | Word errors in noisy room tests **90% → 48%**, ~0.3 s per utterance |
| Mic audio recorded while Ava speaks is thrown away | `live_tuned.py` | She stops hearing herself |
| "One moment" filler no longer delays the answer | `live_tuned.py` | Up to ~1.5 s less dead time |

## Model comparison (basics set, tuned)

| Model | Pass | Median reply time | Verdict |
|---|---|---|---|
| llama3.2:3b | 25 / 31 | ~0.5 s | **Use for live voice** |
| qwen3.5:9b | 24 / 31 | ~1.5–3 s | Better at tasks (logistics set 23/26), too slow for voice right now |

## Biggest remaining issue

**The microphone.** With the laptop mic from a distance, any background talk makes every Whisper model fail. A headset or earbud mic close to the mouth is the single biggest improvement left.

## Files

- `tuning.py`: persona v3 + model settings, applied to `amin/agent.py` at runtime
- `serve.py`: starts his server with the tuning and a better Whisper model
- `live_tuned.py`: his hands-free loop with the three fixes
- `stt_bench.py`: speech-to-text benchmark (WER + speed per Whisper model)
