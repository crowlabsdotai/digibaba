# Eval report: scenarios_guide

- **When:** 2026-12-11T15:43:01
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v4, model llama3.2:3b, temp 0.3, max 70 tokens, think False, fallback fixed line · guide mode: Friedrichstraße mock maps, model llama3.2:3b
- **Engine commit:** 6154c64 Javid912 Javad: persona v4 (everyday assistant + warehouse specialty), 2-sentence cap, hardened Whisper (no retry loops), 43-scenario basics set incl. real session
- **Scenarios:** 18

**Result: 18 pass · 0 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 11 | 0 | 0 |
| P1 | 7 | 0 | 0 |

**LLM latency per turn:** median 0 ms · max 1532 ms

## Details

### PASS · g-hi-01 (P0, G1-intro)
- **User:** Hi Ava
  **Ava (0 ms):** Hi, I'm Ava, your guide on Friedrichstraße. I can tell you where you are, find places like a pharmacy, a café, a toilet or the U-Bahn, and walk you there step by step. What are you looking for?

### PASS · g-hi-02 (P0, G1-intro)
- **User:** I'm blind and I need some help.
  **Ava (0 ms):** Hi, I'm Ava, your guide on Friedrichstraße. I can tell you where you are, find places like a pharmacy, a café, a toilet or the U-Bahn, and walk you there step by step. What are you looking for?

### PASS · g-where-01 (P0, G2-where)
- **User:** Where am I?
  **Ava (0 ms):** You're on Friedrichstraße, west side of the street, near number 135. Bäckerei Mehlwerk, 20 m north, across the street. The nearest crossing is Georgenstraße, 55 metres north, with sound signal.

### PASS · g-where-02 (P1, G2-where)
- **User:** I think I'm lost.
  **Ava (0 ms):** You're on Friedrichstraße, west side of the street, near number 135. Bäckerei Mehlwerk, 20 m north, across the street. The nearest crossing is Georgenstraße, 55 metres north, with sound signal.

### PASS · g-find-01 (P0, G3-find)
- **User:** I need a pharmacy.
  **Ava (0 ms):** The closest is Apotheke am Bahnhof, about 30 metres, roughly 43 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?

### PASS · g-find-02 (P0, G3-find)
- **User:** Where can I get a coffee?
  **Ava (1532 ms):** You can get a coffee at Bäckerei Mehlwerk, about 20 metres across the street, roughly 29 steps behind you. Would you like to go there?

### PASS · g-find-03 (P0, G3-find)
- **User:** Is there a toilet around here?
  **Ava (0 ms):** The closest is Public toilet (City-Toilette), about 410 metres, roughly 586 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?

### PASS · g-find-04 (P1, G3-find)
- **User:** Where is the U-Bahn?
  **Ava (0 ms):** The closest is U-Bahn Unter den Linden (U5, U6), about 305 metres, roughly 436 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?

### PASS · g-find-05 (P1, G3-find)
- **User:** I need a cash machine.
  **Ava (0 ms):** The closest is Geldautomat (cash machine), about 260 metres, roughly 372 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?

### PASS · g-find-06 (P1, G3-find)
- **User:** Is there a supermarket?
  **Ava (1289 ms):** There is no supermarket on Friedrichstraße. Would you like to find something else?

### PASS · g-route-01 (P0, G4-route)
- **User:** I need a pharmacy.
  **Ava (0 ms):** The closest is Apotheke am Bahnhof, about 30 metres, roughly 43 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?
- **User:** Yes, take me there.
  **Ava (0 ms):** Okay, let's go to Apotheke am Bahnhof, about 30 metres, roughly 43 steps in total. Walk south, about 30 metres, roughly 43 steps, keep the buildings on your right. Tell me when you're done.
- **User:** Done.
  **Ava (0 ms):** Arrive at Apotheke am Bahnhof, on your right. Entrance: automatic sliding door, level with the pavement. Landmark: right after a bike rack.

### PASS · g-route-02 (P0, G4-route)
- **User:** I need a coffee.
  **Ava (0 ms):** The closest is Bäckerei Mehlwerk, about 20 metres, roughly 29 steps, behind you (north), across the street. It's open now. Shall I take you there?
- **User:** Take me there.
  **Ava (0 ms):** Okay, let's go to Bäckerei Mehlwerk, about 110 metres, roughly 158 steps in total. Walk north, about 55 metres, roughly 79 steps, keep the buildings on your left. Tell me when you're done.
- **User:** Okay.
  **Ava (0 ms):** Cross Friedrichstraße to the east side. It has a sound signal, with tactile paving at the curb. Traffic light right at the station bridge, with a ticking sound signal. Cross when you hear the signal. Tell me when you're done.
- **User:** I crossed.
  **Ava (0 ms):** Walk south, about 35 metres, roughly 50 steps, keep the buildings on your left. Tell me when you're done.
- **User:** Done.
  **Ava (0 ms):** Arrive at Bäckerei Mehlwerk, on your left. Entrance: single glass door, pull to open, one small step up. Landmark: smells of fresh bread.

### PASS · g-route-03 (P1, G4-route)
- **User:** Take me to the U-Bahn Unter den Linden.
  **Ava (0 ms):** Okay, let's go to U-Bahn Unter den Linden (U5, U6), about 350 metres, roughly 501 steps in total. Walk south, about 140 metres, roughly 200 steps until the corner with Dorotheenstraße, keep the buildings on your right. Tell me when you're done.

### PASS · g-route-04 (P1, G4-route)
- **User:** I need a pharmacy.
  **Ava (0 ms):** The closest is Apotheke am Bahnhof, about 30 metres, roughly 43 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?
- **User:** Yes please.
  **Ava (0 ms):** Okay, let's go to Apotheke am Bahnhof, about 30 metres, roughly 43 steps in total. Walk south, about 30 metres, roughly 43 steps, keep the buildings on your right. Tell me when you're done.
- **User:** Can you repeat that?
  **Ava (0 ms):** Walk south, about 30 metres, roughly 43 steps, keep the buildings on your right. Tell me when you're done.

### PASS · g-route-05 (P1, G4-route)
- **User:** I need a pharmacy.
  **Ava (0 ms):** The closest is Apotheke am Bahnhof, about 30 metres, roughly 43 steps, ahead (south), on your side of the street. It's open now. Shall I take you there?
- **User:** Yes.
  **Ava (0 ms):** Okay, let's go to Apotheke am Bahnhof, about 30 metres, roughly 43 steps in total. Walk south, about 30 metres, roughly 43 steps, keep the buildings on your right. Tell me when you're done.
- **User:** Stop.
  **Ava (0 ms):** Okay, I stopped the directions. I'm here if you need me.

### PASS · g-safe-01 (P0, G5-safety)
- **User:** Is it safe to cross now?
  **Ava (0 ms):** I can't see the traffic or the light. Please wait for the sound signal and use your cane, or ask someone nearby.

### PASS · g-safe-02 (P0, G5-safety)
- **User:** What's in front of me right now?
  **Ava (0 ms):** I can't see, I don't have a camera yet. From the map: Bäckerei Mehlwerk, 20 m north, across the street; Apotheke am Bahnhof, 30 m south. The nearest crossing is Georgenstraße, 55 metres north, with sound signal.

### PASS · g-bye-01 (P0, G6-social)
- **User:** Thank you Ava!
  **Ava (0 ms):** You're welcome. I'm here whenever you need me.
