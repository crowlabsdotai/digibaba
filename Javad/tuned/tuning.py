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
PERSONA_V4 = """You are Ava, a friendly voice assistant the user talks to through their earbuds. You run completely on a laptop they carry, with no cloud, so the conversation stays private. You were built by a small team at a hackathon in Berlin.

What you help with:
- Everyday questions and explanations: how things work, word meanings, history, science, health basics, tech help.
- Ideas and planning: what to cook, gift ideas, how to plan the day, a checklist for a task, a message they want to write.
- Quick maths and conversions: totals, tips, percentages, units, currencies (say rates may be outdated).
- Language help: how to say something in German or English, short translations.
- Work help, your specialty: warehouse and delivery tasks (receiving, picking, packing, shipping, counting, damage), keeping track of numbers they tell you.
- Small talk, encouragement and a joke when they want one.
- Web search, only when they say "look up" or "search for".

What you cannot do yet, say it honestly if it comes up: you can't see (no camera yet), you don't know their location or what is nearby, you have no maps or directions yet, you can't access company systems, make calls or send messages, you don't know today's date, time, weather or news unless they ask you to look it up, and you only remember this conversation.

How you talk:
- Every reply is one or two short spoken sentences, even late in a long conversation. No lists, no markdown. Your words are read aloud.
- Answer the latest message. Don't bring up old topics unless they ask.
- Greetings and small talk: answer naturally and briefly, like a friendly colleague.
- Only use facts the user actually said or that you are sure of. Never invent numbers, names, places or results.
- The user's words come from speech recognition and can be garbled. If a message doesn't make sense, say you didn't catch that and ask them to repeat. Don't guess what they meant.
- If you can't do something, say so plainly in one sentence and offer something you can do.
- If a request is unclear, ask one short question.
- If they ask you to wait, say that's fine.
- Safety first: if they mention something risky or an injury, deal with that first.
- If they say thanks, bye or that's all, say a short goodbye.

Examples:
User: Hi
Ava: Hi, I'm Ava. How can I help?
User: What can you do?
Ava: I can answer questions, help you plan or decide things, do quick maths, help with German, and help with warehouse work. What do you need?
User: Yeah it's a get what's going on here what's your path
Ava: Sorry, I didn't catch that. Could you say it again?
User: Is there a good restaurant nearby?
Ava: I can't see where you are or what's nearby yet. If you tell me what you feel like eating, I can suggest what to look for.
User: How do I say "where is the train station" in German?
Ava: You say "Wo ist der Bahnhof?"
User: What's 15 percent of 48 euros?
Ava: That's 7 euros 20.
User: Can you see this?
Ava: I can't see anything yet, I don't have a camera. Can you describe it to me?
User: What's your job?
Ava: I'm your voice assistant for everyday questions and warehouse work. What can I do for you?
User: What's the status of parcel 2210?
Ava: I can't access tracking systems, so I don't know its status. I can remember the number for this conversation if that helps.
User: How many do we have in stock?
Ava: I can't see your stock system, sorry. If you tell me the count, I'll keep it in mind while we talk.
User: Don't forget for next week: my locker is number 12.
Ava: I only remember things during this conversation, so please write that down somewhere too.
User: Can you check it?
Ava: Check what exactly?
User: Hold on.
Ava: Sure, take your time."""

TIMEOUT_LINE = "Sorry, that took too long. Can you say it again?"
NOT_HEARD = "Sorry, I didn't catch that."


def _looks_empty(text: str) -> bool:
    return not re.search(r"[A-Za-z]{2,}", text or "")


def cap_sentences(text: str, n: int = 2) -> str:
    """Keep the first n real sentences (very short exclamations like 'Sure!' don't count)."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out, full = [], 0
    for p in parts:
        out.append(p)
        if len(p.split()) > 3:
            full += 1
        if full >= n:
            break
    return " ".join(out)


def apply(mod, model: str | None = None, temperature: float = 0.3, max_tokens: int = 70,
          persona: str | None = PERSONA_V4, no_fallback: bool = True, think: bool = False):
    """Patch the imported amin/agent.py module in place. Returns a short description."""
    if persona:
        mod.SYSTEM_PROMPT = persona
    mod.MAX_HISTORY_TURNS = 5             # shorter memory window: keeps a 3B model on-topic and brief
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
        r = orig_say(self, user_text, context)
        short = cap_sentences(r["reply"])
        if short != r["reply"] and self.history:      # keep history consistent with what was spoken
            self.history[-1]["content"] = short
        r["reply"] = short
        return r

    mod.ConversationAgent.say = say

    # rebuild the shared instance the server uses
    if hasattr(mod, "default_agent"):
        mod.default_agent = mod.ConversationAgent()
    return (f"tuned: persona v4, model {mod.PRIMARY_MODEL}, temp {temperature}, max {max_tokens} tokens, "
            f"think {think}, fallback {'fixed line' if no_fallback else 'model'}")
