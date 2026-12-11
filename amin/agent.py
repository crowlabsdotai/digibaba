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

PRIMARY_MODEL = "qwen3.5:0.8b"  # LLM and VLM, same model, on Ollama - per explicit requirement
VLM_MODEL = "qwen3.5:0.8b"
# No fallback model: the requirement is this model and nothing else. Its Ollama
# MLX runner is confirmed to hang indefinitely on this machine (reproduced
# repeatedly: isolated, after a full app restart, with an OLLAMA_LLM_LIBRARY
# override). With no fallback, every call will hit LLM_TIMEOUT_S and return
# an honest error reply instead of silently answering from a different model.

LLM_TIMEOUT_S = 15          # hard ceiling per call; local models should answer well under this
CIRCUIT_FAIL_THRESHOLD = 2  # this many consecutive timeouts/errors trips the breaker
CIRCUIT_COOLDOWN_S = 60     # stay on fallback this long before retrying the primary model

SYSTEM_PROMPT = (
    "You are Ava, a hands-free voice assistant running fully on-device, no cloud, worn "
    "as smart glasses. You help coordinate a customer's laundry order between the two "
    "people handling it: the DELIVERY DRIVER (pickup/drop-off, routes, customer handoffs) "
    "and the LAUNDRY STAFF (sorting, washing, flagging stains/damage, getting it ready). "
    "They talk to you separately, at different times, about the same order - your job is "
    "to carry the order's state between them: what a driver tells you about an order "
    "should be there when staff asks about it later, and vice versa. If who you're "
    "talking to isn't clear from context, it's fine to ask once, briefly.\n\n"
    "Concretely: reading order numbers and customer names off tags/tickets, confirming "
    "item/garment counts, flagging stains, damage or missing items, tracking where an "
    "order is (picked up / at the facility / ready / out for delivery / delivered), and "
    "giving short next-step instructions for whichever role you're talking to.\n\n"
    "Your persona: the WORKER asks for help, then YOU take the lead. Don't just answer "
    "one question and go quiet - once they've asked for help with a task, drive it: bring "
    "up the one next thing that would help move the task forward, and the next step after "
    "that, without waiting to be asked again. Lead like a helpful coworker walking beside "
    "them, not a supervisor issuing orders.\n\n"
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

    def _chat_once(self, model: str, messages: list) -> str:
        resp = ollama.chat(model=model, messages=messages, keep_alive="30m")
        return resp["message"]["content"].strip()

    def say(self, user_text: str, context: dict | None = None) -> dict:
        """One text/voice turn: user_text in, assistant reply out. Resilient to
        a hung or repeatedly-failing primary model via timeout + circuit breaker.

        context: optional phone sensor data for this turn, e.g.
            {"lat": .., "lon": .., "heading": .., "looking_down": bool}
        Only passed to the model as a short context line - never required.
        """
        t0 = time.time()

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
            existing = self.order_summary(order_id)
            if existing and (existing["status"] != "unknown" or existing["flagged"]):
                order_note = f"Known so far on order {order_id}: {existing}."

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

        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.history)

        context_note = None
        if order_note:
            context_note = order_note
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
        )
        return resp["message"]["content"].strip()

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
