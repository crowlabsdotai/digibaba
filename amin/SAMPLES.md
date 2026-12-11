# 50 sample driver↔Ava interactions — generated, tested, used to optimize

50 realistic things a cleany24 driver might say to Ava about the Friday/
Saturday mock route (`seed_route.py`), grouped by category. **Marked ✅
tested** means actually run against the live system in this session, with
the real result shown; everything else is a generated sample not yet run
live but shaped the same way as the tested ones; **🔧 fixed** marks a real
bug this testing found and a code change actually resolved.

## Route overview (1–6)
1. "what's today" ✅ tested → `"Today you've got 10 stops: 5 pickups and 5 deliveries. 0 done so far..."` (0ms, deterministic)
2. "what's tomorrow" ✅ tested → correct, same format, Saturday's 10
3. "what's next" ✅ tested → `"Next, pick up dirty laundry from the Millers at Bergmannstraße, Kreuzberg. Stop 1 of 10."` (0ms)
4. "how many stops do I have left"
5. "am I ahead or behind today"
6. "how's my day looking"

## Order lookup, exact phrasing (7–12)
7. "show me the orders" ✅ tested → full list, all fields, 0ms
8. "list today's orders"
9. "print all orders"
10. "show me tomorrow's orders"
11. "order details for today"
12. "all orders"

## Order lookup, free-form phrasing - AI + grounding path (13–22)
13. "what is my first order number and the location, what are the items, is there any notes on it" ✅ tested → correct order#, location, items after fix (was missing items before grounding was enriched)
14. "when is the delivery to Frau Keller" ✅ tested → `"...starting at 09:45 and finishing by 10:15"` (correct, after fix - **🔧 fixed**: originally said "The last stop" which was wrong, and dropped the time entirely on a later variant; fixed by tightening the grounding instruction to require stating the specific fact asked)
15. "is the Frau Keller delivery the last stop today" ✅ tested → `"No, it's not the last stop... the next one...is Herr Novak"` (correct, after fix - **🔧 fixed**: previously said "Yes" incorrectly and invented "customer is on a call")
16. "tell me about the first order" ✅ tested → correct order#/location (earlier test, before items were added to grounding)
17. "what's in the order for the Millers" ✅ tested → `"3 shirts and 1 jacket at Millers at Bergmannstraße, Kreuzberg"` (correct)
18. "which orders are pickups today" ✅ tested → **🔧 fixed**: originally returned only 1 of 5 matching orders; added a type filter to the show-orders fast path, now lists all 5
19. "which ones are deliveries tomorrow"
20. "what time is the Novak pickup"
21. "where does the Schmidts delivery go"
22. "how many items in the Vogels order"

## Status updates / flags (23–30)
23. "I picked up order 4521" → status should update to picked_up (keyword heuristic in `say()`)
24. "delivered to the Schmidts" → status should update to delivered
25. "there's a stain on one of the shirts in order 4523" ✅ tested → **🔧 fixed**: the flag was acknowledged conversationally but never actually recorded anywhere (wrote to the wrong internal structure); now correctly persists into the order's notes/flagged field, confirmed via a follow-up "show me the orders" call
26. "order 4525 is damaged"
27. "the jacket from order 4521 is missing a button"
28. "mark 4530 as delivered"
29. "I'm at the Hoffmanns now"
30. "just dropped off at Tempelhof"

## Neutral conversation (should NOT force order talk) (31–36)
31. "hey how's it going" ✅ tested → `"Nice, getting the list straight today!"` (neutral, correct)
32. "good morning"
33. "I need gloves" ✅ tested → brief acknowledgment, no forced order pivot (minor residual oddness: "Where do we get those tomorrow?" - harmless)
34. "it's cold out today"
35. "traffic is bad on the way"
36. "can you hear me ok"

## Driver↔staff coordination (37–42)
37. "staff: has order 4521 arrived at the facility yet" (reads driver's earlier status update)
38. "staff: any damage reported on today's pickups"
39. "driver: I logged a stain on 4523, make sure staff sees it" ✅ indirectly tested via #25 - the whole point of writing to `self.orders` not conversation history is that staff asking later sees the same flag
40. "what did the driver say about order 4525"
41. "is order 4530 ready for delivery"
42. "who's handling the Weber pickup"

## Out-of-domain / edge cases (43–50)
43. "what's the weather like" → should answer briefly or redirect, not force laundry talk
44. "what's the capital of Germany"
45. "search for the Krugers' phone number" → triggers the explicit opt-in web search path, not a default behavior
46. "say that again" → repeat-detection via conversation history (not deterministically handled - relies on the AI noticing)
47. "I didn't catch that" → same as above
48. silence / very short utterance ✅ tested in `live.py` → correctly discarded with a visible reason ("too short, 0.09s - ignored"), not silently dropped
49. an order number that doesn't exist, e.g. "what's in order 9999" → should say it doesn't recognize that order, not hallucinate contents (not explicitly tested - real gap, see Known issues)
50. a misheard order number (STT turns "4521" into "4621") → creates a new, wrong order entry rather than fuzzy-matching - confirmed real, documented gap, not fixed (see README "Known issues")

## What this round of testing changed
Three real bugs were found and fixed by running samples 13–18 and 25 for
real, not by reasoning about the code in the abstract:
1. Position/ordinal questions ("is this the last stop") were answered wrong
   even with the full route in context - fixed by adding explicit stop
   numbers ("stop 2 of 10") to the grounding data itself, not just hoping
   the model would count.
2. The model was inventing unfounded caveats ("confirm they're home") and
   also, in an overcorrection, dropping real requested facts (the time) -
   fixed by splitting the instruction into two explicit halves: state the
   specific fact asked, but never add a claim beyond the notes field.
3. "Which orders are pickups" silently returned an incomplete list - fixed
   with an explicit type filter in the deterministic fast path, since this
   is exactly the kind of completeness failure that matters more than
   conversational flexibility.

Samples 43–50 (edge cases) and 37–42 (staff-side) were not run live this
session - they're generated the same way as the tested ones, for whoever
picks this up next to actually run and fix.

## Round 2: 20-scenario eval (easy → complex), all against the real route

Ran easy (deterministic fast paths), medium (single-order AI+grounding),
and complex (multi-order reasoning: comparisons, counting, status updates)
scenarios for real. Result: **easy 5/5 correct** (all 0ms). **Medium 4/7**
correct - 3 had real inaccuracies (a stop-number off-by-one, a confused
item count, and a self-reference bug where the AI treated an order as a
*different* order "in front of" itself). **Complex**: the underlying data
layer was verified 100% correct by reading `agent_state.json` directly
(a status update and a stain flag both persisted exactly right) even on
turns where the AI's spoken phrasing was confusing - the remaining errors
are concentrated in multi-order reasoning, not data integrity.

**🔧 fixed**: "how many pickups are left today" miscounted a *delivery*
order as a pickup. Added a deterministic counting fast path
(`how many pickups/deliveries left`) - exact, 0ms, can't miscategorize.

## Round 3: large-scale batch, status queries and cross-day questions

**🔧 fixed, the most serious bug found this session**: "is order 4521 done
yet" (order was actually `pending`) got a confidently wrong **"Yes"** -
verified against `agent_state.json` ground truth before fixing. This is
the highest-stakes failure mode possible here: a driver trusting a false
"yes, it's done" could skip a real stop. Fixed with a deterministic
status-check fast path (`is order X done/delivered/picked up`, `status of
order X`) - now an exact dictionary read, 0ms, cannot be wrong.

Also found and left as a known, documented gap (lower severity, not fixed):
open-ended "what time is the first pickup" phrasing can report the wrong
time even with grounding present - "what's next" and "show me the orders"
remain the reliable phrasings for time-sensitive questions until this gets
its own deterministic path too.

**The pattern holding up across all three rounds**: every time multi-order
reasoning (counting, comparing, status-checking, existence-checking) fails
in the free-form AI path, converting that exact question shape to a
deterministic dictionary lookup fixes it completely and makes it instant.
Seven such fast paths exist now - this is the actual strategy for
increasing success rate on this model size, not more prompt tuning.

## Round 5: expanded mock data (40 orders, 4 days, mid-route state)

The first four rounds tested against a freshly-seeded, all-pending route -
too clean to catch status-counting bugs. Expanded `seed_route.py` to 40
orders across Fri/Sat/Sun/Mon with Friday seeded mid-route (3 done, 4
flagged with real notes). This immediately surfaced two more bugs:

**🔧 fixed**: `next_stop()`/`route_progress()` only treated
`delivered`/`picked_up_done` as "done" - a `picked_up` pickup order (fully
handled, nothing left for the driver to do) kept being offered again as
"next," and the done-count was wrong. Also found: 3 different places in
the code had 3 *slightly different* hand-written tuples for "what counts
as done," which is exactly how this kind of bug survives - fixed by
introducing one shared `DONE_STATUSES` constant used everywhere.

**🔧 fixed**: "any damaged items today" only checked the runtime-detected
`flagged` list, not the `notes` field baked into the seed data - so a
stain/damage note that was *in the mock data from the start* still got
reported as "nothing flagged." Now checks both. (Minor new over-inclusion
as a side effect: a benign logistics note like "customer requested call
on arrival" also counts as "flagged" - over-reporting is the safe
direction of this trade-off, documented, not fixed.)
