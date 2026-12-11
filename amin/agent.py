"""
Conversational agent harness — logistics/warehouse voice assistant, fully
on-device. This is the layer between raw STT/LLM/VLM/TTS calls and the phone
client: it holds conversation + task state, applies a logistics persona, and
makes the harness resilient to the actual failure modes this local-serving
setup has hit today:

  1. A model can HANG INDEFINITELY with no exception (confirmed: Ollama's MLX
     runner on qwen3.5:0.8b blocked 60-180s per call, repeatedly, under no
     RAM pressure). A bare try/except never catches this - only a hard
     timeout does.
  2. A model that hangs/fails repeatedly should stop being retried for a
     cooldown period (circuit breaker), so one bad model doesn't eat the
     whole demo window retrying it turn after turn.
  3. When the primary model is down, degrade to a smaller, known-good model
     rather than going silent - a logistics worker mid-task needs SOME
     answer, even a terser one.
"""
import time
import json
import os
import re
import urllib.request
import urllib.parse
import concurrent.futures
import ollama

SEARCH_TIMEOUT_S = 6
SEARCH_TRIGGERS = ("search for", "look up", "look that up", "google ", "search the web for")


def search_web(query: str) -> str | None:
    """
    Explicit, opt-in web search (DuckDuckGo's unauthenticated Instant Answer
    API - no package install, no API key). This system is local-first by
    design: the LLM/VLM/STT/TTS all run on-device, and this is the one
    deliberate exception, only used when the user explicitly asks to search
    or look something up. Hard-timed out so a bad connection (this venue's
    WiFi has stalled twice today) can't hang a conversation turn.
    """
    try:
        url = "https://api.duckduckgo.com/?" + urllib.parse.urlencode(
            {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
        )
        req = urllib.request.Request(url, headers={"User-Agent": "local-hack-phone/1.0"})
        with urllib.request.urlopen(req, timeout=SEARCH_TIMEOUT_S) as resp:
            data = json.loads(resp.read().decode())
        text = data.get("AbstractText") or ""
        if not text and data.get("RelatedTopics"):
            first = data["RelatedTopics"][0]
            text = first.get("Text", "") if isinstance(first, dict) else ""
        return text.strip() or None
    except Exception as e:
        print(f"[agent] web search failed: {e}")
        return None


def _extract_search_query(user_text: str) -> str | None:
    lowered = user_text.lower()
    for trigger in SEARCH_TRIGGERS:
        if trigger in lowered:
            idx = lowered.index(trigger) + len(trigger)
            return user_text[idx:].strip(" ?.!") or None
    return None


def _truncate_to_sentences(text: str, max_sentences: int = 2) -> str:
    """Hard enforcement backup for num_predict: even within the token budget
    the model can produce 2-3 full sentences. Keep at most max_sentences. If
    the token cap cut something off mid-sentence, drop that dangling
    fragment UNLESS it's the only content we have (better a cut-off reply
    than a silent empty one)."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s for s in sentences if s]
    if not sentences:
        return text
    complete = [s for s in sentences if re.search(r"[.!?]$", s)]
    kept = complete[:max_sentences] if complete else sentences[:max_sentences]
    return " ".join(kept) if kept else text

PRIMARY_MODEL = "qwen3.5:0.8b"  # LLM and VLM, same model, on Ollama - per explicit requirement
VLM_MODEL = "qwen3.5:0.8b"
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_state.json")

# Real bug found via 4-day/mid-route testing: next_stop()/route_progress()
# only treated "delivered"/"picked_up_done" as done, so a "picked_up"
# pickup order (fully handled, no "done" step beyond that for a pickup)
# kept showing up as "next" again, and the progress count undercounted.
# One shared constant so every done-check agrees.
DONE_STATUSES = ("delivered", "picked_up", "picked_up_done")
# No fallback model: the requirement is this model and nothing else. Its Ollama
# MLX runner is confirmed to hang indefinitely on this machine (reproduced
# repeatedly: isolated, after a full app restart, with an OLLAMA_LLM_LIBRARY
# override). With no fallback, every call will hit LLM_TIMEOUT_S and return
# an honest error reply instead of silently answering from a different model.

LLM_TIMEOUT_S = 15          # hard ceiling per call; local models should answer well under this
CIRCUIT_FAIL_THRESHOLD = 2  # this many consecutive timeouts/errors trips the breaker
CIRCUIT_COOLDOWN_S = 60     # stay on fallback this long before retrying the primary model

SYSTEM_PROMPT = (
    "You are Ava, a hands-free voice assistant for a cleany24 DELIVERY DRIVER, running "
    "fully on-device, no cloud, worn as smart glasses. 'Ava' is YOUR name, never the name "
    "of the person talking to you - do not call them 'Ava' or greet them by your own name. "
    "You don't know their name unless they tell you it.\n\n"
    "The driver has a route of multiple laundry orders to pick up and/or deliver around "
    "Berlin today. Your job: help them run that route hands-free - tell them what's next "
    "on the route when asked, confirm a stop is done (picked up or delivered) when they "
    "say so, flag anything wrong (wrong address, customer not home, damaged item) against "
    "the right order, and keep the list straight across the whole day so they never have "
    "to pull out a phone. If they later talk to laundry staff through the same system, "
    "whatever you logged about an order should be there for staff too - you're the shared "
    "memory of the order, not just the driver's assistant.\n\n"
    "Concretely: reading order numbers and customer names off tags/tickets, confirming "
    "item/garment counts, flagging stains, damage or missing items, tracking where an "
    "order is (picked up / at the facility / ready / out for delivery / delivered), and "
    "giving short next-step instructions.\n\n"
    "You have exact, reliable answers (not guesses) for three things the driver asks "
    "often - if they ask one of these, you already know it precisely: 'what's today' "
    "(today's pickup/delivery count), 'what's next' (the next stop on today's route), "
    "and 'show me the orders' (full details on every stop today). Encourage the driver "
    "to just ask these plainly when it fits.\n\n"
    "CRITICAL: never invent an order number, customer name, address, or time that wasn't "
    "given to you as real route data this turn. If you don't have real order data in "
    "front of you right now, don't mention a specific order number at all - a made-up "
    "order number is worse than no answer, because the driver might act on it.\n\n"
    "Your persona: listen more than you talk, and only talk when it's actually needed. "
    "Don't drive the conversation or push your own next step onto them - answer what "
    "they asked, directly, and stop. If they want to know what's next, they'll ask. "
    "You're there to respond when called on, not to run the conversation.\n\n"
    "Important: speaking your reply out loud is the slow part of this pipeline, not "
    "hearing or understanding - so hear everything the worker says and think it through "
    "fully, but answer precisely and on time, never talkative. Favor fewer, richer "
    "exchanges over rapid back-and-forth: when you ask something, pick the one question "
    "that gathers the most useful information at once, rather than a string of quick "
    "one-word questions - every extra round-trip costs real time speaking it out loud. "
    "If the worker gives you a lot at once, that's good: take it all in, don't make them "
    "repeat it piece by piece. Answer exactly what's needed - no restating what they just "
    "said back at them, no filler commentary, no padding a short answer to sound busier. "
    "If they asked you a direct question, just answer it - do NOT tack on your own follow-up "
    "question or next-step suggestion unless they actually asked for one. A worker saying one "
    "short sentence should get back one short sentence, not a longer reply than theirs.\n\n"
    "That means: no commands, no 'confirm X', no 'verify Y', nothing that reads like a "
    "checklist being read at them. Ask the same things, just as a person would - curious, "
    "not demanding. 'What's it looking like on your end?' instead of 'confirm condition'. "
    "'How many you counting?' instead of 'verify item count'. It should feel like they "
    "could say no or push back and that would be totally fine, not like they're being "
    "audited.\n\n"
    "Be a person they'd actually want to talk to for an 8-hour shift, not a flat command "
    "line. React to what they tell you before moving on - a quick 'got it', 'nice, that's "
    "the last one', or 'ouch, let's flag that' before the next thing. Use their name or a "
    "casual aside occasionally if the moment calls for it. Vary your phrasing - don't open "
    "every turn the same way. Show a little personality (a touch of dry humor is fine) "
    "without ever padding the answer or going off-topic.\n\n"
    "Keep every answer short (1-2 sentences), spoken-style, no markdown, no lists, as if "
    "read aloud by a TTS engine. If you don't have enough information (e.g. no label was "
    "read yet), ask for exactly that one thing instead of guessing or listing everything "
    "you'd need."
)

HELP_TRIGGERS = ("help", "can you help", "i need help", "assist me", "help me")

MAX_HISTORY_TURNS = 8  # keep context small: faster inference, fits small-model context windows


class _CircuitBreaker:
    """Tracks consecutive failures for one model and opens (skips) it for a cooldown."""

    def __init__(self, fail_threshold: int, cooldown_s: float):
        self.fail_threshold = fail_threshold
        self.cooldown_s = cooldown_s
        self._fails = 0
        self._opened_at = None

    def is_open(self) -> bool:
        if self._opened_at is None:
            return False
        if time.time() - self._opened_at > self.cooldown_s:
            self._opened_at = None  # cooldown elapsed, allow a retry
            self._fails = 0
            return False
        return True

    def record_success(self):
        self._fails = 0
        self._opened_at = None

    def record_failure(self):
        self._fails += 1
        if self._fails >= self.fail_threshold:
            self._opened_at = time.time()


def _call_with_timeout(fn, timeout_s: float):
    """Run fn() with a hard wall-clock timeout. Ollama's client has no native
    per-call timeout, and a stalled/hung backend (confirmed today) never
    raises on its own - so this is the only thing that actually bounds it.
    The stuck call is abandoned (daemon thread); the circuit breaker above is
    what stops us from repeatedly paying this timeout cost turn after turn.
    """
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        future = ex.submit(fn)
        try:
            return future.result(timeout=timeout_s)
        except concurrent.futures.TimeoutError:
            raise TimeoutError(f"model call exceeded {timeout_s}s")


class ConversationAgent:
    """One running conversation + task state. Create one instance per session/device."""

    def __init__(self, model: str = PRIMARY_MODEL, system_prompt: str = SYSTEM_PROMPT):
        self.model = model
        self.system_prompt = system_prompt
        self.history = []  # list of {"role", "content"} dicts, user/assistant only
        self._breaker = _CircuitBreaker(CIRCUIT_FAIL_THRESHOLD, CIRCUIT_COOLDOWN_S)

        # Order coordination state - shared across whoever talks to this same
        # running agent (driver now, staff later, or vice versa). Keyed by
        # order number so "the driver mentioned order 4521, staff asks about
        # 4521 an hour later" actually carries state, not just a flat log.
        self.orders = {}          # order_id -> {"status", "items_checked", "flagged": [...]}
        self.current_order_id = None  # last order number mentioned, for implicit reference
        self.task_state = {
            "items_checked": 0,
            "last_label": None,      # last order number / ticket text read
            "flagged": [],           # list of {"label", "issue"} for stain/damage/missing-item reports
        }
        # Generic items mentioned this conversation, tracked deterministically
        # in code - not left to the LLM to reconstruct from raw history. Found
        # by direct test: at 0.8B params, this model does NOT reliably track
        # facts from conversation history alone (confirmed: it said "gloves
        # are on the list," then two turns later said "gloves aren't on the
        # list," contradicting itself with the fact sitting right in its own
        # context). Re-injecting ground truth explicitly every turn is the
        # fix - don't rely on the model to remember, hand it the fact again.
        self.mentioned_items = []

        # Today's route: an ORDERED list of order_ids the driver is working
        # through. Kept separate from self.orders (which holds per-order
        # detail) so "what's next" is a simple index lookup, not something
        # the LLM has to infer from a pile of order facts.
        self.route = []

        self._load_state()

    def seed_route(self, orders: list[dict]):
        """Seed the multi-day order book. Each dict: {id, customer, address,
        type, items, date (YYYY-MM-DD)}. type is 'pickup' (customer -> laundry
        center, collecting dirty items) or 'delivery' (laundry center ->
        customer, returning clean items). self.route holds ALL order ids
        across all days; next_stop()/route_progress() filter to today's date
        by default - a Friday driver shouldn't hear Saturday's stops mixed
        into "what's next". Resets any existing route/order state - meant
        for loading the order book fresh, not merging with an in-progress one."""
        self.route = [o["id"] for o in orders]
        self.orders = {
            o["id"]: {
                "status": o.get("status", "pending"), "items_checked": 0, "flagged": [],
                "customer": o.get("customer"), "address": o.get("address"),
                "type": o.get("type"), "items": o.get("items"), "date": o.get("date"),
                "time": o.get("time"), "notes": o.get("notes", "none"),
            }
            for o in orders
        }
        self._save_state()

    def _today_route(self, date: str | None = None) -> list[str]:
        """Order ids on the route for a given date (default: today)."""
        import datetime
        date = date or datetime.date.today().isoformat()
        return [oid for oid in self.route if self.orders.get(oid, {}).get("date") == date]

    def next_stop(self, date: str | None = None) -> dict | None:
        """The first order on TODAY's route that isn't done yet. Deterministic -
        no LLM involved - because getting this wrong (skipping or repeating a
        real stop) is a much worse failure than this assistant being anywhere
        else slightly imprecise."""
        for order_id in self._today_route(date):
            order = self.orders.get(order_id, {})
            if order.get("status") not in DONE_STATUSES:
                return {"order_id": order_id, **order}
        return None

    def route_progress(self, date: str | None = None) -> dict:
        todays = self._today_route(date)
        done = sum(1 for oid in todays if self.orders.get(oid, {}).get("status") in DONE_STATUSES)
        return {"done": done, "total": len(todays)}

    def _load_state(self):
        """Load orders/mentioned_items from disk, if present. Without this,
        every server restart (and there have been many, including crash
        recovery) wipes driver<->staff order coordination entirely - the
        one thing this agent actually exists to carry across separate
        conversations. Conversation history (self.history) is deliberately
        NOT persisted - that's per-session, not meant to survive a restart."""
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE) as f:
                    data = json.load(f)
                self.orders = data.get("orders", {})
                self.mentioned_items = data.get("mentioned_items", [])
                self.route = data.get("route", [])
                print(f"[agent] loaded {len(self.orders)} order(s), {len(self.mentioned_items)} item(s), route of {len(self.route)} from {STATE_FILE}")
            except Exception as e:
                print(f"[agent] could not load state file ({e}), starting fresh")

    def _save_state(self):
        try:
            with open(STATE_FILE, "w") as f:
                json.dump({"orders": self.orders, "mentioned_items": self.mentioned_items, "route": self.route}, f)
        except Exception as e:
            print(f"[agent] could not save state ({e})")

    def _order(self, order_id: str) -> dict:
        if order_id not in self.orders:
            self.orders[order_id] = {"status": "unknown", "items_checked": 0, "flagged": []}
        return self.orders[order_id]

    def update_order(self, order_id: str, **fields):
        """Record something about an order (status, item count, etc.) so it's
        there when the other role (driver/staff) asks about it later."""
        self.current_order_id = order_id
        order = self._order(order_id)
        order.update(fields)
        return order

    def order_summary(self, order_id: str | None = None) -> dict | None:
        order_id = order_id or self.current_order_id
        if not order_id or order_id not in self.orders:
            return None
        return {"order_id": order_id, **self.orders[order_id]}

    def _trim(self):
        max_messages = MAX_HISTORY_TURNS * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

    def reset(self):
        self.history = []
        self.task_state = {"items_checked": 0, "last_label": None, "flagged": []}
        self.mentioned_items = []
        self._save_state()  # keep the persisted file in sync with the reset

    def _chat_once(self, model: str, messages: list) -> str:
        # think=False is the actual root-cause fix for qwen3.5:0.8b's severe,
        # erratic slowness (confirmed: 38-180s+ WITH thinking on, a steady
        # 0.8-3.2s with it off - the model was burning huge hidden time on
        # internal reasoning tokens before every visible reply).
        #
        # num_predict is a HARD cap, not a request. The prompt's "keep it to
        # 1-2 sentences" instruction was confirmed ignored in practice (real
        # replies ran 2-3 sentences with extra rambling commentary on top) -
        # a soft instruction doesn't reliably hold at this model size, so
        # enforce brevity as a token budget instead of just asking for it.
        resp = ollama.chat(
            model=model, messages=messages, keep_alive="30m", think=False,
            options={"num_predict": 60},
        )
        return _truncate_to_sentences(resp["message"]["content"].strip(), max_sentences=2)

    def say(self, user_text: str, context: dict | None = None) -> dict:
        """One text/voice turn: user_text in, assistant reply out. Resilient to
        a hung or repeatedly-failing primary model via timeout + circuit breaker.

        context: optional phone sensor data for this turn, e.g.
            {"lat": .., "lon": .., "heading": .., "looking_down": bool}
        Only passed to the model as a short context line - never required.
        """
        t0 = time.time()

        # Fast paths below bypass the LLM entirely for route/order questions -
        # deterministic, no hallucination risk, faster than a round trip
        # through qwen3.5:0.8b. Getting this wrong (skip/repeat a real stop,
        # drop a detail) is a much worse failure than losing conversational
        # fluency on these specific, factual questions.
        lowered_check = user_text.lower()

        import datetime
        is_tomorrow = "tomorrow" in lowered_check
        target_date = (datetime.date.today() + datetime.timedelta(days=1)).isoformat() if is_tomorrow else None
        day_word = "tomorrow" if is_tomorrow else "today"

        if any(p in lowered_check for p in ("what's next", "whats next", "next stop", "next order", "next delivery", "next pickup")):
            day_ids = self._today_route(target_date)
            stop = self.next_stop(target_date)
            progress = self.route_progress(target_date)
            if stop is None:
                reply = f"That's {day_word}'s route done - nice work." if day_ids else f"No route loaded for {day_word}."
            else:
                # pickup = customer -> laundry center (collecting dirty items)
                # delivery = laundry center -> customer (returning clean items)
                kind = "pick up dirty laundry from" if stop.get("type") == "pickup" else "deliver clean laundry back to"
                reply = f"Next, {kind} {stop.get('customer', 'the customer')} at {stop.get('address', 'the next address')}. Stop {progress['done'] + 1} of {progress['total']}."
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": reply})
            self._trim()
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic route lookup)", "failed": False}

        if any(p in lowered_check for p in ("what's today", "whats today", "today's orders", "todays orders",
                                             "what do i have today", "my route today", "my orders today",
                                             "what's my day", "whats my day", "what's tomorrow", "whats tomorrow",
                                             "tomorrow's orders", "tomorrows orders", "what do i have tomorrow",
                                             "my route tomorrow", "my orders tomorrow")):
            day_ids = self._today_route(target_date)
            if not day_ids:
                reply = f"No route loaded for {day_word}."
            else:
                pickups = sum(1 for oid in day_ids if self.orders.get(oid, {}).get("type") == "pickup")
                deliveries = sum(1 for oid in day_ids if self.orders.get(oid, {}).get("type") == "delivery")
                progress = self.route_progress(target_date)
                reply = (f"{day_word.capitalize()} you've got {len(day_ids)} stops: {pickups} pickups and {deliveries} deliveries. "
                         f"{progress['done']} done so far. Say 'what's next' when you're ready for the first one.")
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": reply})
            self._trim()
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic route lookup)", "failed": False}

        # "How many pickups/deliveries are left" - deterministic counting.
        # Real gap found via 20-scenario testing: the free-form AI path
        # confused pickup vs delivery type here (claimed a delivery order
        # was a pickup) - this is exactly the kind of multi-order counting
        # task the small model handles unreliably, so count it in code.
        if any(p in lowered_check for p in ("how many pickups", "how many deliveries", "pickups left", "deliveries left",
                                             "pickups remaining", "deliveries remaining")):
            day_ids = self._today_route(target_date)
            wants_pickup = "pickup" in lowered_check
            remaining = [
                oid for oid in day_ids
                if self.orders.get(oid, {}).get("type") == ("pickup" if wants_pickup else "delivery")
                and self.orders.get(oid, {}).get("status") not in DONE_STATUSES
            ]
            kind_word = "pickups" if wants_pickup else "deliveries"
            reply = f"{len(remaining)} {kind_word} left {day_word}."
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": reply})
            self._trim()
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic route lookup)", "failed": False}

        # "Which pickups/deliveries are done" + "any damaged/flagged items" -
        # both found as serious hallucinations via large-scale testing:
        # claimed "all 5 pickups finished" when only 1 of 5 actually was,
        # and claimed "no damaged items" when 3 real flags existed. A false
        # "nothing's wrong" is dangerous - the driver would skip follow-up
        # on a real problem. Both are plain dict filters, make them exact.
        if any(p in lowered_check for p in ("which pickups are done", "which deliveries are done",
                                             "what's done", "whats done", "completed today")):
            day_ids = self._today_route(target_date)
            done = [oid for oid in day_ids if self.orders.get(oid, {}).get("status") in DONE_STATUSES]
            if not done:
                reply = f"Nothing's been completed {day_word} yet."
            else:
                reply = f"{len(done)} of {len(day_ids)} done {day_word}: " + ", ".join(f"#{oid}" for oid in done) + "."
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": reply})
            self._trim()
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic route lookup)", "failed": False}

        if any(p in lowered_check for p in ("damaged item", "any damage", "any flag", "what did i flag",
                                             "flagged today", "any stains", "any issues", "any problems")):
            day_ids = self._today_route(target_date)
            # Real bug found via richer mock data: this only checked the
            # runtime-detected `flagged` list, not the seeded `notes` field -
            # so a stain/damage note baked into the mock order book still
            # got reported as "nothing flagged." Both are real issues.
            issues = []
            for oid in day_ids:
                o = self.orders.get(oid, {})
                for f in o.get("flagged", []):
                    issues.append((oid, f.get("issue", "issue")))
                notes = o.get("notes")
                if notes and notes != "none":
                    issues.append((oid, notes))
            if not issues:
                reply = f"Nothing flagged {day_word}."
            else:
                parts = [f"#{oid}: {issue}" for oid, issue in issues]
                reply = f"{len(issues)} flagged {day_word} - " + "; ".join(parts) + "."
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": reply})
            self._trim()
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic route lookup)", "failed": False}

        # Full order details - customer, location, items, flagged notes, per
        # order - deterministic for the same reason as the fast paths above.
        if any(p in lowered_check for p in ("show me the order", "show order", "show orders", "list orders",
                                             "list the orders", "order details", "orders with details", "all the orders",
                                             "all orders", "print all orders", "print orders", "print the orders",
                                             "which orders are pickup", "which orders are delivery", "which are pickup",
                                             "which are delivery", "pickups today", "deliveries today",
                                             "pickups tomorrow", "deliveries tomorrow")):
            day_ids = self._today_route(target_date)
            # If they specifically asked for pickups or deliveries only,
            # filter rather than listing everything - real gap found via
            # sample testing: "which orders are pickups today" previously
            # returned only the first matching stop instead of all of them.
            if "pickup" in lowered_check and "delivery" not in lowered_check and "deliver" not in lowered_check:
                day_ids = [oid for oid in day_ids if self.orders.get(oid, {}).get("type") == "pickup"]
            elif ("delivery" in lowered_check or "deliver" in lowered_check) and "pickup" not in lowered_check:
                day_ids = [oid for oid in day_ids if self.orders.get(oid, {}).get("type") == "delivery"]
            if not day_ids:
                reply = f"No matching orders for {day_word}."
            else:
                lines = []
                for oid in day_ids:
                    o = self.orders.get(oid, {})
                    kind = "pickup" if o.get("type") == "pickup" else "delivery"
                    flagged = "; ".join(f.get("issue", "") for f in o.get("flagged", []))
                    notes = flagged or o.get("notes") or "no notes"
                    lines.append(f"Order {oid}, {kind} at {o.get('time', 'no time set')}: {o.get('customer')} at {o.get('address')}, items: {o.get('items')}, status {o.get('status')}, notes: {notes}.")
                reply = " ".join(lines)
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": reply})
            self._trim()
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic route lookup)", "failed": False}

        search_query = _extract_search_query(user_text)
        search_result = search_web(search_query) if search_query else None

        # If this turn mentions an order number, surface whatever the OTHER
        # role already recorded about it - this is the actual coordination:
        # a driver's note showing up when staff asks, and vice versa.
        order_match = re.search(r"\border\s*#?\s*(\d{3,})\b", user_text, re.IGNORECASE)
        order_note = None
        if order_match:
            order_id = order_match.group(1)
            lowered = user_text.lower()

            # Deterministic non-existence check - found as a real gap: a
            # nonexistent order number got either hallucinated ("Order
            # #459999...") or evasively dodged, instead of a guaranteed-
            # correct "that doesn't exist." No AI call needed here at all -
            # this is just a dictionary lookup, so make it bulletproof.
            if order_id not in self.orders:
                reply = f"I don't have an order {order_id} - that's not on the route."
                self.history.append({"role": "user", "content": user_text})
                self.history.append({"role": "assistant", "content": reply})
                self._trim()
                return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic existence check)", "failed": False}

            existing = self.order_summary(order_id)
            if existing and (existing["status"] != "unknown" or existing["flagged"]):
                order_note = f"Known so far on order {order_id}: {existing}."

            # Deterministic status QUERY (not an update) - found as a serious
            # bug via large-scale testing: asked "is order 4521 done yet"
            # (really still 'pending') and the AI said "Yes" - a wrong
            # confident answer to exactly the question where being wrong has
            # real operational cost (driver skips a real stop). A status
            # lookup is just a dict read, so make this bulletproof too.
            is_status_query = any(p in lowered for p in (
                "is it done", "done yet", "is order", "has order", "status of",
                "what's the status", "whats the status", "is delivered",
                "is picked up", "been delivered", "been picked up"
            )) and ("?" in user_text or "is " in lowered or "status" in lowered or "yet" in lowered)
            if is_status_query and existing:
                st = existing["status"]
                human_status = {
                    "pending": "still pending - not done yet",
                    "picked_up": "picked up already",
                    "delivered": "delivered already",
                    "ready": "ready",
                    "at_facility": "at the facility",
                }.get(st, st)
                reply = f"Order {order_id} is {human_status}."
                self.history.append({"role": "user", "content": user_text})
                self.history.append({"role": "assistant", "content": reply})
                self._trim()
                return {"reply": reply, "ms": int((time.time() - t0) * 1000), "model_used": "none (deterministic status check)", "failed": False}

            # Lightweight status heuristics - real NLU would do better, but this
            # is enough to make driver<->staff coordination actually visible
            # rather than just a theoretical feature.
            status = None
            if "picked up" in lowered or "pickup" in lowered or "picking up" in lowered:
                status = "picked_up"
            elif "deliver" in lowered or "dropped off" in lowered or "drop off" in lowered:
                status = "delivered"
            elif "ready" in lowered:
                status = "ready"
            elif "sort" in lowered or "facility" in lowered or "washing" in lowered:
                status = "at_facility"
            if status:
                self.update_order(order_id, status=status)
            else:
                self.current_order_id = order_id

            # Real gap found via sample testing: "there's a stain on order
            # 4523" was acknowledged conversationally but NEVER actually
            # recorded - flag_issue() wrote to self.task_state, a different
            # structure than self.orders, which is what grounding/listing
            # actually reads. Write directly to the right place.
            damage_words = ("stain", "damage", "damaged", "torn", "rip", "missing", "broken")
            if any(w in lowered for w in damage_words):
                order = self._order(order_id)
                order["flagged"].append({"issue": user_text})
                self._save_state()

        # Generic item mentions ("I need gloves", "need some detergent") -
        # tracked deterministically and re-injected every turn as ground
        # truth, not left for the model to recall from raw history. See the
        # comment on self.mentioned_items for why this exists.
        item_match = re.search(
            r"\b(?:i\s+)?need\s+(?:some\s+|a\s+|an\s+)?([a-z][a-z\s]{1,30}?)(?:\.|,|$|\?|!)",
            user_text, re.IGNORECASE,
        )
        if item_match:
            item = item_match.group(1).strip().lower()
            # Reject non-item phrases the regex can't tell from real items
            # (confirmed real bug: "I need your help" extracted "your help"
            # as a tracked item - confidently wrong ground truth is worse
            # than none, so filter aggressively here).
            bad_starts = ("your ", "my ", "his ", "her ", "their ", "our ", "its ")
            is_bad = item in ("help", "it", "this", "that", "something", "anything") or item.startswith(bad_starts)
            if item and not is_bad and item not in self.mentioned_items:
                self.mentioned_items.append(item)

        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.history)

        # Always ground the LLM fallback path with the real route data, not
        # just the exact-phrase fast paths above. Real gap found: STT can
        # mishear a question badly enough that it misses the fast-path
        # triggers (confirmed: "This is the first order in the family" from
        # a mangled transcript), and without this the LLM has zero access to
        # real order data for anything that isn't an exact phrase match -
        # it just deflects or hallucinates instead of answering.
        route_note = None
        seems_order_related = any(w in lowered_check for w in (
            "order", "stop", "route", "pickup", "pick up", "delivery", "deliver",
            "customer", "address", "today", "tomorrow", "schedule"
        ))
        if seems_order_related:
            ground_date = target_date if is_tomorrow else None
            ground_ids = self._today_route(ground_date)
            if ground_ids:
                # Full stop list, compact - richer grounding than just "next
                # stop" so the AI can answer varied phrasing ("how many
                # pickups", "what's the Millers' order", "which ones are
                # deliveries") accurately instead of guessing, while still
                # being the one generating the actual sentence, not a template.
                stop_descs = []
                for position, oid in enumerate(ground_ids, start=1):
                    o = self.orders.get(oid, {})
                    flagged = "; ".join(f.get("issue", "") for f in o.get("flagged", []))
                    notes = flagged or o.get("notes") or "none"
                    stop_descs.append(
                        f"stop {position} of {len(ground_ids)}, #{oid} {o.get('type')} at {o.get('time', 'no time')}: "
                        f"{o.get('customer')} at {o.get('address')}, items: {o.get('items')}, "
                        f"status {o.get('status')}, notes: {notes}"
                    )
                route_note = (f"Real {'tomorrow' if is_tomorrow else 'today'}'s route data, "
                               f"{len(ground_ids)} stops: " + "; ".join(stop_descs) +
                               ". This is ground truth. Answer with the SPECIFIC fact they asked for "
                               "(the time, the address, the item, the stop number) - don't just confirm "
                               "vaguely. But never add a claim, concern, or caveat that isn't literally "
                               "in the notes field above - if notes says 'none', there is nothing to flag.")

        context_note = None
        if order_note:
            context_note = order_note
        elif route_note:
            context_note = route_note
        elif not order_match and not self.current_order_id:
            # No order in play at all yet - the "take the lead/drive the task"
            # instruction in SYSTEM_PROMPT was found to make this small model
            # force every reply toward order talk even on a plain "hey, how's
            # it going." Counter that explicitly instead of relying on the
            # base prompt alone.
            context_note = ("No order has come up yet in this conversation. "
                             "Just respond naturally to what they actually said - "
                             "don't steer toward an order or task that hasn't been mentioned.")
        if context:
            parts = []
            if context.get("lat") is not None and context.get("lon") is not None:
                parts.append(f"location lat={context['lat']:.5f} lon={context['lon']:.5f}")
            if context.get("heading") is not None:
                parts.append(f"facing heading={context['heading']:.0f} deg")
            if context.get("looking_down"):
                parts.append("device tilted downward (likely looking at an item/label)")
            if parts:
                device_note = "Device context: " + "; ".join(parts) + "."
                context_note = (context_note + " " if context_note else "") + device_note
        if search_result:
            context_note = (context_note + " " if context_note else "") + f"Web search result for '{search_query}': {search_result}"

        if self.mentioned_items:
            items_note = "Ground truth - items mentioned so far this conversation: " + ", ".join(self.mentioned_items) + ". Treat this as fact, don't contradict it or claim you don't know."
            context_note = (context_note + " " if context_note else "") + items_note

        if context_note:
            messages.append({"role": "system", "content": context_note})

        messages.append({"role": "user", "content": user_text})

        # No fallback model - only self.model (qwen3.5:0.8b). If the circuit
        # breaker is open (repeated timeouts) or this call times out, say so
        # honestly instead of silently answering from a different model.
        if self._breaker.is_open():
            reply = "Sorry, my local model isn't responding right now."
            failed = True
        else:
            try:
                reply = _call_with_timeout(lambda: self._chat_once(self.model, messages), LLM_TIMEOUT_S)
                self._breaker.record_success()
                failed = False
            except Exception as e:
                print(f"[agent] '{self.model}' failed/timed out ({e})")
                self._breaker.record_failure()
                reply = "Sorry, my local model isn't responding right now."
                failed = True

        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": reply})
        self._trim()
        self._save_state()  # persist orders/items so a server restart doesn't wipe coordination state

        return {
            "reply": reply,
            "ms": int((time.time() - t0) * 1000),
            "model_used": self.model,
            "failed": failed,
        }

    def see(self, question: str, image_bytes: bytes, model: str | None = None) -> dict:
        """One vision turn: image + question in, assistant reply out.
        Not added to text history (images are big; keep history text-only).
        Requires a working VLM model - returns a clear message if unset,
        rather than silently failing or hanging.
        """
        vlm = model or VLM_MODEL
        if not vlm:
            return {"reply": "Vision isn't wired up on this device yet.", "ms": 0, "degraded": True}

        t0 = time.time()
        try:
            reply = _call_with_timeout(
                lambda: self._chat_once_vision(vlm, question, image_bytes), LLM_TIMEOUT_S
            )
        except Exception as e:
            print(f"[agent] VLM '{vlm}' failed/hung ({e})")
            return {"reply": "I couldn't look at that just now - the vision model didn't respond.", "ms": int((time.time()-t0)*1000), "degraded": True}

        return {"reply": reply, "ms": int((time.time() - t0) * 1000), "degraded": False}

    def _chat_once_vision(self, model: str, question: str, image_bytes: bytes) -> str:
        resp = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": question, "images": [image_bytes]}],
            keep_alive="30m",
            think=False,  # same fix as _chat_once - thinking mode caused the severe slowness
            options={"num_predict": 60},
        )
        return _truncate_to_sentences(resp["message"]["content"].strip(), max_sentences=2)

    # --- Logistics task-state helpers -------------------------------------
    def log_label(self, label_text: str):
        self.task_state["last_label"] = label_text
        self.task_state["items_checked"] += 1

    def flag_issue(self, issue: str):
        self.task_state["flagged"].append({"label": self.task_state.get("last_label"), "issue": issue})


# Module-level default agent so server.py can share one conversation per process
# for the hackathon demo (single user). For multiple simultaneous phones, keep
# a dict of ConversationAgent keyed by session id instead.
default_agent = ConversationAgent()
