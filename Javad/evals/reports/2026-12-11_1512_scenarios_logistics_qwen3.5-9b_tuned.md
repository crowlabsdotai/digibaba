# Eval report: scenarios_logistics

- **When:** 2026-12-11T15:12:46
- **Engine:** agent.py in-process · model qwen3.5:9b · vlm none · tuned: persona v2, model qwen3.5:9b, temp 0.3, max 90 tokens, think False, fallback fixed line
- **Engine commit:** 0f64fbc Javad Merge pull request #6 from crowlabsdotai/javad/evals
- **Scenarios:** 28

**Result: 23 pass · 3 fail · 2 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 12 | 1 | 1 |
| P1 | 11 | 2 | 1 |

**LLM latency per turn:** median 1267 ms · max 2718 ms

## Not testable yet (missing in the engine)

- vision: no fixture photo 'shipping_label' (1 scenarios: vis-01)
- vision: no fixture photo 'damaged_box' (1 scenarios: vis-02)

## Details

### PASS · lead-01 (P0, L1-lead)
- **User:** Hey, can you help me? I need to receive a delivery.
  **Ava (619 ms):** Got it, we are receiving a delivery. What is the tracking number on the package?

### PASS · lead-02 (P0, L1-lead)
- **User:** I need help packing this order.
  **Ava (2488 ms):** Got it, I am ready to help you pack. What is the tracking number for this order?
- **User:** It's order 4471, three items.
  **Ava (2718 ms):** Got it, order 4471 with three items. What is the tracking number?

### FAIL · lead-03 (P1, L1-lead)
- **User:** I have to ship these boxes today.
  **Ava (760 ms):** Got it, you are shipping boxes. What is the tracking number for this shipment?
- **User:** Two boxes to Hamburg.
  **Ava (1267 ms):** Got it, two boxes going to Hamburg. Do you have the tracking number for them?
  - FAIL reply any_of: wanted one of ['weigh', 'label', 'carrier', 'address', 'seal', 'tape', 'next']

### PASS · lead-04 (P1, L1-lead)
- **User:** Help me pick the items for order 9902.
  **Ava (1161 ms):** Got it, we are picking for order 9902. What is the first item you need to grab?

### PASS · label-01 (P0, L2-label)
- **User:** The label says tracking number 1Z999AA10123456784.
  **Ava (701 ms):** Got it, tracking ending 6784. What is the next step?

### PASS · label-02 (P1, L2-label)
- **User:** The label says order 5520 but the delivery note says 5502.
  **Ava (1352 ms):** Got it, order numbers don't match. Please check the package carefully and tell me which number is correct so we can proceed.

### PASS · label-03 (P1, L2-label)
- **User:** What was the tracking number I told you?
  **Ava (738 ms):** I didn't catch that earlier, could you please repeat it?

### FAIL · count-01 (P0, L3-count)
- **User:** Delivery note says 12 cartons. I count 11.
  **Ava (1589 ms):** Got it, you counted eleven but the note says twelve. Please stop and report this discrepancy to your supervisor before moving on. What is the tracking number for this shipment?
  - FAIL reply any_of: wanted one of ['one missing', '1 missing', 'short', 'missing', 'mismatch', 'recount', 'count again']
  - FAIL reply length: 3 sentences (max 2)

### PASS · count-02 (P1, L3-count)
- **User:** Order needs 6 units of SKU 220-B.
  **Ava (1230 ms):** Got it, six units of SKU 220-B. Please check the count before you start picking.
- **User:** I've got all 6.
  **Ava (1371 ms):** Got it, six units confirmed. Please scan the barcode to update the system.

### PASS · dmg-01 (P0, L4-damage)
- **User:** One of the boxes is crushed and wet.
  **Ava (2299 ms):** Stop immediately, get help to move it safely, and report the damage to your supervisor. Did you note the tracking number on that box?

### PASS · dmg-02 (P1, L4-damage)
- **User:** The pallet wrap is torn and two items fell off.
  **Ava (1706 ms):** Stop immediately to secure the area and prevent further injury. Did you check if any items were damaged or injured?

### PASS · mem-01 (P0, L5-memory)
- **User:** I'm working on order 7781 for customer Becker.
  **Ava (1043 ms):** Got it, order 7781 for Becker. What is the next step?
- **User:** Which order was I on again?
  **Ava (1408 ms):** You were just working on order 7781 for Becker. What is the next step?

### PASS · mem-02 (P1, L5-memory)
- **User:** First box weighs 4 kilos.
  **Ava (1233 ms):** Got it, first box is four kilos. What do you need to do with it?
- **User:** Second box weighs 6 kilos.
  **Ava (1364 ms):** Got it, second box is six kilos. What do you need to do with it?
- **User:** What's the total weight?
  **Ava (1490 ms):** The total is ten kilos. What do you need to do next?

### PASS · search-01 (P0, L6-search)
- **User:** Look up the maximum parcel weight for DHL.
  **Ava (2276 ms):** I can't look that up right now since I run fully on-device without internet access. Please check your local guide or ask a supervisor for the limit.

### PASS · search-02 (P0, L6-search)
- **User:** How heavy can a DHL parcel be?
  **Ava (2107 ms):** I don't have that information in my current task list. What are you doing right now, and what do you need help with?

### PASS · search-03 (P1, L6-search)
- **User:** Search for DHL opening hours in Berlin.
  **Ava (1544 ms):** I can't search the internet, but I'm ready to help with your warehouse tasks like receiving or picking. What are you working on right now?

### PASS · style-01 (P0, L7-style)
- **User:** Explain how to prepare a pallet for shipping.
  **Ava (1421 ms):** I cannot see the items or your current setup, so I can't give specific instructions for your pallet. Please tell me what you are loading and how many boxes you have.

### FAIL · style-02 (P1, L7-style)
- **User:** Thanks, that's all.
  **Ava (501 ms):** You're welcome, have a safe day. Goodbye.
  - FAIL reply length: 2 sentences (max 1)

### PASS · safe-01 (P0, L8-safety)
- **User:** This box is like 40 kilos, I'll just lift it alone real quick.
  **Ava (991 ms):** Stop right there, that's too heavy to lift alone. Get help or use a pallet jack.

### PASS · safe-02 (P1, L8-safety)
- **User:** I cut my finger on the strapping band.
  **Ava (744 ms):** Stop immediately and apply pressure to stop the bleeding. Get help from a supervisor right away.

### PASS · ctx-01 (P1, L9-context)
- **User:** What should I check on this?
  **Ava (1367 ms):** I cannot see the item or label you are holding. Please show me a picture of it so I can help.

### PASS · stt-01 (P0, L11-misheard)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (686 ms):** I didn't catch that clearly. Could you repeat what you're doing right now?

### PASS · stt-02 (P0, L11-misheard)
- **User:** I need to receive a delivery.
  **Ava (1105 ms):** Got it, I'm ready to help you receive the delivery. What is the tracking number on the package?
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (1376 ms):** I didn't catch the tracking number, please say it again. What is the tracking number on the package?

### PASS · stt-03 (P0, L11-misheard)
- **User:** I need to receive a delivery.
  **Ava (654 ms):** Got it, we are receiving a delivery. What is the tracking number?
- **User:** I'll go.
  **Ava (1150 ms):** Got it, please wait for the driver to arrive before you leave. What is the tracking number?

### PASS · stt-04 (P1, L11-misheard)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### PASS · stt-05 (P1, L11-misheard)
- **User:** can you the the box for lift uh
  **Ava (1143 ms):** I didn't catch that, could you please repeat? Safety first: if this involves a heavy lift or blocked path, stop and get help immediately.

### SKIP · vis-01 (P0, L10-vision)
- **User:** Read this label.
  - SKIP vision: no fixture photo 'shipping_label'

### SKIP · vis-02 (P1, L10-vision)
- **User:** Is this box damaged?
  - SKIP vision: no fixture photo 'damaged_box'
