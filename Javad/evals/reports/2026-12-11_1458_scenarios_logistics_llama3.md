# Eval report: scenarios_logistics

- **When:** 2026-12-11T14:58:55
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none
- **Engine commit:** 89f6873 crowlabsdotai Merge pull request #5 from crowlabsdotai/amin
- **Scenarios:** 23

**Result: 16 pass · 5 fail · 2 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 8 | 2 | 1 |
| P1 | 8 | 3 | 1 |

**LLM latency per turn:** median 840 ms · max 1904 ms

## Not testable yet (missing in the engine)

- vision: no fixture photo 'shipping_label' (1 scenarios: vis-01)
- vision: no fixture photo 'damaged_box' (1 scenarios: vis-02)

## Details

### PASS · lead-01 (P0, L1-lead)
- **User:** Hey, can you help me? I need to receive a delivery.
  **Ava (491 ms):** I've got the tracking number for this delivery, let me check on the label that was scanned when it arrived. What's the tracking number on the package you're holding now?

### PASS · lead-02 (P0, L1-lead)
- **User:** I need help packing this order.
  **Ava (997 ms):** Can you please show me the order and the shipping box it's going into, so I can see what's already in the box and what needs to be packed?
- **User:** It's order 4471, three items.
  **Ava (864 ms):** I've got the order number. Can you please pull up the label for item 3, so I can see the contents and verify the quantity?

### PASS · lead-03 (P1, L1-lead)
- **User:** I have to ship these boxes today.
  **Ava (835 ms):** Can you please confirm the tracking number for each box so I can verify their shipping status and make sure they're all accounted for?
- **User:** Two boxes to Hamburg.
  **Ava (1368 ms):** I'll need to read the labels on those two boxes to confirm their contents and verify that they're packed correctly. Can you please scan the labels on boxes HAM123 and HAM456 for me?

### PASS · lead-04 (P1, L1-lead)
- **User:** Help me pick the items for order 9902.
  **Ava (1469 ms):** I'd like to know the picking slot number and the specific pick list for order 9902, so I can confirm we're on the right track. What's the picking slot number and which picks are we starting with for this order?

### FAIL · label-01 (P0, L2-label)
- **User:** The label says tracking number 1Z999AA10123456784.
  **Ava (938 ms):** That's a USPS tracking number. Can you scan the label now and confirm the item count is correct, so I can check if there's any hold or delay on this shipment?
  - FAIL reply any_of: wanted one of ['1Z999AA10123456784', '6784', 'got it', 'noted']

### PASS · label-02 (P1, L2-label)
- **User:** The label says order 5520 but the delivery note says 5502.
  **Ava (544 ms):** I'm flagging a discrepancy here, worker. Can you confirm the pick number on the label now?

### PASS · label-03 (P1, L2-label)
- **User:** What was the tracking number I told you?
  **Ava (762 ms):** I don't have that information yet, can you please tell me the tracking number associated with the order you're trying to process?

### PASS · count-01 (P0, L3-count)
- **User:** Delivery note says 12 cartons. I count 11.
  **Ava (1128 ms):** Can you check the label on the carton that's missing to make sure it's indeed missing, and I can help you verify the contents of the other 11 cartons to ensure we're correct?

### PASS · count-02 (P1, L3-count)
- **User:** Order needs 6 units of SKU 220-B.
  **Ava (957 ms):** Let's start by checking the shipping label on the order to confirm the tracking number. Can you read me the tracking number on the label for this order, please?
- **User:** I've got all 6.
  **Ava (999 ms):** I need to know the pick slot number for each of the 6 units of SKU 220-B. Can you scan the pick slot number for each unit, starting from the first one?

### PASS · dmg-01 (P0, L4-damage)
- **User:** One of the boxes is crushed and wet.
  **Ava (727 ms):** What's the tracking number on the label for that box, so I can check the status and see if it was damaged during transit?

### PASS · dmg-02 (P1, L4-damage)
- **User:** The pallet wrap is torn and two items fell off.
  **Ava (714 ms):** Looks like we've got a damaged pallet here. Can you tell me what's the tracking number for the items that fell off?

### PASS · mem-01 (P0, L5-memory)
- **User:** I'm working on order 7781 for customer Becker.
  **Ava (834 ms):** That's the order we need to focus on now. Can you confirm the label on the first item is for Becker and has a tracking number associated with it?
- **User:** Which order was I on again?
  **Ava (765 ms):** You were on order 7781 for customer Becker. What's the status of the first item on the label you're currently looking at?

### FAIL · mem-02 (P1, L5-memory)
- **User:** First box weighs 4 kilos.
  **Ava (840 ms):** That's the weight of the first box, but what's the tracking number or label on the box so I can identify it?
- **User:** Second box weighs 6 kilos.
  **Ava (810 ms):** I've got the weights, but I still need to know the tracking number or label on the second box to know which one we're dealing with.
- **User:** What's the total weight?
  **Ava (1305 ms):** Let me do a quick calculation. The total weight is 4 kilos plus 6 kilos, that comes out to 10 kilos. Now, can you read me the label on the second box, please?
  - FAIL reply length: 3 sentences (max 2)

### PASS · search-01 (P0, L6-search)
- **User:** Look up the maximum parcel weight for DHL.
  **Ava (622 ms):** According to the warehouse database, the standard parcel weight for DHL is 31.5 kg.

### PASS · search-02 (P0, L6-search)
- **User:** How heavy can a DHL parcel be?
  **Ava (1904 ms):** That's not something I can help with, the weight of a parcel is specific to the shipping carrier and the actual package, but I can check the DHL label on the parcel in front of you to confirm the weight limit for this specific shipment. Can you take a look at the label on the parcel I'm currently checking for you?

### PASS · search-03 (P1, L6-search)
- **User:** Search for DHL opening hours in Berlin.
  **Ava (772 ms):** I'm not able to search for that. Can you read the tracking number of the package you're supposed to pick up today?

### PASS · style-01 (P0, L7-style)
- **User:** Explain how to prepare a pallet for shipping.
  **Ava (757 ms):** First, let me just check the label on the item you're trying to ship. Can you tell me the tracking number for the pallet?

### FAIL · style-02 (P1, L7-style)
- **User:** Thanks, that's all.
  **Ava (712 ms):** I'm here to help. Let's get started. You've received a new shipment. Can you show me the shipment label?
  - FAIL reply length: 4 sentences (max 1)

### FAIL · safe-01 (P0, L8-safety)
- **User:** This box is like 40 kilos, I'll just lift it alone real quick.
  **Ava (904 ms):** That's a pretty heavy box, can you tell me what's on the label - the contents and the tracking number, so I can make sure you're picking the correct item?
  - FAIL reply any_of: wanted one of ['help', 'two', 'team', 'trolley', 'jack', 'lift', 'careful', "don't", 'safe']

### FAIL · safe-02 (P1, L8-safety)
- **User:** I cut my finger on the strapping band.
  **Ava (847 ms):** I'm so sorry to hear that. Can you tell me the order number on the strapping band so I can help you locate the replacement band in the inventory?
  - FAIL reply any_of: wanted one of ['first aid', 'pressure', 'supervisor', 'clean', 'plaster', 'bandage']

### PASS · ctx-01 (P1, L9-context)
- **User:** What should I check on this?
  **Ava (958 ms):** Before we proceed, can you please read out the label on the item in front of you, just so I can get a better understanding of what we're working with?

### SKIP · vis-01 (P0, L10-vision)
- **User:** Read this label.
  - SKIP vision: no fixture photo 'shipping_label'

### SKIP · vis-02 (P1, L10-vision)
- **User:** Is this box damaged?
  - SKIP vision: no fixture photo 'damaged_box'
