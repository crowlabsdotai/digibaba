# Harness & conversational-agent optimization experiments

50 experiments to run against the live pipeline, grouped by what they measure.
Each has a concrete metric so "better" is measurable, not a vibe. Default test
set: record/replay a fixed set of ~15-20 real utterances (ambiguous orders,
interruptions, background noise, multi-turn corrections) so every experiment
runs against the same inputs.

**Core metrics used throughout:**
- **Success rate** — did the agent extract/confirm the right info, end to end
- **Time-to-first-audio (TTFA)** — end of user speech → first sound out
- **Time-to-resolve** — turns (or seconds) from a misunderstanding/correction to confirmed-correct state
- **False-trigger rate** — VAD fires with nothing meaningful said
- **Interruption recovery** — does a barge-in produce a coherent next turn, not garbage

## A. STT accuracy & latency (1–10)
1. `tiny` vs `base.en` vs `small.en` — success rate on order numbers/names (numbers are the hardest case) vs latency
2. `vad_filter` on/off — false-trigger rate and TTFA
3. Add noise-robustness test set (background traffic/chatter) — success rate drop
4. Try `faster-whisper`'s `beam_size` 1 vs 5 — latency vs success rate
5. Domain-boost: bias decoding toward laundry vocabulary (order #, garment names) — success rate on those terms specifically
6. Chunked/streaming STT (partial transcripts) vs wait-for-silence — TTFA
7. VAD sensitivity sweep (current `SPEECH_MULTIPLIER`) across 3 noise profiles — false-trigger rate vs missed-speech rate
8. `SILENCE_HANGOVER_S` sweep (0.5s–1.5s) — perceived responsiveness vs cut-off-mid-sentence rate
9. Accent/speed robustness — success rate across 3+ speaking paces
10. Numbers-as-words vs digits ("four five two one" vs "4521") — success rate

## B. LLM reasoning & persona (11–22)
11. `llama3.2:3b` vs `smollm2:135m` (fallback) — success rate and TTFA, quantify the quality/speed trade actually taken on degrade
12. Context window size (`MAX_HISTORY_TURNS` 4/8/16) — success rate on multi-turn corrections vs latency
13. System prompt length (current vs a terser version) — latency delta, success rate delta
14. Explicit "ask ONE thing" instruction vs none — turns-to-resolve on ambiguous input
15. Temperature sweep (if exposed) — consistency of persona across repeated identical inputs
16. "Take the lead" instruction on vs off — does the agent actually drive multi-step tasks without being re-prompted (measure: unprompted next-step rate)
17. "Not demanding" phrasing (current) vs original directive phrasing — blind rating of 10 replies for "pushy" vs "collaborative" (human-rated, not automatable)
18. Persona drift over a long conversation (20+ turns) — does it stay in character, measured by spot-checking turns 1, 10, 20
19. Domain-swap cost: how many turns of bad/generic replies after switching persona (warehouse→laundry) before it fully lands — currently done via restart, test a live prompt-swap instead
20. Repeated-question handling: ask the same thing twice — does it notice/vary, or repeat verbatim (engagement regression test)
21. Correction handling: "no, four shirts not three" — time-to-resolve, does it update `task_state.items_checked`
22. Out-of-domain input ("what's the weather") — does it redirect gracefully or hallucinate a laundry-relevant answer

## C. TTS & perceived latency (23–30)
23. MeloTTS vs `say` vs Kokoro (once installable) — blind-listen naturalness rating vs latency, the actual quality/speed Pareto frontier
24. Sentence-level streaming TTS (speak first sentence while synthesizing the rest) vs whole-reply synthesis — TTFA
25. Filler-clip trigger threshold (`FILLER_MIN_WAIT_S`, currently 2.0s) sweep — perceived responsiveness (human-rated) vs filler-overuse annoyance
26. Filler clip variety (4 vs 10+ phrases) — repetition-noticed rate over a 20-turn session
27. Filler clip voice (regenerated in current TTS backend vs generic) — does mismatch break immersion (human-rated)
28. MeloTTS speed parameter sweep — naturalness vs latency
29. Response length cap (currently "1-2 sentences") — does enforcing it in code (truncate) vs only in-prompt change actual TTFA-to-meaning
30. Pre-warm TTS on STT-complete vs on LLM-reply-complete — shaves how much latency, if any

## D. Harness resilience (31–40)
31. `LLM_TIMEOUT_S` sweep (10s/15s/20s) — false-circuit-trips (real but slow replies killed) vs max wait experienced
32. `CIRCUIT_FAIL_THRESHOLD` sweep (1/2/3) — time-to-recover-usability after a model actually comes back healthy
33. `CIRCUIT_COOLDOWN_S` sweep (30s/60s/120s) — wasted retries vs stuck-on-fallback-too-long
34. Fallback model choice (`smollm2:135m` vs `qwen3:0.6b` once viable vs `tev1:0.8b`) — degraded-mode success rate
35. Simulated model hang (artificial sleep injected) — confirm timeout actually fires and measure total user-perceived delay
36. Simulated model crash (kill mid-request) — does the harness surface a human error line or silently fail
37. Concurrent requests (2 overlapping utterances) — does `ConversationAgent` state corrupt, or queue cleanly
38. Network/worker restart mid-conversation (kill MeloTTS worker, talk again) — does it fall back to `say` within one turn or hang
39. Memory growth over a long session (100+ turns) — does `_trim()` actually bound it, measure RSS over time
40. Cold-start cost breakdown (whisper load + TTS load + LLM warm) — which step dominates, optimize that one first

## E. End-to-end conversation quality (41–50)
41. Full scripted scenario (pickup → count → flag damage → confirm → next stop) — task-completion rate without human intervention
42. Barge-in: user interrupts mid-reply — does the next turn make sense or reference stale state
43. Ambiguous reference ("it's damaged" with no prior item named) — does it ask what "it" is, or guess wrong
44. Silence/no-input after a direct question — does it re-prompt sensibly after N seconds, or hang forever
45. Multiple corrections in one utterance ("four shirts, no wait, five, and the jacket's fine actually") — does the final state end up correct
46. Cross-session memory test (confirm it does NOT retain previous customer's data into a new one — a real privacy/correctness check, not just a feature)
47. Engagement rating over a full session (human-rated 1-5: "would a worker want to talk to this for 8 hours") before/after each persona-prompt iteration
48. Time-to-resolve for an actual misunderstanding injected on purpose (mumbled order number) — turns until correct number confirmed
49. A/B the whole pipeline against a text-only baseline (same LLM, typed input/output, no STT/TTS/VAD) — isolates how much latency/error the voice layer itself adds vs the LLM
50. Full "cold venue WiFi" rerun of every experiment above with network throttled to today's measured ~40KB/s — which experiments' conclusions change under real deployment conditions vs a clean network

## How to actually run these given time left
Not all 50 are worth running today. Priority order if time is short:
**1, 7, 8, 11, 23, 25, 31, 41, 45, 48** — these touch the things you've personally
hit friction on today (false triggers, filler timing, fallback quality, task
correctness under correction) and give the most signal per minute spent.
