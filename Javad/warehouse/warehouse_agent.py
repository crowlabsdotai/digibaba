"""
Ava Warehouse: helps a picker find items and work through a pick list, hands-free.
MOCK warehouse system (WMS) below: item locations, stock, pick list, walking directions in the hall.
Built on Amin's ConversationAgent (amin/agent.py): clear picking intents are answered instantly from the
WMS (no invented locations), everything else goes to his local LLM.

  install(agent_module)          # replaces agent_module.default_agent with a WarehouseAgent
"""
from __future__ import annotations

import re
import time

# ───────────── mock WMS ─────────────
# Hall layout: the picker starts at packing station 2. Aisles 1–12 run left of the main walkway,
# numbered from the packing area; each aisle is ~8 m further along.
ITEMS = {
    "tape":   {"name": "blue packing tape", "sku": "TP-220", "aisle": 3, "shelf": "B", "bin": 14, "height": "at waist height", "stock": 36, "unit": "rolls", "kg": 0.3},
    "paper":  {"name": "A4 copy paper", "sku": "PA-4471", "aisle": 7, "shelf": "D", "bin": 2, "height": "on the bottom shelf", "stock": 0, "unit": "boxes", "kg": 12,
               "overflow": {"aisle": 12, "shelf": "A", "bin": 3, "stock": 18}},
    "bubble": {"name": "bubble wrap", "sku": "BW-090", "aisle": 9, "shelf": "A", "bin": 1, "height": "on the top shelf, use the step ladder", "stock": 7, "unit": "rolls", "kg": 1.5},
    "labels": {"name": "shipping labels", "sku": "LB-100", "aisle": 2, "shelf": "C", "bin": 5, "height": "at eye level", "stock": 40, "unit": "packs", "kg": 0.4},
    "boxes":  {"name": "medium cardboard boxes", "sku": "BX-M", "aisle": 5, "shelf": "A", "bin": 8, "height": "at waist height", "stock": 120, "unit": "boxes", "kg": 0.5},
}
SYN = {"tape": ["tape"], "paper": ["paper", "a4", "copy paper"], "bubble": ["bubble"],
       "labels": ["label"], "boxes": ["box", "boxes", "carton", "cardboard"]}
ORDER = {"id": "7781", "lines": [("tape", 4), ("paper", 2), ("bubble", 1)], "station": 2}
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "a": 1, "an": 1}


def _num(t):
    m = re.search(r"\b(\d+|one|two|three|four|five|six)\b", t)
    return int(m.group(1)) if m and m.group(1).isdigit() else NUM.get(m.group(1)) if m else None


def _where(i, loc=None):
    loc = loc or i
    return f"aisle {loc['aisle']}, shelf {loc['shelf']}, bin {loc['bin']}"


def _walk(from_aisle, to_aisle):
    if from_aisle is None:   # from the packing station
        return (f"From the packing station, walk straight along the main walkway; aisle {to_aisle} is the "
                f"{_ord(to_aisle)} aisle on your left, about {to_aisle * 8} metres.")
    d = to_aisle - from_aisle
    if d == 0:
        return "It's in this aisle."
    return (f"Go back to the main walkway and turn {'left' if d > 0 else 'right'}; aisle {to_aisle} is "
            f"{abs(d)} aisle{'s' if abs(d) > 1 else ''} {'further' if d > 0 else 'back'}, about {abs(d) * 8} metres.")


def _ord(n):
    return {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh",
            8: "eighth", 9: "ninth", 10: "tenth", 11: "eleventh", 12: "twelfth"}[n]


def install(mod, model: str | None = None):
    class WarehouseAgent(mod.ConversationAgent):
        def __init__(self, model=None):
            super().__init__(model=model or mod.PRIMARY_MODEL)
            self.line = None          # index into ORDER lines while picking
            self.aisle = None         # where the picker is (None = packing station)
            self.picked, self.flags, self.alt = {}, [], None

        def reset(self):
            super().reset()
            self.__init__(self.model)

        def _item_in(self, t):
            return next((k for k, ws in SYN.items() if any(w in t for w in ws)), None)

        def _announce_line(self):
            key, qty = ORDER["lines"][self.line]
            i = ITEMS[key]
            heavy = f" Careful, each box is {i['kg']} kilos, lift with your legs." if i["kg"] >= 10 else ""
            n = len(ORDER["lines"])
            label = "First" if self.line == 0 else "Last item" if self.line == n - 1 else "Next"
            unit = i["unit"] if qty != 1 else i["unit"].rstrip("s")
            return f"{label}: {i['name']}, {qty} {unit}. It's in {_where(i)}, {i['height']}.{heavy}"

        def route_intent(self, text):
            t = text.lower().strip(" .!?")
            # greeting / thanks
            if re.search(r"^(hi|hello|hey)\b(?!.*\b(order|pick|where)\b)", t):
                return "Hi, I'm Ava, your picking assistant. Which order are you working on?"
            if re.search(r"\b(thanks|thank you|cheers)\b", t) and not re.search(r"\b(picked|got)\b", t):
                return "You're welcome, nice work."
            # start an order
            if re.search(r"\b(order|picking)\b", t) and (ORDER["id"] in t.replace(" ", "") or "7781" in t) or \
               (self.line is None and re.search(r"what'?s (first|next)|start", t)):
                self.line, self.picked, self.flags = 0, {}, []
                return f"Order {ORDER['id']} has {len(ORDER['lines'])} items. " + self._announce_line()
            # directions to the current item (or a named item)
            if re.search(r"\b(where'?s|where is|how do i get|which way|take me|get there)\b", t) and \
               not re.search(r"\b(find|need)\b.*\b(tape|paper|bubble|label|box)", t):
                key = self._item_in(t) or (ORDER["lines"][self.line][0] if self.line is not None else None)
                aisle_m = re.search(r"aisle (\d+)", t)
                target = int(aisle_m.group(1)) if aisle_m else (self.alt or ITEMS[key])["aisle"] if key else None
                if target:
                    msg = _walk(self.aisle, target)
                    if key:
                        i = ITEMS[key]
                        loc = self.alt or i
                        msg += f" Shelf {loc['shelf']} is {i['height'].split(',')[0]}."
                    self.aisle = target
                    return msg
            # empty location
            if self.line is not None and re.search(r"\b(empty|no .* here|isn'?t here|not here|can'?t find|missing|none left)\b", t):
                key, qty = ORDER["lines"][self.line]
                i = ITEMS[key]
                self.aisle = i["aisle"]                     # the picker is standing at that location
                self.flags.append(key)
                if "overflow" in i:
                    self.alt = i["overflow"]
                    return (f"Thanks, I've flagged {_where(i)} as empty for order {ORDER['id']}. There's overflow stock in "
                            f"{_where(i, i['overflow'])}: {i['overflow']['stock']} {i['unit']}. Want to go there?")
                return f"Thanks, I've flagged it as missing. Leave it out and tell your team lead; let's continue."
            if self.alt and re.search(r"^(yes|yeah|ok(ay)?|sure|let'?s go)\b", t) and not re.search(r"\b(picked|got|found|done)\b", t):
                msg = _walk(self.aisle, self.alt["aisle"]) + f" Shelf {self.alt['shelf']}, bin {self.alt['bin']}."
                self.aisle = self.alt["aisle"]
                return msg
            # picked → next line
            if self.line is not None and re.search(r"\b(picked|got (it|them|\w+ of)|done|found (it|them)|have (it|them))\b", t):
                key, qty = ORDER["lines"][self.line]
                got = _num(t) or qty
                self.picked[key] = got
                self.aisle = (self.alt or ITEMS[key])["aisle"]
                self.alt = None
                part = f"Great, {got} of {qty} {ITEMS[key]['name']}." if got == qty else \
                       f"Noted, {got} of {qty} {ITEMS[key]['name']}; I'll mark the line short."
                self.line += 1
                if self.line >= len(ORDER["lines"]):
                    self.line = None
                    flag = f", with {len(self.flags)} location flagged empty" if self.flags else ""
                    return (f"{part} That's order {ORDER['id']} complete: {len(ORDER['lines'])} items{flag}. "
                            f"Take it to packing station {ORDER['station']}.")
                return f"{part} {self._announce_line()}"
            # find a named item / stock
            key = self._item_in(t)
            if key and re.search(r"\b(where|find|need|looking for|how many|stock|have we got|left)\b", t):
                i = ITEMS[key]
                stock = f"There are {i['stock']} {i['unit']} in stock." if i["stock"] else \
                        f"The main location is empty; overflow has {i['overflow']['stock']} in {_where(i, i['overflow'])}."
                return f"{i['name'].capitalize()} is in {_where(i)}, {i['height']}. {stock}"
            if re.search(r"\b(repeat|say that again)\b", t) and self.line is not None:
                return self._announce_line()
            return None

        def say(self, user_text, context=None):
            t0 = time.time()
            fast = self.route_intent(user_text or "")
            if fast:
                self.history += [{"role": "user", "content": user_text}, {"role": "assistant", "content": fast}]
                self.history = self.history[-10:]
                return {"reply": fast, "ms": int((time.time() - t0) * 1000), "degraded": False, "model_used": "wms"}
            return super().say(user_text, context)

    if model:
        mod.PRIMARY_MODEL = model
    mod.WarehouseAgent = WarehouseAgent
    mod.default_agent = WarehouseAgent()
    return "warehouse mode: mock WMS, order 7781"
