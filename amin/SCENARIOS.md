# Harness behavior scenarios — cleany24 (drivers + laundry staff), local models

Concrete situations the harness must handle correctly, grouped by what's being
tested. Each has: the situation, what the harness SHOULD do, and why — written
against real constraints hit while building this (models that hang with no
exception, slow TTS, flaky venue networks), not hypothetical ones.

## A. Model failure / local-serving constraints

**A1. The LLM hangs mid-request (confirmed real: `qwen3.5:0.8b`'s MLX runner).**
Should: hit `LLM_TIMEOUT_S` (15s), say "Sorry, my local model isn't responding
right now," never leave the worker in silence. Must NOT: retry the same hung
model immediately on every subsequent turn — circuit breaker should open after
`CIRCUIT_FAIL_THRESHOLD` and stay open for `CIRCUIT_COOLDOWN_S`.

**A2. The LLM is slow but not hung (18s for a normal reply).**
Should: still return the real answer if under timeout, not cut it off early.
If near the 2s filler threshold, play a filler clip first so the wait doesn't
feel broken.

**A3. MeloTTS worker process has crashed/isn't running.**
Should: `synthesize_speech()` raises clearly, server either refuses that
request with an honest error or (per current no-fallback design) fails loudly
at startup if it's down before any request comes in — never silently produce
no audio with a 200 OK.

**A4. Venue WiFi stalls a model download mid-session (confirmed real: HF's Xet
CDN, 0 bytes for 7+ minutes).**
Should: this only matters at setup time, not during live operation (models are
local once downloaded) — but setup docs must warn about it (`HF_HUB_DISABLE_XET=1`)
so it's not debugged live during a shift.

**A5. RAM pressure from an unrelated app (confirmed real: Docker's VM ate 8GB).**
Should: the harness can't fix this, but a slow/failing turn here should look
identical to A1/A2 to the worker — same timeout, same honest message, not a
different, confusing failure mode.

**A6. Background noise makes VAD fire on nothing (confirmed real: noise floor
jumped 2x between two test runs in the same room).**
Should: `MIN_UTTERANCE_S` discards short false triggers, and now logs *why*
("too short, ignored") instead of silently doing nothing — a worker shouldn't
wonder if the mic is broken.

**A7. Worker talks for 20+ seconds straight (long order description).**
Should: `MAX_UTTERANCE_S` safety cap ends the utterance and processes what's
there rather than buffering forever on a stuck VAD state.

## B. Order coordination (driver ↔ staff, the actual cleany24 use case)

**B8. Driver mentions "order 4521" for the first time.**
Should: create the order in `self.orders`, note whatever the driver says
(pickup, item count), no error for an unknown order — a new order is normal,
not a failure state.

**B9. Staff later asks about order 4521, an hour after the driver logged it.**
Should: surface what the driver already recorded ("Known so far on order
4521: picked up, 3 items") as context so staff doesn't have to re-ask the
driver. This is the actual point of the shared agent instance.

**B10. Two different orders mentioned in the same shift, back to back.**
Should: not mix up state between them — `current_order_id` updates per
mention, each order's status/flags stay isolated in `self.orders[order_id]`.

**B11. Order number misheard by STT (e.g. "4521" transcribed as "4621").**
Should: this creates a *new*, wrong order entry rather than updating the real
one — a real gap. Needs either a fuzzy-match against recent order IDs or a
confirmation step before committing to `self.orders`. Not currently handled;
flag as a known limitation, not a silent success.

**B12. Driver reports "picked up," staff later reports "ready," conflicting
status without an intermediate "at facility."**
Should: accept it (status is simply overwritten) rather than reject out of
being overly strict — real shifts skip steps in how they're reported even if
not in reality.

## C. Conversation quality / persona (worker-facing, not generic chat)

**C13. Worker says just "order 4521" with no question.**
Should: take the lead (per persona design) — don't just echo it back, ask or
state the one next relevant thing (what's in it, or its current status) rather
than waiting silently for a more specific question.

**C14. Worker corrects themselves mid-turn ("four shirts — no wait, five").**
Should: resolve to the final stated number, not the first one; `items_checked`
should reflect 5, not 4 or 9.

**C15. Worker reports damage: "there's a dent in the box."**
Should: acknowledge with empathy before moving on ("Ouch, let's flag that"),
log it via `flag_issue`/`update_order(..., flagged=...)`, and ask the ONE next
relevant thing — not a checklist of five follow-up questions at once.

**C16. Worker asks something totally out of domain ("what's the capital of
France").**
Should: answer briefly if it's genuinely harmless small talk, or redirect
gently back to the task — must NOT refuse robotically or hallucinate a
laundry-relevant non-answer just to stay on script.

**C17. Worker is silent for several seconds after the agent asks a direct
question.**
Should (client-side, in `live.py`): don't resend/re-ask automatically and spam
them — wait for the next detected utterance. A re-prompt-after-N-seconds
feature would need to be added deliberately, not as an accidental side effect
of a VAD bug.

**C18. Same question asked twice in a row by the worker (didn't hear the
answer).**
Should: notice it's a repeat (via conversation history) and maybe rephrase or
say "same as I said" rather than regenerating a completely different answer
that contradicts the first one.

**C19. Worker uses a name/location-specific detail ("the Millers' order").**
Should: treat the customer name as part of the order's identity in replies
("got it, Millers' order") — reinforces this is a specific job, not a generic
transaction, which matters for a small/local business like cleany24.

## D. Device/sensor context (phone-as-glasses stand-in)

**D20. Phone reports GPS location alongside a voice query.**
Should: fold it into a one-line context note for the LLM ("near X"), never
make it a hard requirement — missing location must not break a reply.

**D21. Phone camera frame request for a VLM "look" call, but VLM is unwired/down.**
Should: return a clear "vision isn't available right now" message instead of
hanging indefinitely waiting for a model that will never answer (matches
`agent.py`'s current `see()` behavior when `VLM_MODEL` is unset or down).

## E. Explicit tool use (web search)

**E22. Worker says "search for the Miller's address."**
Should: trigger `search_web()` only because of the explicit trigger phrase,
not for every mention of an address — local-first by design, search is the
deliberate exception, not the default path.

**E23. Web search times out (confirmed real risk: this venue's network).**
Should: `SEARCH_TIMEOUT_S` bounds it; on failure, continue the conversation
without the search result rather than blocking the whole turn on it.

## F. Multi-session / privacy

**F24. A new conversation starts (`reset()` called) after a previous
customer's order was discussed.**
Should: history clears. `self.orders` currently does NOT clear on reset —
real gap: an order dict surviving a reset could leak one customer's order
details into an unrelated later conversation if `reset()` is called between
customers but the process isn't restarted. Needs fixing: `reset()` should
clear `self.orders` too, or orders need their own TTL/lifecycle distinct from
conversation history.

## How to use this file
Scenarios with "real gap" / "not currently handled" (B11, F24) are the most
valuable to fix next — they're not hypothetical, they're missing behavior
found by writing out what SHOULD happen and checking it against the actual
code. Everything else here is confirmed-working behavior, documented so a
future change doesn't regress it silently.
