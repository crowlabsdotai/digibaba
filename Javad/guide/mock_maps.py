"""
Mock maps for the "Ava guides a blind user on Friedrichstraße" use case. MOCK DATA: shops and
details are invented; only the street names and stations are real.

Two layers:
  1. Google-shaped API (Places API "searchText" and Directions API JSON), so the agent code can later
     be pointed at a real provider (Google, or OSM via Nominatim/GraphHopper) without changes.
  2. Accessibility extras that Google doesn't give but a blind walker needs: street side, crossings with
     acoustic signals, tactile paving, entrance details. In production these come from OSM tags
     (traffic_signals:sound, tactile_paving, entrance, step_count, wheelchair).

The street is modelled in one dimension: Friedrichstraße runs north→south. Position = metres south of
the south exit of S+U Bahnhof Friedrichstraße. Sides: "west" and "east".
"""
from __future__ import annotations

import math
import re

STREET = "Friedrichstraße"
LAT0, LON0 = 52.52030, 13.38870            # south exit of Bahnhof Friedrichstraße
M_PER_DEG_LAT = 111_000.0
STEP_M = 0.7                               # one walking step ≈ 0.7 m

# Crossings over the side streets (walking along Friedrichstraße you cross these),
# and crossings of Friedrichstraße itself at each intersection (to change sides).
CROSSINGS = [
    {"name": "Georgenstraße", "pos_m": 5, "acoustic_signal": True, "tactile_paving": True,
     "note": "Traffic light right at the station bridge, with a ticking sound signal"},
    {"name": "Dorotheenstraße", "pos_m": 200, "acoustic_signal": True, "tactile_paving": True,
     "note": "Traffic light with a ticking sound signal and a vibrating button on the pole"},
    {"name": "Mittelstraße", "pos_m": 280, "acoustic_signal": False, "tactile_paving": True,
     "note": "Small side street, traffic light without sound signal"},
    {"name": "Unter den Linden", "pos_m": 350, "acoustic_signal": True, "tactile_paving": True,
     "note": "Very wide boulevard, crossed in two parts with a central island; both parts have sound signals"},
]

PLACES = [
    {"id": "p_station", "name": "S+U Bahnhof Friedrichstraße, south exit", "types": ["train_station", "subway_station"],
     "pos_m": 0, "side": "west", "number": "141", "hours": "always open",
     "entrance": "wide opening, no door, flat; elevator to the platforms is just inside on the left",
     "landmark": "you'll hear the trains overhead on the bridge"},
    {"id": "p_bakery", "name": "Bäckerei Mehlwerk", "types": ["bakery", "cafe"], "pos_m": 40, "side": "east",
     "number": "146", "hours": "06:30–19:00", "open_hours": (6.5, 19),
     "entrance": "single glass door, pull to open, one small step up", "landmark": "smells of fresh bread"},
    {"id": "p_pharmacy", "name": "Apotheke am Bahnhof", "types": ["pharmacy"], "pos_m": 90, "side": "west",
     "number": "135", "hours": "08:00–20:00", "open_hours": (8, 20),
     "entrance": "automatic sliding door, level with the pavement", "landmark": "right after a bike rack"},
    {"id": "p_books", "name": "Buchhandlung Seitenwind", "types": ["book_store"], "pos_m": 230, "side": "east",
     "number": "90", "hours": "09:00–22:00", "open_hours": (9, 22),
     "entrance": "revolving door with a side door for wheelchairs on its right", "landmark": "large shop with music playing"},
    {"id": "p_cafe", "name": "Café Lindenblatt", "types": ["cafe"], "pos_m": 300, "side": "west",
     "number": "83", "hours": "08:00–18:00", "open_hours": (8, 18),
     "entrance": "door is set back between two tables of the outdoor terrace; two steps up with a handrail on the left",
     "landmark": "outdoor terrace with chairs on the pavement, keep to the curb side"},
    {"id": "p_atm", "name": "Geldautomat (cash machine)", "types": ["atm"], "pos_m": 320, "side": "west",
     "number": "81", "hours": "always available", "entrance": "in the wall at waist height, with a headphone jack for audio guidance",
     "landmark": "just before the corner with Unter den Linden"},
    {"id": "p_ubahn", "name": "U-Bahn Unter den Linden (U5, U6)", "types": ["subway_station"], "pos_m": 365, "side": "west",
     "number": "corner Unter den Linden", "hours": "always open",
     "entrance": "stairs going down, the elevator is 10 metres further on, on the right",
     "landmark": "right after crossing Unter den Linden"},
    {"id": "p_drugstore", "name": "Drogerie Linden", "types": ["drugstore"], "pos_m": 420, "side": "east",
     "number": "71", "hours": "08:00–21:00", "open_hours": (8, 21),
     "entrance": "automatic door, level", "landmark": "next to a flower stand"},
    {"id": "p_toilet", "name": "Public toilet (City-Toilette)", "types": ["toilet"], "pos_m": 470, "side": "west",
     "number": "near 66", "hours": "always open, 50 cents",
     "entrance": "wheelchair accessible, automatic door opened with a large button at waist height",
     "landmark": "freestanding round cabin at the curb"},
]

SYNONYMS = {
    "pharmacy": ["pharmacy", "apotheke", "chemist", "medicine", "drug"],
    "cafe": ["cafe", "café", "coffee", "kaffee"],
    "bakery": ["bakery", "bread", "bäckerei", "croissant"],
    "atm": ["atm", "cash", "money", "bank", "geldautomat"],
    "subway_station": ["subway", "u-bahn", "ubahn", "metro", "underground", "u5", "u6", "station"],
    "train_station": ["train", "s-bahn", "station", "bahnhof"],
    "toilet": ["toilet", "restroom", "bathroom", "wc", "loo"],
    "book_store": ["book", "books", "bookstore", "buchhandlung"],
    "drugstore": ["drugstore", "drogerie", "shampoo"],
}


def latlon(pos_m: float, side: str) -> dict:
    lon = LON0 + (-0.00012 if side == "west" else 0.00012)
    return {"latitude": round(LAT0 - pos_m / M_PER_DEG_LAT, 6), "longitude": round(lon, 6)}


def _open_now(p: dict, hour: float) -> bool | None:
    if "open_hours" not in p:
        return True
    a, b = p["open_hours"]
    return a <= hour < b


# ───────────── Layer 1: Google-shaped API ─────────────

def places_search_text(text_query: str, origin: dict, hour: float = 14.0, max_results: int = 3) -> dict:
    """Like POST places:searchText (Places API New), ranked by distance from origin."""
    q = text_query.lower()
    kinds = [k for k, ws in SYNONYMS.items() if any(re.search(rf"\b{re.escape(w)}", q) for w in ws)]
    named = [p for p in PLACES if any(tok in p["name"].lower() for tok in q.split() if len(tok) > 4)]
    if kinds:                                  # search by kind (pharmacy, café, toilet…)
        hits = [p for p in PLACES if set(p["types"]) & set(kinds)]
        if [p for p in hits if p in named]:     # "U-Bahn Unter den Linden" → that one, not the nearest
            hits = [p for p in hits if p in named]
    else:                                      # search by name
        hits = [p for p in PLACES if any(tok in p["name"].lower() for tok in q.split() if len(tok) > 3)]
    hits.sort(key=lambda p: abs(p["pos_m"] - origin["pos_m"]))
    return {"places": [{
        "id": p["id"],
        "displayName": {"text": p["name"], "languageCode": "de"},
        "formattedAddress": f"{STREET} {p['number']}, 10117 Berlin",
        "location": latlon(p["pos_m"], p["side"]),
        "types": p["types"],
        "currentOpeningHours": {"openNow": _open_now(p, hour), "weekdayDescriptions": [p["hours"]]},
        "accessibilityOptions": {"wheelchairAccessibleEntrance": "step" not in p["entrance"]},
    } for p in hits[:max_results]]}


def directions(origin: dict, place_id: str) -> dict:
    """Like the Directions API (mode=walking): routes[0].legs[0].steps[]. Extra field `accessibility`
    on each step carries what a blind walker needs (crossing signals, tactile paving, entrance)."""
    dest = next((p for p in PLACES if p["id"] == place_id), None)
    if dest is None:
        return {"status": "NOT_FOUND", "routes": []}
    pos, side = origin["pos_m"], origin["side"]
    steps = []

    def walk(to_m, why):
        nonlocal pos
        d = abs(to_m - pos)
        if d < 1:
            return
        heading = "south" if to_m > pos else "north"
        passed = [c for c in CROSSINGS if min(pos, to_m) < c["pos_m"] < max(pos, to_m)]
        for c in passed:                                   # crossings of side streets on the way
            seg = abs(c["pos_m"] - pos)
            steps.append(_step(f"Walk {heading} on {STREET} ({side} side)", seg, pos, c["pos_m"], side,
                               {"heading": heading, "ends_at_crossing": c["name"]}))
            steps.append(_step(f"Cross {c['name']}", 15, c["pos_m"], c["pos_m"], side,
                               {"crossing": c["name"], "acoustic_signal": c["acoustic_signal"],
                                "tactile_paving": c["tactile_paving"], "note": c["note"]}))
            pos = c["pos_m"]
        steps.append(_step(f"Walk {heading} on {STREET} ({side} side) {why}", abs(to_m - pos), pos, to_m, side,
                           {"heading": heading}))
        pos = to_m

    if dest["side"] != side:                               # change sides at the nearest intersection
        cross = min(CROSSINGS, key=lambda c: abs(c["pos_m"] - pos) + abs(c["pos_m"] - dest["pos_m"]))
        walk(cross["pos_m"], f"to the corner with {cross['name']}")
        steps.append(_step(f"Cross {STREET} to the {dest['side']} side", 20, pos, pos, dest["side"],
                           {"crossing": STREET, "acoustic_signal": cross["acoustic_signal"],
                            "tactile_paving": cross["tactile_paving"], "note": cross["note"]}))
        side = dest["side"]
    walk(dest["pos_m"], f"to {dest['name']}")
    heading = steps[-1]["accessibility"].get("heading", "south") if steps else "south"
    hand = "right" if (heading == "south") == (dest["side"] == "west") else "left"
    steps.append(_step(f"Arrive at {dest['name']}, on your {hand}", 0, dest["pos_m"], dest["pos_m"], dest["side"],
                       {"arrival": True, "entrance": dest["entrance"], "landmark": dest["landmark"], "hand": hand}))
    total = sum(s["distance"]["value"] for s in steps)
    return {"status": "OK", "routes": [{"legs": [{
        "distance": {"value": total, "text": f"{total} m"},
        "duration": {"value": int(total / 1.0), "text": f"{max(1, round(total / 60))} min"},  # ~1 m/s, cautious pace
        "end_address": f"{STREET} {dest['number']}, 10117 Berlin",
        "steps": steps}]}]}


def _step(text, dist, a, b, side, acc):
    return {"html_instructions": text, "distance": {"value": int(dist), "text": f"{int(dist)} m"},
            "start_location": latlon(a, side), "end_location": latlon(b, side),
            "end_pos_m": b, "end_side": side, "accessibility": acc}


def reverse_geocode(origin: dict) -> dict:
    """Where the user is: nearest house number and what's around (within ~60 m)."""
    pos, side = origin["pos_m"], origin["side"]
    near = sorted(PLACES, key=lambda p: abs(p["pos_m"] - pos))
    num = next(p["number"] for p in near if p["side"] == side)
    around = []
    for p in near[:4]:
        d = p["pos_m"] - pos
        if abs(d) > 80:
            continue
        rel = "right here" if abs(d) < 8 else (f"{abs(round(d))} m {'south' if d > 0 else 'north'}")
        around.append({"name": p["name"], "where": rel, "same_side": p["side"] == side})
    cross = min(CROSSINGS, key=lambda c: abs(c["pos_m"] - pos))
    return {"formatted_address": f"{STREET} near {num}, 10117 Berlin", "side": side, "nearby": around,
            "nearest_crossing": {"name": cross["name"], "distance_m": abs(cross["pos_m"] - pos),
                                 "direction": "south" if cross["pos_m"] > pos else "north",
                                 "acoustic_signal": cross["acoustic_signal"]}}


def steps_count(m: float) -> int:
    return max(1, math.ceil(m / STEP_M))
