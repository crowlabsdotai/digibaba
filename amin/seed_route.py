#!/usr/bin/env python3
"""
Seed the cleany24 driver's order book: 20 orders across Berlin, split
between Friday Dec 11 (today) and Saturday Dec 12 (tomorrow) - 10 each,
5 pickups + 5 deliveries per day, each with a scheduled time window.

Flow: pickup = customer -> laundry center (collecting dirty items).
      delivery = laundry center -> customer (returning clean items).

Usage:
    source venv/bin/activate
    python3 seed_route.py
"""
from agent import default_agent

FRIDAY = "2026-12-11"
SATURDAY = "2026-12-12"

ORDERS = [
    # --- Friday Dec 11 (today) ---
    {"id": "4521", "customer": "the Millers", "address": "Bergmannstraße, Kreuzberg", "type": "pickup", "items": "3 shirts, 1 jacket", "date": FRIDAY, "time": "09:00-09:30", "notes": "none"},
    {"id": "4522", "customer": "Frau Keller", "address": "Kastanienallee, Prenzlauer Berg", "type": "delivery", "items": "2 dresses", "date": FRIDAY, "time": "09:45-10:15", "notes": "none"},
    {"id": "4523", "customer": "Herr Novak", "address": "Sonnenallee, Neukölln", "type": "pickup", "items": "bedding, 1 duvet", "date": FRIDAY, "time": "10:30-11:00", "notes": "bring extra bag, duvet is bulky"},
    {"id": "4524", "customer": "the Schmidts", "address": "Kantstraße, Charlottenburg", "type": "delivery", "items": "5 shirts", "date": FRIDAY, "time": "11:15-11:45", "notes": "none"},
    {"id": "4525", "customer": "Ms. Weber", "address": "Boxhagener Straße, Friedrichshain", "type": "pickup", "items": "winter coat", "date": FRIDAY, "time": "12:00-12:30", "notes": "none"},
    {"id": "4526", "customer": "Herr Tan", "address": "Müllerstraße, Wedding", "type": "delivery", "items": "3 suits", "date": FRIDAY, "time": "13:30-14:00", "notes": "customer requested call on arrival"},
    {"id": "4527", "customer": "the Hoffmanns", "address": "Hauptstraße, Schöneberg", "type": "pickup", "items": "curtains", "date": FRIDAY, "time": "14:15-14:45", "notes": "none"},
    {"id": "4528", "customer": "Frau Bauer", "address": "Tempelhofer Damm, Tempelhof", "type": "delivery", "items": "2 shirts, 1 dress", "date": FRIDAY, "time": "15:00-15:30", "notes": "none"},
    {"id": "4529", "customer": "Herr Richter", "address": "Breite Straße, Pankow", "type": "pickup", "items": "4 shirts", "date": FRIDAY, "time": "15:45-16:15", "notes": "none"},
    {"id": "4530", "customer": "the Vogels", "address": "Karl-Marx-Allee, Mitte", "type": "delivery", "items": "bedding set", "date": FRIDAY, "time": "16:30-17:00", "notes": "none"},
    # --- Saturday Dec 12 (tomorrow) ---
    {"id": "4531", "customer": "Frau Lindner", "address": "Oranienstraße, Kreuzberg", "type": "pickup", "items": "2 suits", "date": SATURDAY, "time": "09:00-09:30", "notes": "none"},
    {"id": "4532", "customer": "Herr Brandt", "address": "Schönhauser Allee, Prenzlauer Berg", "type": "delivery", "items": "4 shirts", "date": SATURDAY, "time": "09:45-10:15", "notes": "none"},
    {"id": "4533", "customer": "the Krugers", "address": "Karl-Marx-Straße, Neukölln", "type": "pickup", "items": "tablecloths", "date": SATURDAY, "time": "10:30-11:00", "notes": "none"},
    {"id": "4534", "customer": "Ms. Fischer", "address": "Wilmersdorfer Straße, Charlottenburg", "type": "delivery", "items": "1 wedding dress", "date": SATURDAY, "time": "11:15-11:45", "notes": "handle with care, wedding dress"},
    {"id": "4535", "customer": "Herr Zimmer", "address": "Warschauer Straße, Friedrichshain", "type": "pickup", "items": "gym kit, towels", "date": SATURDAY, "time": "12:00-12:30", "notes": "none"},
    {"id": "4536", "customer": "the Wagners", "address": "Seestraße, Wedding", "type": "delivery", "items": "3 dresses", "date": SATURDAY, "time": "13:30-14:00", "notes": "none"},
    {"id": "4537", "customer": "Frau Krause", "address": "Crellestraße, Schöneberg", "type": "pickup", "items": "duvet, 2 pillows", "date": SATURDAY, "time": "14:15-14:45", "notes": "none"},
    {"id": "4538", "customer": "Herr Baumann", "address": "Tempelhofer Weg, Tempelhof", "type": "delivery", "items": "2 suits", "date": SATURDAY, "time": "15:00-15:30", "notes": "none"},
    {"id": "4539", "customer": "the Beckers", "address": "Wollankstraße, Pankow", "type": "pickup", "items": "6 shirts", "date": SATURDAY, "time": "15:45-16:15", "notes": "none"},
    {"id": "4540", "customer": "Ms. Schulz", "address": "Torstraße, Mitte", "type": "delivery", "items": "coat, 2 scarves", "date": SATURDAY, "time": "16:30-17:00", "notes": "none"},
]

if __name__ == "__main__":
    default_agent.seed_route(ORDERS)
    friday = [o for o in ORDERS if o["date"] == FRIDAY]
    saturday = [o for o in ORDERS if o["date"] == SATURDAY]
    print(f"Seeded {len(ORDERS)} orders: {len(friday)} on Friday {FRIDAY}, {len(saturday)} on Saturday {SATURDAY}.")
    today_stop = default_agent.next_stop()
    print(f"Today's first stop: {today_stop}")
