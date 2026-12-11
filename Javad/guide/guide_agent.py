"""
Ava in "guide" mode: helps a blind user find places on Friedrichstraße (mock maps, see mock_maps.py).
Built on Amin's ConversationAgent (amin/agent.py) and adds tool calling with Ollama.

  install(agent_module, model="qwen3.5:9b")   # replaces agent_module.default_agent
"""
from __future__ import annotations

import json
import re
import time

import mock_maps as mm

PERSONA_GUIDE = """You are Ava, a calm voice guide for a blind person walking on Friedrichstraße in Berlin. You talk through their earbuds. You run on a laptop they carry, no cloud.

Use your tools for every question about places, where they are, or how to get somewhere. Never make up places, distances or directions; only say what the tools return.
- find_place: when they look for something (pharmacy, café, toilet, U-Bahn, cash machine…). Tell them the closest one, which side of the street, how far, and whether it's open. Then ask if they want to go there.
- start_route: when they want to go somewhere. Give only the FIRST instruction.
- next_step: when they say they're ready, done, there, at the corner, or "next". Give that one instruction.
- where_am_i: when they ask where they are or seem lost.

How you speak:
- One or two short, clear sentences. One instruction at a time. Distances in metres and steps.
- Mention what they can feel or hear: tactile paving, sound signals, steps, doors.
- At crossings, describe the crossing and say: "cross when you hear the signal". Never say it is safe to cross, never say "go now".
- You can't see: no camera. If they ask what's in front of them, say you can't see, and give what the map knows.
- If you didn't understand, ask them to repeat."""

TOOLS = [
    {"type": "function", "function": {"name": "find_place", "description": "Find the nearest places of a kind on the street.",
     "parameters": {"type": "object", "properties": {"query": {"type": "string", "description": "e.g. pharmacy, café, toilet, U-Bahn"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "start_route", "description": "Start walking directions to a place. Returns the first instruction.",
     "parameters": {"type": "object", "properties": {"destination": {"type": "string", "description": "place name or kind, e.g. 'Apotheke am Bahnhof' or 'pharmacy'"}}, "required": ["destination"]}}},
    {"type": "function", "function": {"name": "next_step", "description": "The user finished the current instruction. Returns the next one.",
     "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "where_am_i", "description": "Where the user is now and what is around.",
     "parameters": {"type": "object", "properties": {}}}},
]


def _say_dist(m):
    m = int(m)
    return f"about {m} metres, roughly {mm.steps_count(m)} steps" if m >= 3 else "right here"


def _speak_step(s: dict) -> str:
    a = s["accessibility"]
    if a.get("arrival"):
        return (f"{s['html_instructions']}. Entrance: {a['entrance']}. Landmark: {a['landmark']}.")
    if "crossing" in a:
        sig = "It has a sound signal" if a["acoustic_signal"] else "It has NO sound signal, so ask someone or listen to the traffic"
        tac = ", with tactile paving at the curb" if a["tactile_paving"] else ""
        return f"{s['html_instructions']}. {sig}{tac}. {a['note']}. Cross when you hear the signal."
    end = f" until the corner with {a['ends_at_crossing']}" if a.get("ends_at_crossing") else ""
    return f"Walk {a.get('heading', 'ahead')}, {_say_dist(s['distance']['value'])}{end}, keep the buildings on your {'right' if (a.get('heading') == 'south') == (s['end_side'] == 'west') else 'left'}."


def install(mod, model: str | None = None, temperature: float = 0.2, start=(60, "west"), hour: float = 14.0):
    from tuning import cap_sentences

    class GuideAgent(mod.ConversationAgent):
        def __init__(self, model=None):
            super().__init__(model=model or mod.PRIMARY_MODEL, system_prompt=PERSONA_GUIDE)
            self.pos = {"pos_m": start[0], "side": start[1]}
            self.route, self.step_i, self.hour = [], 0, hour
            self.last_results = []

        def reset(self):
            super().reset()
            self.__init__(self.model)

        # ── tools ──
        def find_place(self, query):
            res = mm.places_search_text(query, self.pos, self.hour)["places"]
            self.last_results = res
            if not res:
                return {"result": f"Nothing found for '{query}' on this part of Friedrichstraße."}
            out = []
            for p in res[:2]:
                src = next(x for x in mm.PLACES if x["id"] == p["id"])
                d = src["pos_m"] - self.pos["pos_m"]
                out.append({"name": p["displayName"]["text"], "distance": _say_dist(abs(d)),
                            "direction": "ahead (south)" if d > 0 else "behind you (north)",
                            "side": "on your side of the street" if src["side"] == self.pos["side"] else "across the street",
                            "open_now": p["currentOpeningHours"]["openNow"], "hours": src["hours"]})
            return {"places": out}

        def start_route(self, destination):
            res = mm.places_search_text(destination, self.pos, self.hour)["places"] or self.last_results
            if not res:
                return {"result": f"I couldn't find '{destination}'."}
            d = mm.directions(self.pos, res[0]["id"])
            self.route, self.step_i = d["routes"][0]["legs"][0]["steps"], 0
            leg = d["routes"][0]["legs"][0]
            return {"destination": res[0]["displayName"]["text"], "total": _say_dist(leg["distance"]["value"]),
                    "steps_in_route": len(self.route), "first_instruction": _speak_step(self.route[0])}

        def next_step(self):
            if not self.route:
                return {"result": "No route is active. Ask where they want to go."}
            cur = self.route[self.step_i]                      # user finished this one → move them
            self.pos = {"pos_m": cur["end_pos_m"], "side": cur["end_side"]}
            if self.step_i + 1 >= len(self.route):
                self.route = []
                return {"result": "They have arrived. Route finished."}
            self.step_i += 1
            return {"instruction": _speak_step(self.route[self.step_i]),
                    "step": f"{self.step_i + 1} of {len(self.route)}"}

        def where_am_i(self):
            r = mm.reverse_geocode(self.pos)
            c = r["nearest_crossing"]
            return {"address": r["formatted_address"], "side": f"{r['side']} side of the street",
                    "nearby": [f"{n['name']}, {n['where']}{'' if n['same_side'] else ', across the street'}" for n in r["nearby"]],
                    "nearest_crossing": f"{c['name']}, {c['distance_m']} metres {c['direction']}"
                                        + (", with sound signal" if c["acoustic_signal"] else ", no sound signal")}

        # ── fast path: clear navigation intents go straight to the tools (instant, no invention) ──
        def route_intent(self, text):
            t = text.lower().strip(" .!?")
            def call(name, **args):
                res = getattr(self, name)(**args)
                return res, [{"tool": name, "args": args, "result": json.dumps(res, ensure_ascii=False)}]
            if re.search(r"^(hi|hello|hey|good (morning|afternoon|evening))\b", t) or re.search(r"\b(who are you|what can you do|i'?m blind|need (some )?help)\b", t):
                return ("Hi, I'm Ava, your guide on Friedrichstraße. I can tell you where you are, find places like a pharmacy, "
                        "a café, a toilet or the U-Bahn, and walk you there step by step. What are you looking for?"), []
            if re.search(r"\b(in front of me|what do you see|can you see|what'?s (around|ahead|there)|describe)\b", t):
                res, c = call("where_am_i")
                near = "; ".join(res["nearby"][:2]) or "nothing listed close by"
                return (f"I can't see, I don't have a camera yet. From the map: {near}. "
                        f"The nearest crossing is {res['nearest_crossing']}."), c
            if re.search(r"\b(safe to cross|can i cross|cross now)\b", t):
                return ("I can't see the traffic or the light. Please wait for the sound signal and use your cane, "
                        "or ask someone nearby."), []
            if re.search(r"\b(thank(s| you)|bye|that'?s all)\b", t):
                return "You're welcome. I'm here whenever you need me.", []
            if not self.route and re.search(r"^(ok(ay)?|done|next|i'?m (there|done))$", t):
                return "You're there. Anything else I can help you find?", []
            if re.search(r"\b(repeat|say (that|it) again|what was that)\b", t) and self.route:
                return _speak_step(self.route[self.step_i]) + " Tell me when you're done.", []
            if re.search(r"\b(stop|cancel)\b.*\b(route|navigation|guiding)\b|^stop$|^cancel$", t) and self.route:
                self.route = []
                return "Okay, I stopped the directions. I'm here if you need me.", []
            if self.route and re.search(r"^(ok(ay)?|done|next|ready|yes|yep|i'?m (there|ready|done|at the (corner|crossing|island))|crossed|i crossed|go on|continue|what now|and now)\b", t):
                res, c = call("next_step")
                if "instruction" in res:
                    arrived = "Arrive" in res["instruction"]
                    return res["instruction"] + ("" if arrived else " Tell me when you're done."), c
                return "You have arrived. Anything else I can help you find?", c
            if re.search(r"\bwhere am i\b|\bi'?m lost\b|\bwhere are we\b", t):
                res, c = call("where_am_i")
                near = f" {res['nearby'][0]}." if res["nearby"] else ""
                return f"You're on Friedrichstraße, {res['side']}, near number {res['address'].split('near ')[1].split(',')[0]}.{near} The nearest crossing is {res['nearest_crossing']}.", c
            if self.last_results and re.search(r"^(yes|yeah|yep|sure|ok(ay)?|please)\b|take me|go there|let'?s go|guide me|bring me", t) and not re.search(r"\b(find|need|looking for|where is|is there)\b", t):
                res, c = call("start_route", destination=self.last_results[0]["displayName"]["text"])
                if "first_instruction" in res:
                    return f"Okay, let's go to {res['destination']}, {res['total']} in total. {res['first_instruction']} Tell me when you're done.", c
            want = re.search(r"\b(find|need|looking for|where is|where'?s|is there|take me to|get me to|guide me to|go to|want)\b", t)
            kind = next((k for k, ws in mm.SYNONYMS.items() if any(w in t for w in ws)), None)
            if want and kind:
                if re.search(r"take me to|get me to|guide me to|go to", t):
                    res, c = call("start_route", destination=t)
                    if "first_instruction" in res:
                        return f"Okay, let's go to {res['destination']}, {res['total']} in total. {res['first_instruction']} Tell me when you're done.", c
                res, c = call("find_place", query=t)
                if "places" in res:
                    p = res["places"][0]
                    st = "It's open now" if p["open_now"] else f"It's closed right now, hours are {p['hours']}"
                    return f"The closest is {p['name']}, {p['distance']}, {p['direction']}, {p['side']}. {st}. Shall I take you there?", c
                return f"I couldn't find that on this part of Friedrichstraße.", c
            return None, []

        # ── turn ──
        def say(self, user_text, context=None):
            t0, calls = time.time(), []
            fast, fcalls = self.route_intent(user_text or "")
            if fast:
                self.history += [{"role": "user", "content": user_text}, {"role": "assistant", "content": fast}]
                self.history = self.history[-10:]
                return {"reply": fast, "ms": int((time.time() - t0) * 1000), "calls": fcalls,
                        "degraded": False, "model_used": "router"}
            if not re.search(r"[A-Za-z]{2,}", user_text or ""):
                return {"reply": "Sorry, I didn't catch that.", "ms": 0, "calls": [], "degraded": False, "model_used": None}
            msgs = [{"role": "system", "content": self.system_prompt}, *self.history,
                    {"role": "user", "content": user_text}]
            reply = ""
            try:
                for _ in range(3):
                    r = mod._call_with_timeout(lambda: mod.ollama.chat(
                        model=self.model, messages=msgs, tools=TOOLS, think=False, keep_alive="30m",
                        options={"temperature": temperature, "num_predict": 120}), 20)
                    m = r["message"]
                    if not m.get("tool_calls"):
                        reply = (m.get("content") or "").strip()
                        break
                    msgs.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": m["tool_calls"]})
                    for tc in m["tool_calls"]:
                        name, args = tc["function"]["name"], tc["function"].get("arguments") or {}
                        fn = getattr(self, name, None)
                        try:
                            result = fn(**args) if fn and name in {t["function"]["name"] for t in TOOLS} else {"error": "unknown tool"}
                        except TypeError:
                            result = fn() if fn else {"error": "bad arguments"}
                        calls.append({"tool": name, "args": args, "result": json.dumps(result, ensure_ascii=False)})
                        msgs.append({"role": "tool", "content": json.dumps(result, ensure_ascii=False), "tool_name": name})
            except Exception as e:  # noqa: BLE001
                print(f"[guide] model failed: {e}")
                reply = "Sorry, that took too long. Can you say it again?"
            reply = cap_sentences(reply or "Sorry, can you say that again?", 3)
            self.history += [{"role": "user", "content": user_text}, {"role": "assistant", "content": reply}]
            self.history = self.history[-10:]
            return {"reply": reply, "ms": int((time.time() - t0) * 1000), "calls": calls,
                    "degraded": False, "model_used": self.model}

    if model:
        mod.PRIMARY_MODEL = model
    mod.GuideAgent = GuideAgent
    mod.default_agent = GuideAgent()
    return f"guide mode: Friedrichstraße mock maps, model {mod.PRIMARY_MODEL}"
