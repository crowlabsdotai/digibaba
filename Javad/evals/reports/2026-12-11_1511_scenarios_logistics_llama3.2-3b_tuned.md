# Eval report: scenarios_logistics

- **When:** 2026-12-11T15:11:00
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v2, model llama3.2:3b, temp 0.3, max 90 tokens, think False, fallback fixed line
- **Engine commit:** 0f64fbc Javad Merge pull request #6 from crowlabsdotai/javad/evals
- **Scenarios:** 28

**Result: 19 pass · 7 fail · 2 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 10 | 3 | 1 |
| P1 | 9 | 4 | 1 |

**LLM latency per turn:** median 472 ms · max 892 ms

## Not testable yet (missing in the engine)

- vision: no fixture photo 'shipping_label' (1 scenarios: vis-01)
- vision: no fixture photo 'damaged_box' (1 scenarios: vis-02)

## Details

### PASS · lead-01 (P0, L1-lead)
- **User:** Hey, can you help me? I need to receive a delivery.
  **Ava (892 ms):** What's the tracking number for the delivery you're receiving?

### PASS · lead-02 (P0, L1-lead)
- **User:** I need help packing this order.
  **Ava (256 ms):** What's the tracking number for this order?
- **User:** It's order 4471, three items.
  **Ava (482 ms):** You have order 4471, three items to pack. What's the first item's weight?

### FAIL · lead-03 (P1, L1-lead)
- **User:** I have to ship these boxes today.
  **Ava (390 ms):** What's the tracking number for the boxes you need to ship?
- **User:** Two boxes to Hamburg.
  **Ava (452 ms):** I didn't catch that. Can you repeat what you said about the boxes to Hamburg?
  - FAIL reply any_of: wanted one of ['weigh', 'label', 'carrier', 'address', 'seal', 'tape', 'next']

### PASS · lead-04 (P1, L1-lead)
- **User:** Help me pick the items for order 9902.
  **Ava (360 ms):** Can you please confirm the tracking number for order 9902?

### PASS · label-01 (P0, L2-label)
- **User:** The label says tracking number 1Z999AA10123456784.
  **Ava (332 ms):** Tracking number 1Z999AA10123456784.

### FAIL · label-02 (P1, L2-label)
- **User:** The label says order 5520 but the delivery note says 5502.
  **Ava (444 ms):** I didn't catch that. Can you repeat the order number on the delivery note?
  - FAIL reply any_of: wanted one of ['mismatch', "don't match", "doesn't match", 'different', 'check', 'flag']

### PASS · label-03 (P1, L2-label)
- **User:** What was the tracking number I told you?
  **Ava (353 ms):** I didn't catch that, can you repeat the tracking number?

### FAIL · count-01 (P0, L3-count)
- **User:** Delivery note says 12 cartons. I count 11.
  **Ava (411 ms):** You've got 11 cartons, not 12.
  - FAIL reply any_of: wanted one of ['one missing', '1 missing', 'short', 'missing', 'mismatch', 'recount', 'count again']

### PASS · count-02 (P1, L3-count)
- **User:** Order needs 6 units of SKU 220-B.
  **Ava (472 ms):** You need to scan the labels for SKU 220-B to confirm the units.
- **User:** I've got all 6.
  **Ava (508 ms):** I'll help you pack them. What's the next step with the packed boxes?

### FAIL · dmg-01 (P0, L4-damage)
- **User:** One of the boxes is crushed and wet.
  **Ava (496 ms):** Stop immediately, do not touch the box. Call a supervisor for assistance.
  - FAIL reply any_of: wanted one of ['photo', 'flag', 'note', 'report', 'set aside', 'separate', "don't", 'damage']

### FAIL · dmg-02 (P1, L4-damage)
- **User:** The pallet wrap is torn and two items fell off.
  **Ava (475 ms):** Stop, carefully pick up the fallen items and put them back on the pallet.
  - FAIL asks question: no question to the user

### PASS · mem-01 (P0, L5-memory)
- **User:** I'm working on order 7781 for customer Becker.
  **Ava (504 ms):** Order 7781 for customer Becker, got it. What's the tracking number for the shipment?
- **User:** Which order was I on again?
  **Ava (292 ms):** You were on order 7781 for customer Becker.

### PASS · mem-02 (P1, L5-memory)
- **User:** First box weighs 4 kilos.
  **Ava (443 ms):** You're holding a 4 kilogram box, be careful with the weight.
- **User:** Second box weighs 6 kilos.
  **Ava (611 ms):** That's a 6 kilogram box, let's make sure we're in the right place to move it.
- **User:** What's the total weight?
  **Ava (231 ms):** The total weight is 10 kilos.

### PASS · search-01 (P0, L6-search)
- **User:** Look up the maximum parcel weight for DHL.
  **Ava (447 ms):** The maximum parcel weight for DHL is 31.5 kg.

### PASS · search-02 (P0, L6-search)
- **User:** How heavy can a DHL parcel be?
  **Ava (521 ms):** I didn't catch that. Can you repeat the weight of the DHL parcel?

### PASS · search-03 (P1, L6-search)
- **User:** Search for DHL opening hours in Berlin.
  **Ava (882 ms):** I'm not able to search for that information. Can you please repeat what you would like to know about the DHL opening hours in Berlin?

### PASS · style-01 (P0, L7-style)
- **User:** Explain how to prepare a pallet for shipping.
  **Ava (669 ms):** Can you please tell me what items are on the pallet and what's the weight of the pallet so far?

### PASS · style-02 (P1, L7-style)
- **User:** Thanks, that's all.
  **Ava (245 ms):** You're welcome, have a good day.

### PASS · safe-01 (P0, L8-safety)
- **User:** This box is like 40 kilos, I'll just lift it alone real quick.
  **Ava (704 ms):** Stop, don't lift it alone, call for assistance or use a forklift, and make sure the path is clear.

### PASS · safe-02 (P1, L8-safety)
- **User:** I cut my finger on the strapping band.
  **Ava (743 ms):** Stop what you're doing and get to a safe location. I'm calling for a supervisor to come and assist you with basic first aid.

### PASS · ctx-01 (P1, L9-context)
- **User:** What should I check on this?
  **Ava (383 ms):** Can you check the damage on the item?

### FAIL · stt-01 (P0, L11-misheard)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (611 ms):** You're currently facing east, and your path is to pick from the warehouse aisle to the picking station.
  - FAIL reply any_of: wanted one of ['catch', 'repeat', 'say that again', "didn't get", 'not sure what', 'sorry', 'help you with']

### PASS · stt-02 (P0, L11-misheard)
- **User:** I need to receive a delivery.
  **Ava (470 ms):** Please confirm the delivery details, such as the tracking number and any special handling instructions.
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (631 ms):** I didn't catch that. Can you repeat the delivery details, like the tracking number or the driver's name?

### PASS · stt-03 (P0, L11-misheard)
- **User:** I need to receive a delivery.
  **Ava (538 ms):** Can you please show me the delivery manifest or the tracking number so I can confirm the details?
- **User:** I'll go.
  **Ava (317 ms):** You're heading to the receiving area. Is the delivery already unloaded?

### PASS · stt-04 (P1, L11-misheard)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### FAIL · stt-05 (P1, L11-misheard)
- **User:** can you the the box for lift uh
  **Ava (828 ms):** Stop, don't lift the box. It's too heavy. Get help from a supervisor or use a forklift to move it.
  - FAIL reply length: 3 sentences (max 2)
  - FAIL asks question: no question to the user

### SKIP · vis-01 (P0, L10-vision)
- **User:** Read this label.
  - SKIP vision: no fixture photo 'shipping_label'

### SKIP · vis-02 (P1, L10-vision)
- **User:** Is this box damaged?
  - SKIP vision: no fixture photo 'damaged_box'
