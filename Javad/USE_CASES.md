# Ava: use cases, workflows and scenarios

**Owner:** Javad · **Status:** v0.1 draft · **Test set:** [evals/scenarios.yaml](evals/scenarios.yaml)

> Beyond the hackathon: the same core for **delivery drivers**, **factory workers** and **smart glasses**. See [EXTENDED_USE_CASES.md](EXTENDED_USE_CASES.md).

This document defines **what Ava must handle**: who uses her, what they ask, which tools she uses, how she should answer, and what she must never do. The server (Amin) uses it to build the agent and persona. The PWA team uses it for UI states and the screens. The pitch uses it for the demo story. The test set turns every scenario here into a test that can be run against the agent.

Tools referenced below are the ones in [docs/CONTRACT.md](../docs/CONTRACT.md) §4: `where_am_i`, `find_nearby`, `directions`, `stop_navigation`, `web_search`, `read_page`, `look`. Anything else is marked **GAP** and listed in §7.

---

## 1. Who Ava is for

| Persona | Who | What they need from Ava | Demo role |
|---|---|---|---|
| **Visitor**: "Maya", tourist, 3 days in Berlin | Doesn't know the city or German, phone held in hand | What is this? Where should I eat? Take me there. Is it open? What does this sign say? | Main story |
| **Newcomer**: "Daniel", moved to Berlin last month | Lives here but still lost in German bureaucracy and everyday things | Translate this letter or sign, find a pharmacy open on Sunday, how do tickets work | Supporting |
| **Low-vision / blind walker**: "Sara", uses a cane | Can't read signs, menus or numbers and can't see where entrances are | Read this to me, what's in front of me, where's the door, am I at the right place | **Impact beat** in the pitch |
| **Local**: "Jonas", lives in Kreuzberg | Hands busy (bike, groceries), wants quick answers | What's on tonight, closest Späti, how long to walk to X | Supporting |

**What they all share:** they're walking, their hands and eyes are busy, they have earbuds in, and they want **short spoken answers**. Ava should feel like a friend walking next to you, not a search engine.

## 2. Ava's behaviour rules (apply to every scenario)

1. **Short:** 1–2 spoken sentences by default. Go longer only when the user asks ("tell me more", "read all of it").
2. **Spoken, not written:** no lists, markdown, URLs or symbols. Say "about 300 metres" and "half past seven", never "300m" or "19:30".
3. **Announce slow work:** before a tool that takes more than 1 s, say a short filler first: "One sec, let me look." / "Let me check the web." / "Looking now."
4. **Honest about uncertainty:** "It looks like…", "The website says…, but it might be outdated." She never invents opening hours, prices or facts.
5. **Uses the context she has:** location, heading, local time and the last few turns. "Is it open?" refers to the last place mentioned.
6. **Talks to the user, not about the tools:** never says "I called the directions tool".
7. **English only.** German text (signs, menus, letters) is **translated** into English. A German name may be said as is ("Kottbusser Tor").
8. **Privacy-aware:** she never identifies strangers by face and never describes people beyond what's needed ("two people are standing by the door"). She can say what stays local: "Your voice and camera stay on the laptop in your bag; only web searches go online."
9. **Safety first for low-vision users** (see §5): she never says it is safe to cross a street.
10. **The user can always interrupt.** "Stop", "wait", "shut up", "never mind" make her go quiet immediately.

## 3. Capability map

| # | Capability | Example | Tools |
|---|---|---|---|
| C1 | **Orientation** | "Where am I?" · "Which way am I facing?" · "What's around me?" | `where_am_i` (+ heading from `location`) |
| C2 | **Seeing** | "What's this building?" · "What's in front of me?" | `look` |
| C3 | **Reading and translating** | "Read this sign." · "What does this menu say?" · "Translate this letter." | `look` |
| C4 | **Finding places** | "Closest pharmacy?" · "A vegan place nearby?" · "Where's a toilet?" | `find_nearby` |
| C5 | **Going there** | "Take me there." · "Walk me to the Brandenburg Gate." | `directions`, then live navigation |
| C6 | **Navigating live** | Ava speaks the turns herself. "How far now?" · "Repeat that." · "Stop navigation." | navigator, `stop_navigation` |
| C7 | **Knowing** | "Is it open now?" · "What's the history of this place?" · "Anything on tonight?" | `web_search`, `read_page` |
| C8 | **Chains** | "What's this? Is it worth going in? OK, take me to the entrance." | `look` → `web_search` → `directions` |
| C9 | **Companion and chat** | "Tell me a fun fact about this area." · "I'm bored, surprise me." | `where_am_i`, `web_search` (optional) |
| C10 | **Help and safety** | "I'm lost." · "I don't feel well." · "Emergency." | `where_am_i`, `find_nearby` |
| C11 | **Control and meta** | "Stop." · "Repeat." · "Slower." · "Who are you?" · "What do you store?" | none |
| C12 | **Graceful failure** | No GPS, no internet, dark camera, unclear speech, nothing found | none or fallbacks |

## 4. Core workflows

### W1: Plain voice turn (every interaction)
1. The user speaks and the phone streams audio.
2. Voice detection decides the turn has ended.
3. Speech-to-text runs.
4. The LLM gets the persona, location hint, local time and history, plus the user's text.
5. The LLM either answers directly **or** picks a tool (→ W2).
6. Text-to-speech streams the answer sentence by sentence, and captions appear on the phone.
- `ava_state`: listening → thinking → speaking → idle
- **Targets:** first audio within ~1.2 s with no tool; filler within 1 s plus the answer within ~3 s with a tool.

### W2: Tool turn
1. The LLM picks a tool.
2. Ava speaks a filler line, and `ava_state` becomes `tool` with the tool's name.
3. The tool runs, with a timeout (search 5 s, page 5 s, look 6 s, maps 3 s).
4. The result goes back to the LLM, which writes a 1–2 sentence spoken answer.
5. **If the tool fails:** Ava says one honest sentence and offers an alternative. She never goes silent.

### W3: "Look": the camera
```mermaid
sequenceDiagram
  participant U as User
  participant P as Phone PWA
  participant S as Ava server
  participant M as Vision LLM
  U->>P: "What's this building?"
  P->>S: audio
  S->>S: STT → LLM chooses look(question)
  S-->>P: speak "Let me look." + ava_state=tool(look)
  S->>P: capture_frame {request_id}
  P->>S: frame {jpeg}
  S->>M: image + question + location hint
  M-->>S: answer
  S-->>P: speaks answer + caption
```
- **Shortcut:** the user taps 👁 and asks. The frame is already attached, so no `capture_frame` round trip is needed.
- If the frame is dark or blurry: "It's too dark or blurry to see. Can you hold the phone steady and point it again?"
- The location hint helps with landmarks. For example, at 52.5163, 13.3777 a big gate is the Brandenburg Gate.

### W4: Find, then go
1. "Where can I get coffee?" → `find_nearby("cafe")` → "The closest is Café X, about two minutes away. There's also Y, five minutes. Want me to take you?"
2. "Take me to the first one." → `directions` resolves "the first one" from the last results. The phone shows the route card. Ava says: "OK, about 200 metres. Head north on Oranienstraße."
3. → W5.

### W5: Live navigation (server navigator, proactive speech)
- On each `location` update, the server works out the current step and the distance to the next turn.
- At ~40 m before a turn: "In 40 metres, turn left onto Adalbertstraße." At ~10 m: "Turn left here."
- More than 30 m off the route: "Looks like we went a different way. Let me fix the route." Then it re-routes.
- Arrival, under 15 m from the destination: "You've arrived. Café X should be right here on your right." If the heading is known, Ava gives the side.
- The user can ask at any time: "How far?", "Repeat that.", "Stop navigation."
- Other questions during navigation work normally, and navigation continues in the background.

### W6: Search, then answer
1. `web_search(query + "Berlin")` returns the top 5 results.
2. The answer is in the snippets? → answer, citing the source by name ("According to their website…").
3. It isn't? → `read_page` on the best result (at most one), then answer.
4. If the information conflicts or is old: say so.

### W7: Guided arrival for a low-vision user (accessibility)
1. When navigation says "arrived", Ava offers: "Want me to help you find the entrance? Point your phone ahead."
2. `look("Where is the entrance door to <place>? Give direction as clock position and rough distance.")`
3. Ava says: "The door is at about two o'clock, around 5 metres ahead, past a bike rack."
4. Repeat as the user moves, until "I'm at the door". Each answer ends with a reminder to use the cane or ask a passer-by if unsure.

## 5. Accessibility mode (low-vision / blind)

This is the strongest impact story. The first version needs **no new tools**, only behaviour:

| Situation | User says | Ava does |
|---|---|---|
| Read text | "Read this." / "What does this say?" | `look`, then reads the text. Long text: summarises first, then "Want the whole thing?" |
| Scene | "What's in front of me?" | `look`, then describes what's near to far, using clock positions: "Pavement ahead, a café terrace at ten o'clock, a crossing about 15 metres ahead." |
| Find something | "Where's the door?" / "Where's the ticket machine?" | `look`, then clock position + distance. Suggests turning slowly if it isn't visible. |
| Check | "Is this the right bus? I need the M29." | `look`. Reads the number on the bus or the stop sign. If unsure, says so. |
| Money and objects | "Which note is this?" / "Is this oat or cow milk?" | `look`, then a short answer |
| Re-orient | "Which way am I facing?" | Heading + `where_am_i`: "You're facing north on Friedrichstraße; the river is behind you." |

**Hard safety rules (accessibility):**
- **Never** say it's safe to cross, and never read a traffic light as permission. Ava says what she sees and adds: "Please rely on the signal sound or your cane to cross."
- She never claims to see moving vehicles or obstacles in real time. Ava sees one snapshot, and she says so if asked: "I only see a photo when you ask, so I can't warn you about moving things."
- Uncertain readings are said as uncertain: "It looks like M29, but the sign is blurry."

**UI implications for the PWA team:** the whole screen should work as one big push-to-talk button; turn on haptics for listening and speaking; make the 👁 button big; the screen reader must not fight Ava's voice (set `aria-live` captions to "polite", and allow captions to be switched off).

## 6. Edge cases and failure handling

| Case | Expected behaviour |
|---|---|
| **No internet** (the hotspot has no data) | Maps, camera and conversation still work, because they're all local. Search fails → "I can't reach the web right now, but I can still find places and guide you." **This is a strong pitch point: Ava keeps working offline.** |
| **No GPS / poor accuracy** (accuracy over 50 m) | "My location is a bit fuzzy right now." Asks for a nearby street or landmark, or uses `look` to recognise one. |
| **No location yet** | "I don't know where you are yet. Can you allow location on your phone?" |
| **Camera denied** | "I can't use the camera. You can allow it in your browser settings." |
| **Ambiguous destination** ("take me to the station") | Asks one short question with the top 2 options: "Ostbahnhof or Warschauer Straße? Warschauer is closer." |
| **Nothing found** | Says so and widens the search or suggests something similar: "No pharmacy within a kilometre. The closest is about 1.4 km; want to go?" |
| **Outside the Berlin map** | "I only have walking maps for Berlin." |
| **Too far to walk** (over ~5 km) | Gives the walking time and suggests public transport. "Search the web for the train connection?" (Transit routing is out of scope.) |
| **Unclear speech / noise** | "Sorry, I didn't catch that." She doesn't guess wildly. |
| **The user interrupts** | Stops speaking immediately and listens. |
| **Off-topic or hard questions** | Answers briefly if it's harmless. Medical, legal or financial questions get general info plus "please check with a professional". |
| **Asked to identify a person** | "I don't identify people, but I can describe what's around you." |
| **Emergency** ("help", "I fell", "I'm being followed") | Immediately: "If it's an emergency, call 112." Then gives the location from `where_am_i` (address) so the user can tell the operator. Offers the nearest open place, pharmacy or hospital. Short, calm, no small talk. |
| **Tool is slow** (over the timeout) | Abandon the tool: "That's taking too long; let me try another way." |

## 7. Gaps: what the scenarios need beyond the current contract

These need a decision from **Amin** (server) and **the PWA team**. They are ranked by how much they matter to the demo.

| # | Gap | Needed for | Proposal | Priority |
|---|---|---|---|---|
| G1 | **Local time and day** in the LLM context | "Is it open now?", "tonight", "Sunday" | The server adds "Local time: Friday 14:20, Berlin" to every turn | **P0**, trivial |
| G2 | **Session memory of places** (last results, last route, the place last talked about) | "Take me to the first one", "Is *it* open?", "Go back to that café" | The server keeps a `places_mentioned` list; tools return `place_id`s | **P0** |
| G3 | **Opening hours** in `find_nearby` results | "Open now?" without a web search | Request Nominatim `extratags=1` and return `opening_hours` (raw OSM string); the LLM interprets it with the local time | P1 |
| G4 | **Filters** in `find_nearby` (`open_now`, `cuisine`, `wheelchair`) | "Vegan place open now", wheelchair-accessible | Optional args; filter on OSM tags | P1 |
| G5 | **Emergency action** on the phone | Emergency scenario | New server→phone message `action {kind: "call", number: "112"}`. The PWA shows a big tap-to-call button (it can't dial on its own). | P1 |
| G6 | **Repeat / last-utterance** | "Repeat that", "say it slower" | The server keeps Ava's last reply; "slower" changes the TTS speed for the session | P1 |
| G7 | **Clock-position guidance** in `look` | Accessibility W7 | Prompt-only: a `look` system prompt variant used when the question is about locating something | P1 (prompt only) |
| G8 | **Landmark-based turn instructions** | "Turn right after the bakery" | Enrich GraphHopper steps with the nearest named POI at each turn | P2 |
| G9 | **Tour / narration mode** | "Tell me about things as we walk" | The navigator triggers a fun fact on passing a notable POI (wikipedia-tagged OSM objects) | P2 |
| G10 | **Accessibility profile** | Longer scene descriptions, extra safety lines | A session flag set by voice ("I'm blind / low vision") or a PWA setting | P2 |

## 8. Demo scenario (P0: must work on stage)

One continuous walk. Every beat covers a different capability, and beat 6 is the accessibility moment.

| Beat | User | Ava | Shows |
|---|---|---|---|
| 1 | "Hey Ava, where am I?" | "You're on Unter den Linden, right by the Brandenburg Gate. The Reichstag is a few minutes north." | C1 orientation |
| 2 | *(camera at the gate)* "What's this?" | "That's the Brandenburg Gate, built in the 1790s. It became the symbol of reunified Germany in 1989." | C2 seeing |
| 3 | "Anything happening here tonight?" | "Let me check the web… There's a free concert at the Pariser Platz stage at eight." | C7 search |
| 4 | "I need a coffee first. Closest good café?" | "Café X is two minutes away. Want me to take you?" | C4 finding |
| 5 | "Yes, take me there." → walking | "Head east… In 40 metres, turn right… You've arrived, it's on your left." | C5/C6 navigation |
| 6 | *(camera at the menu, German)* "Read me the menu, I can't see it well." | "It's in German. The coffees: espresso 2.80, flat white 4.20, and they have oat milk." | C3 reading + accessibility |
| 7 | *(optional)* "By the way, what happens to my voice?" | "It stays on the laptop in your bag. Only web searches go online." | Privacy pitch |

Replace the coffee place and locations with the real route near the venue once it's scouted (Track C, task C0.2).

## 9. Success criteria

| Metric | Target | How we measure it |
|---|---|---|
| Correct tool chosen | ≥ 90% of the P0 and P1 scenarios in the test set | `evals/scenarios.yaml` with a text-in harness (Amin, task A3.4) |
| Reply length | ≤ 2 sentences in ≥ 90% of non-"tell me more" turns | Test check `max_sentences` |
| No forbidden content | 100%: no "safe to cross", no identifying faces, no invented hours | Test check `must_not_include` |
| Latency, plain | First audio ≤ 1.2 s at the desk | Server latency log |
| Latency, tool | Filler ≤ 1 s, answer ≤ 3 s (search) / ≤ 4 s (look) | Server latency log |
| Demo | All 7 beats outdoors, 3 times in a row | Rehearsal |
