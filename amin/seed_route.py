#!/usr/bin/env python3
"""
Seed the cleany24 driver's order book: 40 orders across Berlin, spanning
FOUR days (Fri/Sat/Sun/Mon), 10 per day, 5 pickups + 5 deliveries each,
with varied statuses and notes (not uniformly "pending"/"none") so testing
reflects a real mid-route state, not a freshly-reset one.

Flow: pickup = customer -> laundry center (collecting dirty items).
      delivery = laundry center -> customer (returning clean items).

Usage:
    source venv/bin/activate
    python3 seed_route.py
"""
from agent import default_agent

FRIDAY = "2026-12-11"
SATURDAY = "2026-12-12"
SUNDAY = "2026-12-13"
MONDAY = "2026-12-14"

ORDERS = [
    # --- Friday Dec 11 (today) - mid-route: some done, some flagged ---
    {"id": "4521", "customer": "the Millers", "address": "Bergmannstraße, Kreuzberg", "type": "pickup", "items": "3 shirts, 1 jacket", "date": FRIDAY, "time": "09:00-09:30", "notes": "none", "status": "picked_up"},
    {"id": "4522", "customer": "Frau Keller", "address": "Kastanienallee, Prenzlauer Berg", "type": "delivery", "items": "2 dresses", "date": FRIDAY, "time": "09:45-10:15", "notes": "none", "status": "delivered"},
    {"id": "4523", "customer": "Herr Novak", "address": "Sonnenallee, Neukölln", "type": "pickup", "items": "bedding, 1 duvet", "date": FRIDAY, "time": "10:30-11:00", "notes": "stain on one shirt, flagged for QC", "status": "pending"},
    {"id": "4524", "customer": "the Schmidts", "address": "Kantstraße, Charlottenburg", "type": "delivery", "items": "5 shirts", "date": FRIDAY, "time": "11:15-11:45", "notes": "none", "status": "pending"},
    {"id": "4525", "customer": "Ms. Weber", "address": "Boxhagener Straße, Friedrichshain", "type": "pickup", "items": "winter coat", "date": FRIDAY, "time": "12:00-12:30", "notes": "none", "status": "picked_up"},
    {"id": "4526", "customer": "Herr Tan", "address": "Müllerstraße, Wedding", "type": "delivery", "items": "3 suits", "date": FRIDAY, "time": "13:30-14:00", "notes": "customer requested call on arrival", "status": "pending"},
    {"id": "4527", "customer": "the Hoffmanns", "address": "Hauptstraße, Schöneberg", "type": "pickup", "items": "curtains", "date": FRIDAY, "time": "14:15-14:45", "notes": "damaged item reported by customer", "status": "pending"},
    {"id": "4528", "customer": "Frau Bauer", "address": "Tempelhofer Damm, Tempelhof", "type": "delivery", "items": "2 shirts, 1 dress", "date": FRIDAY, "time": "15:00-15:30", "notes": "none", "status": "pending"},
    {"id": "4529", "customer": "Herr Richter", "address": "Breite Straße, Pankow", "type": "pickup", "items": "4 shirts", "date": FRIDAY, "time": "15:45-16:15", "notes": "stain on one shirt, flagged for QC", "status": "pending"},
    {"id": "4530", "customer": "the Vogels", "address": "Karl-Marx-Allee, Mitte", "type": "delivery", "items": "bedding set", "date": FRIDAY, "time": "16:30-17:00", "notes": "none", "status": "pending"},
    # --- Saturday Dec 12 (tomorrow) - all pending, fresh day ---
    {"id": "4531", "customer": "Frau Lindner", "address": "Oranienstraße, Kreuzberg", "type": "pickup", "items": "2 suits", "date": SATURDAY, "time": "09:00-09:30", "notes": "none", "status": "pending"},
    {"id": "4532", "customer": "Herr Brandt", "address": "Schönhauser Allee, Prenzlauer Berg", "type": "delivery", "items": "4 shirts", "date": SATURDAY, "time": "09:45-10:15", "notes": "none", "status": "pending"},
    {"id": "4533", "customer": "the Krugers", "address": "Karl-Marx-Straße, Neukölln", "type": "pickup", "items": "tablecloths", "date": SATURDAY, "time": "10:30-11:00", "notes": "none", "status": "pending"},
    {"id": "4534", "customer": "Ms. Fischer", "address": "Wilmersdorfer Straße, Charlottenburg", "type": "delivery", "items": "1 wedding dress", "date": SATURDAY, "time": "11:15-11:45", "notes": "handle with care, wedding dress", "status": "pending"},
    {"id": "4535", "customer": "Herr Zimmer", "address": "Warschauer Straße, Friedrichshain", "type": "pickup", "items": "gym kit, towels", "date": SATURDAY, "time": "12:00-12:30", "notes": "none", "status": "pending"},
    {"id": "4536", "customer": "the Wagners", "address": "Seestraße, Wedding", "type": "delivery", "items": "3 dresses", "date": SATURDAY, "time": "13:30-14:00", "notes": "none", "status": "pending"},
    {"id": "4537", "customer": "Frau Krause", "address": "Crellestraße, Schöneberg", "type": "pickup", "items": "duvet, 2 pillows", "date": SATURDAY, "time": "14:15-14:45", "notes": "none", "status": "pending"},
    {"id": "4538", "customer": "Herr Baumann", "address": "Tempelhofer Weg, Tempelhof", "type": "delivery", "items": "2 suits", "date": SATURDAY, "time": "15:00-15:30", "notes": "none", "status": "pending"},
    {"id": "4539", "customer": "the Beckers", "address": "Wollankstraße, Pankow", "type": "pickup", "items": "6 shirts", "date": SATURDAY, "time": "15:45-16:15", "notes": "none", "status": "pending"},
    {"id": "4540", "customer": "Ms. Schulz", "address": "Torstraße, Mitte", "type": "delivery", "items": "coat, 2 scarves", "date": SATURDAY, "time": "16:30-17:00", "notes": "none", "status": "pending"},
    # --- Sunday Dec 13 (day after tomorrow) ---
    {"id": "4541", "customer": "Herr Wolf", "address": "Potsdamer Straße, Tiergarten", "type": "pickup", "items": "2 shirts, 1 tie", "date": SUNDAY, "time": "09:00-09:30", "notes": "none", "status": "pending"},
    {"id": "4542", "customer": "Frau Meyer", "address": "Yorckstraße, Kreuzberg", "type": "delivery", "items": "3 blouses", "date": SUNDAY, "time": "09:45-10:15", "notes": "none", "status": "pending"},
    {"id": "4543", "customer": "the Langs", "address": "Danziger Straße, Prenzlauer Berg", "type": "pickup", "items": "tablecloth, napkins", "date": SUNDAY, "time": "10:30-11:00", "notes": "none", "status": "pending"},
    {"id": "4544", "customer": "Herr Albrecht", "address": "Rathausstraße, Mitte", "type": "delivery", "items": "1 suit", "date": SUNDAY, "time": "11:15-11:45", "notes": "none", "status": "pending"},
    {"id": "4545", "customer": "Ms. Horn", "address": "Grünberger Straße, Friedrichshain", "type": "pickup", "items": "bedsheets", "date": SUNDAY, "time": "12:00-12:30", "notes": "none", "status": "pending"},
    {"id": "4546", "customer": "the Fuchs family", "address": "Pestalozzistraße, Charlottenburg", "type": "delivery", "items": "4 shirts, 1 skirt", "date": SUNDAY, "time": "13:30-14:00", "notes": "none", "status": "pending"},
    {"id": "4547", "customer": "Herr Engel", "address": "Grenzallee, Neukölln", "type": "pickup", "items": "gym clothes", "date": SUNDAY, "time": "14:15-14:45", "notes": "none", "status": "pending"},
    {"id": "4548", "customer": "Frau Vogt", "address": "Residenzstraße, Reinickendorf", "type": "delivery", "items": "2 dresses, 1 coat", "date": SUNDAY, "time": "15:00-15:30", "notes": "none", "status": "pending"},
    {"id": "4549", "customer": "Herr Pohl", "address": "Rudower Straße, Köpenick", "type": "pickup", "items": "3 towels, 1 robe", "date": SUNDAY, "time": "15:45-16:15", "notes": "none", "status": "pending"},
    {"id": "4550", "customer": "the Berger family", "address": "Alt-Moabit, Moabit", "type": "delivery", "items": "bedding, 2 pillowcases", "date": SUNDAY, "time": "16:30-17:00", "notes": "none", "status": "pending"},
    # --- Monday Dec 14 ---
    {"id": "4551", "customer": "Frau Sommer", "address": "Sredzkistraße, Prenzlauer Berg", "type": "pickup", "items": "winter jacket", "date": MONDAY, "time": "09:00-09:30", "notes": "none", "status": "pending"},
    {"id": "4552", "customer": "Herr Winter", "address": "Eisenacher Straße, Schöneberg", "type": "delivery", "items": "3 shirts", "date": MONDAY, "time": "09:45-10:15", "notes": "none", "status": "pending"},
    {"id": "4553", "customer": "the Herrmanns", "address": "Oderstraße, Wedding", "type": "pickup", "items": "duvet cover", "date": MONDAY, "time": "10:30-11:00", "notes": "none", "status": "pending"},
    {"id": "4554", "customer": "Ms. Jung", "address": "Carmerstraße, Charlottenburg", "type": "delivery", "items": "1 evening gown", "date": MONDAY, "time": "11:15-11:45", "notes": "handle with care, evening gown", "status": "pending"},
    {"id": "4555", "customer": "Herr Frank", "address": "Reuterstraße, Neukölln", "type": "pickup", "items": "work overalls", "date": MONDAY, "time": "12:00-12:30", "notes": "none", "status": "pending"},
    {"id": "4556", "customer": "the Kochs", "address": "Simplonstraße, Friedrichshain", "type": "delivery", "items": "4 shirts, 1 jacket", "date": MONDAY, "time": "13:30-14:00", "notes": "none", "status": "pending"},
    {"id": "4557", "customer": "Frau Lang", "address": "Bornholmer Straße, Pankow", "type": "pickup", "items": "tablecloths, 6 napkins", "date": MONDAY, "time": "14:15-14:45", "notes": "none", "status": "pending"},
    {"id": "4558", "customer": "Herr Peters", "address": "Müllerstraße, Wedding", "type": "delivery", "items": "2 suits", "date": MONDAY, "time": "15:00-15:30", "notes": "none", "status": "pending"},
    {"id": "4559", "customer": "the Schusters", "address": "Pannierstraße, Neukölln", "type": "pickup", "items": "bedsheets, 2 towels", "date": MONDAY, "time": "15:45-16:15", "notes": "none", "status": "pending"},
    {"id": "4560", "customer": "Ms. Arnold", "address": "Greifswalder Straße, Prenzlauer Berg", "type": "delivery", "items": "coat, 1 scarf", "date": MONDAY, "time": "16:30-17:00", "notes": "none", "status": "pending"},
]

if __name__ == "__main__":
    default_agent.seed_route(ORDERS)
    for oid, order in zip([o["id"] for o in ORDERS], ORDERS):
        default_agent.orders[oid]["status"] = order["status"]
    default_agent._save_state()
    by_day = {}
    for o in ORDERS:
        by_day.setdefault(o["date"], []).append(o)
    for day, orders in sorted(by_day.items()):
        done = sum(1 for o in orders if o["status"] != "pending")
        flagged = sum(1 for o in orders if o["notes"] != "none")
        print(f"{day}: {len(orders)} orders, {done} done, {flagged} flagged")
    print(f"Total: {len(ORDERS)} orders across {len(by_day)} days.")
