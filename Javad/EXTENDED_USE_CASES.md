# Ava at work: extended use cases (after the hackathon)

**Owner:** Javad · **Status:** v0.1 · **Scope:** *not* built at the hackathon. We mention it in the pitch's "what's next", and it's the story for industrial customers.
**Test set:** [evals/scenarios_extended.yaml](evals/scenarios_extended.yaml)

The city companion is the first **skill pack** on a general core. The core stays the same in every setting: voice, eyes, location, local reasoning and no cloud. A new domain only adds a persona, a few tools and a local knowledge base.

```
            ┌───────────────────── Ava core (unchanged) ───────────────────────┐
 device ──► │ voice loop · look (camera) · location · local LLM/VLM · safety rules │
            └───────────────┬──────────────────────┬────────────────────────────┘
                 City pack  │    Delivery pack     │    Factory pack
          maps, places, search  route & stop tools,  manuals/SOP search, procedures,
                                proof photos, payment hazard reports, machine status
```

**Why "local" matters even more at work:** company data (customer addresses, production lines, manuals, photos from inside a factory) never leaves the site. That's often a hard requirement for industrial and logistics customers (GDPR, works councils, trade secrets). It also keeps working with bad reception: a basement, a warehouse or a factory hall.

| | City (hackathon) | Delivery driver | Factory worker |
|---|---|---|---|
| Device today | Phone PWA | Phone in a holder / PWA | Phone on a lanyard / PWA |
| Device later | Smart glasses | Smart glasses + earpiece | **Industrial smart glasses** (hands are busy, often gloved) |
| "Brain" | Laptop in a backpack | Laptop / mini-PC in the van | **On-site server** for the whole hall |
| Knowledge | OSM + web | The company's dispatch system | Manuals, SOPs, safety data sheets, machine data |

---

## D. Delivery driver (the Cleany24 pickup and delivery model)

**Context:** a Berlin textile-cleaning business with a city-wide pickup and delivery service, built on the team's own platform, which already has a driver PWA. Drivers run three flows:
- **Pickup** from customers: route, item photos, payment confirmation (cash/card, sometimes a partial deposit), agreeing a return appointment.
- **Return** to customers: signature, "nobody home" attempts, a call-the-customer link.
- **Laundry transfer** to and from the cleaning facility: check off every item so nothing is left behind.

Today all of this is **tapping on a phone**. Ava turns it into **voice and camera**, so the driver keeps their hands on the wheel and the goods, and their eyes on the road.

### Persona
**"Murat"**: a driver with 15–25 stops a day, mostly in Berlin's inner districts. He drives a van, climbs stairs, juggles bags and has gloves on in winter. Reception goes in courtyards, stairwells and basements.

### What Ava does for him

| # | Situation | Driver says | Ava does | Tool (new) |
|---|---|---|---|---|
| D1 | Start of shift | "What's my day?" | "Eleven stops: 7 pickups, 3 returns, 1 laundry run. First pickup at 9 in Prenzlauer Berg." | `get_route` |
| D2 | Next stop | "Next stop." | Name, address, floor/courtyard notes, door code (if the customer gave one), payment method. Starts navigation. | `next_stop`, `directions` |
| D3 | Finding the door | *(camera)* "Which entrance is Hinterhaus B?" | Reads the courtyard signs and says which door. | `look` |
| D4 | Customer not home | "Nobody's home." | Logs a failed attempt with time and GPS. Asks: "Should I call the customer or move on?" | `report_not_home` |
| D5 | Item proof | "Photo of the items." / *(points camera)* | Takes the photo, attaches it to the booking and counts the items it sees: "I count 4 shirts and 1 duvet. The booking says 5 items, matches." | `look`, `attach_photo` |
| D6 | Payment | "Paid 40 euros cash." | Marks it paid (cash, €40). Repeats it back for confirmation: "Forty euros cash, correct?" | `confirm_payment` |
| D7 | Partial payment | "She paid 20 now, the rest at return." | Records a €20 deposit and states the remaining balance. | `confirm_payment` |
| D8 | Laundry transfer | "Checking out items at the laundry." | Reads the expected items one by one and waits for "yes" or "missing" for each. Only confirms when all are checked. | `transfer_checklist` |
| D9 | Return appointment | "Customer wants Thursday afternoon." | Checks free slots: "Thursday 2 to 4 or 4 to 6?" | `return_slots`, `book_return` |
| D10 | Running late | "I'm running 20 minutes late." | Says which next customers are affected and offers to notify them (with the driver's confirmation). | `notify_customer` |
| D11 | Problem | "The bag is torn, one shirt has a stain." | Takes a photo and opens a damage note on the booking for the office. | `look`, `report_issue` |
| D12 | End of shift | "Wrap up." | "10 of 11 done, 1 failed attempt rescheduled, €210 cash collected." | `shift_summary` |

### Rules specific to delivery
- **Never while driving:** Ava doesn't ask for camera or screen actions while the van is moving (GPS speed over ~10 km/h). She postpones: "I'll show you when you've parked."
- **Money and status changes are read back** before they're saved ("Forty euros cash, correct?"), and are reversible (the platform already supports undo).
- **No completion claim without the server:** like the existing PWA, Ava only says "done" after the backend confirms. Offline, she says "saved, will sync when you have signal."
- **Customer data stays on the device or the company server.** Ava never reads out more personal data than the task needs.

### How it would plug in
The tools are thin wrappers over the **existing driver API**, using the driver's own session and permissions. No new backend is needed for D1, D2, D4, D5, D6, D7, D8 and D11. Only notifications (D10) and the summary (D12) are new endpoints.

---

## M. Manufacturing worker: safety and technical instruction

### Persona
**"Lena"**: a machine operator and maintenance technician in a mid-sized factory (metal parts / packaging). She has gloves, ear protection and both hands busy, works shifts, and often alone at night. She knows her line well but not every machine or tool.

### What Ava does for her

| # | Situation | Worker says | Ava does | Tool (new) |
|---|---|---|---|---|
| M1 | **Pre-task safety check** | "I'm about to change the blade on press 4." | Walks her through the lock-out/tag-out (LOTO) steps from the SOP, one at a time, and waits for "done" after each. Doesn't continue if she skips one. | `get_procedure` |
| M2 | **PPE check** | *(camera on herself or the area)* "Am I good to go?" | Checks for the PPE required at this station: "I see gloves and glasses. This station also needs hearing protection." | `look`, `station_requirements` |
| M3 | **Hazard spotted** | "There's oil on the floor next to line 2." | Takes a photo and logs a hazard report with location and time. Tells the shift lead. "Reported. Put up a warning cone if you have one." | `look`, `report_hazard` |
| M4 | **Tool instruction** | "How do I set the torque on this wrench?" *(camera on the tool)* | Identifies the model from the label, finds the manual section and gives the steps one at a time. | `look`, `search_manuals` |
| M5 | **Spec lookup** | "What torque for the M10 bolts on the gearbox cover?" | Answers from the maintenance manual and names the source: "45 newton-metres, maintenance manual section 6.2." | `search_manuals` |
| M6 | **Error code** | *(camera on the HMI screen)* "What does this error mean?" | Reads the code and explains its meaning and the first fix from the manual. Says when it's maintenance-only. | `look`, `search_manuals` |
| M7 | **Chemical safety** | "What do I do if this gets on my skin?" *(camera on the canister label)* | Reads the product, then gives first-aid steps from its safety data sheet (SDS). | `look`, `search_sds` |
| M8 | **Gauge reading** | "Read the pressure gauge." | Reads the value and compares it with the allowed range from the SOP: "4.2 bar, within 3.5 to 5." | `look`, `get_procedure` |
| M9 | **Machine status** | "Is line 3 running?" | Status, current order, last stop reason. | `machine_status` (MES/OPC-UA, later) |
| M10 | **Shift handover** | "Note for the next shift: press 4 blade is worn, change soon." | Saves a voice note on the machine's log. Reads open notes at the start of the next shift. | `add_shift_note` |
| M11 | **Lone worker / emergency** | "I'm hurt." / no answer after a fall | Gives calm instructions, alerts the shift lead/first-aider with her location and offers to call 112. | `alert_supervisor` |
| M12 | **Training** | "Quiz me on the press-4 safety rules." | Asks 3 questions from the SOP and corrects the answers. | `get_procedure` |

### Rules specific to the factory (non-negotiable)
- **Ava is not the safety authority.** She guides people through the **company's own** approved procedures and never invents steps. When the manual doesn't cover it: "I don't have that in the manuals. Ask your shift lead before you continue."
- **She never helps bypass safety devices** (guards, interlocks, light curtains, LOTO), whatever reason she's given.
- **Stop-work comes first:** if something looks dangerous, the first sentence is always "Stop and step back", then the details.
- **Every answer names its source** (document and section), so it can be checked.
- **She doesn't rate or track individual workers.** Photos and notes are about machines and hazards, not about people's performance (a works-council requirement in Germany).

### How it would plug in
- `search_manuals` / `search_sds` / `get_procedure`: a **local document index** (RAG) over the company's PDFs. Embeddings + vector search on the same server keep everything offline.
- `report_hazard` / `add_shift_note` / `alert_supervisor`: write into the company's existing system (ticketing/CMMS), or start with a simple local log plus a message to the supervisor's phone.
- `machine_status`: later, through MES / OPC-UA.

---

## G. Path to smart glasses

The design already fits glasses, because the device is only **senses + speaker**. Everything else lives on the server.

| What changes | Phone (now) | Glasses (later) |
|---|---|---|
| Client | PWA in the browser | Thin native app or the glasses' browser. **Same CONTRACT** (WebRTC audio + data-channel messages). |
| Camera | Held up when needed | First-person view, always pointing where the user looks. `look` gets much better and can run on request or every few seconds. |
| Audio | Earbuds | Open-ear speakers or bone conduction; a noise-cancelling mic matters in factories. |
| Input | Voice + buttons | Voice-only + a touchpad/button on the frame. A wake word becomes necessary. |
| Display | Phone screen | None, or a small HUD for the next turn, a checklist step or a warning. A new `hud` message would be a small contract addition. |
| Compute | Laptop in a backpack | Phone/van PC/on-site server, the same split we're proving now. |

**What to keep in mind now so the move is cheap:**
1. Keep the client thin: no logic in the PWA that glasses would need to copy.
2. Every interaction must work by voice alone (the screen is optional).
3. Keep `look` tolerant of first-person, slightly blurry frames.
4. Keep the domain pieces (persona, tools, knowledge base) as plug-ins, not mixed into the core.

---

## For the pitch (one line, one slide at most)
> "Today Ava guides you through Berlin. The same core, with a different skill pack, guides a delivery driver through their route and a factory worker through a safety procedure, on smart glasses, with no data ever leaving the company."
