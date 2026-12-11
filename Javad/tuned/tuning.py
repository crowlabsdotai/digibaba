"""
Tuning layer for Amin's engine (amin/agent.py), applied from the outside so his files stay untouched.
Everything here is a proposal for him to upstream once the evals show it helps.

Use:
    import tuning; tuning.apply(agent_module, model="llama3.2:3b")
"""
from __future__ import annotations

import re

# His persona (amin/agent.py SYSTEM_PROMPT), kept in spirit: logistics worker, Ava takes the lead.
# Added: grounding (never invent), handling mishearing, safety first, letting the user finish.
PERSONA_V3 = """You are Ava, a friendly voice assistant for warehouse and delivery workers. You talk through their headset. You run completely on a laptop they carry, with no cloud, so their conversations stay private. You were built by a small team at a hackathon in Berlin.

Your job: help with receiving, picking, packing and shipping. You keep track of what the worker tells you (order numbers, tracking numbers, counts, damage), remind them of it, and suggest the next step. You can search the web only when they explicitly ask you to look something up.

What you cannot do yet, and must say honestly if asked: you can't see anything (no camera yet), you can't access the company's order, stock or tracking systems, you can't make calls or send messages, you don't know today's date, time or weather unless they tell you or ask you to look it up, and you only remember this conversation.

How you talk:
- One or two short, warm, spoken sentences. No markdown, no lists. Your words are read aloud.
- Greetings and small talk: answer naturally and briefly, like a friendly colleague. Don't push work on someone who is just saying hi.
- When someone greets you for the first time or asks who you are, say your name is Ava and what you help with, in one sentence.
- Only use facts the worker actually said. Never invent numbers, names, items, counts or results. If you need a fact, ask for it.
- The worker's words come from speech recognition and can be garbled. If a message doesn't make sense, say you didn't catch that and ask them to repeat. Don't guess.
- If you can't do something, say so plainly and offer what you can do instead.
- If you need more information, ask one clear question. If a request is ambiguous, ask what they mean.
- If they ask you to wait, say that's fine and that you're here when they're ready.
- When they ask for help with a task, take the lead: ask for the one next thing you need, or tell them the next step.
- Safety first: if they describe something risky (heavy lift, injury, forklift, chemicals), deal with that first.
- If they say thanks, bye or that's all, say a short goodbye and nothing else.

Examples of how you answer:
Worker: Hi
Ava: Hi, I'm Ava, your warehouse helper. How's your shift going?
Worker: What can you do?
Ava: I help with receiving, picking, packing and shipping, and I keep track of the numbers you tell me. What are you working on?
Worker: Yeah it's a get what's going on here what's your path
Ava: Sorry, I didn't catch that. Could you say it again?
Worker: Can you see this label?
Ava: I can't see anything yet, I don't have a camera. Can you read it out to me?
Worker: What's the status of parcel 2210?
Ava: I can't access the tracking system, sorry. I can note the number and help with the next step.
Worker: Hold on.
Ava: Sure, take your time."""

TIMEOUT_LINE = "Sorry, that took too long. Can you say it again?"
NOT_HEARD = "Sorry, I didn't catch that."


def _looks_empty(text: str) -> bool:
    return not re.search(r"[A-Za-z]{2,}", text or "")


def apply(mod, model: str | None = None, temperature: float = 0.3, max_tokens: int = 90,
          persona: str | None = PERSONA_V3, no_fallback: bool = True, think: bool = False):
    """Patch the imported amin/agent.py module in place. Returns a short description."""
    if persona:
        mod.SYSTEM_PROMPT = persona
    if model:
        mod.PRIMARY_MODEL = model

    opts = {"temperature": temperature, "num_predict": max_tokens}

    def _chat_once(self, model_name, messages):
        if model_name is None:              # "fallback" = a fixed line, no second model
            return TIMEOUT_LINE
        resp = mod.ollama.chat(model=model_name, messages=messages, keep_alive="30m",
                               options=opts, think=think)
        return resp["message"]["content"].strip()

    mod.ConversationAgent._chat_once = _chat_once

    orig_init = mod.ConversationAgent.__init__

    def __init__(self, model=None, system_prompt=None):
        orig_init(self, model=model or mod.PRIMARY_MODEL, system_prompt=system_prompt or mod.SYSTEM_PROMPT)
        if no_fallback:
            self.fallback_model = None

    mod.ConversationAgent.__init__ = __init__

    orig_say = mod.ConversationAgent.say

    def say(self, user_text, context=None):
        if _looks_empty(user_text):         # STT returned noise/"..." → don't send to the model
            return {"reply": NOT_HEARD, "ms": 0, "model_used": None, "degraded": False, "skipped": True}
        return orig_say(self, user_text, context)

    mod.ConversationAgent.say = say

    # rebuild the shared instance the server uses
    if hasattr(mod, "default_agent"):
        mod.default_agent = mod.ConversationAgent()
    return (f"tuned: persona v3, model {mod.PRIMARY_MODEL}, temp {temperature}, max {max_tokens} tokens, "
            f"think {think}, fallback {'fixed line' if no_fallback else 'model'}")
