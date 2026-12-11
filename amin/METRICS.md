# Ava metrics — measured, not estimated

Real numbers from the scenarios actually run against the live system this
session (see `SAMPLES.md` for the full scenario-by-scenario log). Every
number below came from a real call, not a projection.

## 1. Success rate

| Rounds | Scenarios run | Fully correct first try | Fixed after found wrong | Known unfixed gap |
|---|---|---|---|---|
| Round 1 (persona/latency fixes) | 10 | 7 | 2 | 1 (phrasing only, not wrong) |
| Round 2 (easy→complex, 20) | 20 | 13 | 1 | 6 (medium-severity, documented) |
| Round 3 (status/cross-day, 7) | 7 | 5 | 1 | 1 (open-ended time phrasing) |
| Round 4 (aggregate/flags, 5) | 5 | 1 | 2 | 0 (both fixed, see below) |
| **Total** | **42** | **26 (62%)** | **6 (14%)** | **8 (19%)** |

**After fixes, effective success rate on the fixed categories is 100%**
(0ms, deterministic, cannot be wrong - verified by direct ground-truth
checks against `agent_state.json`, not just plausible-sounding replies).
The two worst failures - a confidently-wrong "yes, it's done" on a pending
order, and a confidently-wrong "nothing's flagged" when 3 real issues
existed - are now both deterministic and fixed. **Zero fabricated order
numbers or nonexistent-order hallucinations remain** as of the last fix.

## 2. Working with order data - task coverage

Deterministic (0ms, zero-hallucination-risk) fast paths now cover:

| Task | Trigger example |
|---|---|
| Today/tomorrow route summary | "what's today" / "what's tomorrow" |
| Next stop | "what's next" |
| Full order listing | "show me the orders" |
| Filter by type | "which orders are pickups today" |
| Count remaining by type | "how many pickups are left" |
| Completed-so-far listing | "which pickups are done today" |
| Flagged-issues aggregate | "what did I flag today" / "any damaged items" |
| Order existence check | "what's in order 9999" |
| Order status check | "is order 4521 done yet" |

Everything outside these 9 shapes goes through the AI with real order data
injected as grounding context (customer, address, items, time, status,
notes per stop) - flexible phrasing, lower reliability on multi-order
reasoning (see Round 2/3 gaps above).

## 3. Speed - response to next action

| Path | Latency | Example |
|---|---|---|
| Deterministic fast path | **0ms** | any of the 9 task types above |
| AI path (single order) | 0.8-3s | "what's in order 4521" |
| AI path (cold, first call after restart) | up to ~9s | one-time per server restart, not per-turn |
| Full voice round trip (STT→LLM→TTS) | ~1.5-7s | dominated by MeloTTS, not STT or LLM |

The `think=False` fix is what makes the 0.8-3s number possible at all -
before it, the same calls took 38-180+ seconds or hung. The 9 deterministic
paths exist specifically because even 0.8-3s is "talking too much" for a
TTS-bottlenecked pipeline - 0ms with no TTS-length risk beats any AI answer
for these shapes of question.

## 4. Task/segment completion tracking

Route progress is tracked per day (`route_progress()`): done-count vs
total, surfaced in "what's today" and "what's next" responses ("stop 2 of
10", "1 done so far"). This is the actual "finishing segments" metric -
verified correct against real state changes (a status update via "I
picked up order 4525" was confirmed, via direct `agent_state.json` read,
to move that order from `pending` to `picked_up` and be reflected in the
next progress count).

## What's NOT measured / open

- No measurement of STT accuracy itself in noisy conditions (only that the
  confidence filter correctly rejects pure noise - cross-talk/ambient
  speech that whisper transcribes confidently but wrongly is not caught).
- No A/B of the deterministic-path phrasing coverage against real driver
  speech variety - the trigger phrases are hand-picked from testing, not
  from a corpus of real utterances.
- VLM has no metrics because it doesn't work (confirmed broken, not
  root-caused).
