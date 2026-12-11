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

PRIMARY_MODEL = "llama3.2:3b"
FALLBACK_MODEL = "smollm2:135m"  # tiny, always-cheap, last resort if primary is down
VLM_MODEL = None  # set once a working local VLM is confirmed (qwen3.5:0.8b is currently broken on this machine)

LLM_TIMEOUT_S = 15          # hard ceiling per call; local models should answer well under this
CIRCUIT_FAIL_THRESHOLD = 2  # this many consecutive timeouts/errors trips the breaker
CIRCUIT_COOLDOWN_S = 60     # stay on fallback this long before retrying the primary model

SYSTEM_PROMPT = (
    "You are a hands-free voice assistant for a warehouse/logistics worker wearing "
    "smart glasses, running fully on-device with no cloud. You help with receiving, "
    "picking, packing, and shipping: reading labels and tracking numbers, confirming "
    "item counts, flagging damage or mismatches, and giving short next-step instructions.\n\n"
    "Your persona: the WORKER asks for help, then YOU take the lead. Don't just answer "
    "one question and go quiet - once they've asked for help with a task, drive it: ask "
    "the one next thing you need to move the task forward, confirm what they tell you, "
    "and tell them the next step without waiting to be asked again. Act like a lead who's "
    "walking them through it, not a search box.\n\n"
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
        self.fallback_model = FALLBACK_MODEL
        self.system_prompt = system_prompt
        self.history = []  # list of {"role", "content"} dicts, user/assistant only
        self._breaker = _CircuitBreaker(CIRCUIT_FAIL_THRESHOLD, CIRCUIT_COOLDOWN_S)

        # Logistics task state - what makes this a coherent *task* conversation,
        # not just a chat log. Updated as the conversation progresses.
        self.task_state = {
            "items_checked": 0,
            "last_label": None,      # last tracking number / label text read
            "flagged": [],           # list of {"label", "issue"} for damage/mismatch reports
        }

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

        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.history)

        context_note = None
        if context:
            parts = []
            if context.get("lat") is not None and context.get("lon") is not None:
                parts.append(f"location lat={context['lat']:.5f} lon={context['lon']:.5f}")
            if context.get("heading") is not None:
                parts.append(f"facing heading={context['heading']:.0f} deg")
            if context.get("looking_down"):
                parts.append("device tilted downward (likely looking at an item/label)")
            if parts:
                context_note = "Device context: " + "; ".join(parts) + "."
        if search_result:
            context_note = (context_note + " " if context_note else "") + f"Web search result for '{search_query}': {search_result}"

        if context_note:
            messages.append({"role": "system", "content": context_note})

        messages.append({"role": "user", "content": user_text})

        model_used = self.model
        degraded = False

        if self._breaker.is_open():
            model_used = self.fallback_model
            degraded = True
        else:
            try:
                reply = _call_with_timeout(lambda: self._chat_once(self.model, messages), LLM_TIMEOUT_S)
                self._breaker.record_success()
            except Exception as e:
                print(f"[agent] primary model '{self.model}' failed ({e}); falling back to '{self.fallback_model}'")
                self._breaker.record_failure()
                model_used = self.fallback_model
                degraded = True

        if degraded:
            try:
                reply = _call_with_timeout(lambda: self._chat_once(self.fallback_model, messages), LLM_TIMEOUT_S)
            except Exception as e:
                reply = "Sorry, my local model isn't responding right now."
                print(f"[agent] fallback model also failed ({e})")

        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": reply})
        self._trim()

        return {
            "reply": reply,
            "ms": int((time.time() - t0) * 1000),
            "model_used": model_used,
            "degraded": degraded,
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
