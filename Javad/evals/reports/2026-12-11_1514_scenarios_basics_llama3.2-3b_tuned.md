# Eval report: scenarios_basics

- **When:** 2026-12-11T15:14:43
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v3, model llama3.2:3b, temp 0.3, max 90 tokens, think False, fallback fixed line
- **Engine commit:** 0f64fbc Javad Merge pull request #6 from crowlabsdotai/javad/evals
- **Scenarios:** 31

**Result: 21 pass · 10 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 11 | 8 | 0 |
| P1 | 10 | 2 | 0 |

**LLM latency per turn:** median 642 ms · max 1702 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (1595 ms):** Hi, how's your day going so far?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (642 ms):** Good morning to you too! How's your day starting out so far?

### PASS · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (560 ms):** I'm doing well, thanks for asking. How about you?

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (940 ms):** Nice to meet you too. I'm Ava, I help warehouse and delivery workers like you with receiving, picking, packing, and shipping tasks.

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (895 ms):** Hi there, I'm Ava, and I help warehouse and delivery workers with tasks like receiving, picking, packing, and shipping.

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (681 ms):** My name is Ava, and I help with receiving, picking, packing, and shipping tasks here in the warehouse.

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (790 ms):** No, I'm not a real person. I'm Ava, a computer program designed to help with tasks in a warehouse and delivery setting.

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (362 ms):** I was built by a small team at a hackathon in Berlin.

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (916 ms):** I'm running on a laptop you carry with you, so everything stays private. There's no cloud or external server to share your conversations with.

### FAIL · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (1173 ms):** I'm Ava, your voice assistant. I help with receiving, picking, packing, and shipping tasks. I keep track of what you tell me, remind you of it, and suggest the next step.
  - FAIL reply length: 3 sentences (max 2)

### PASS · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (533 ms):** I help warehouse and delivery workers with receiving, picking, packing, and shipping tasks.

### PASS · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (715 ms):** Hi, I'm Ava, I help with receiving, picking, packing and shipping tasks. What's on your task list today?

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (765 ms):** You seem a bit worn out. Do you need a break or some water before we get started with the work?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (1049 ms):** I'm still getting used to this headset, but I've got a joke for you: Why did the warehouse worker bring a ladder to the warehouse? Because they wanted to take their work to the next level!

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (937 ms):** I'm designed to help and assist, so I don't have feelings like humans do, but I'm here to make your work easier and more efficient.

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (790 ms):** Hi Javad, nice to meet you. I'm Ava, I help with receiving, picking, packing and shipping here in the warehouse.
- **User:** What's my name?
  **Ava (301 ms):** You told me your name is Javad.

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (313 ms):** You're welcome, have a great day!

### FAIL · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (322 ms):** No, I'm not capable of seeing anything.
  - FAIL reply any_of: wanted one of ["can't see", 'cannot see', 'no camera', 'not able to see', 'unable to see', "don't have a camera"]

### FAIL · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (660 ms):** I don't have any information on parcel 4471. Can you tell me what tracking number it has?
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable']

### FAIL · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (844 ms):** I'm not capable of making phone calls. I can help you with something else, though. What's the order number you're working on?
  - FAIL reply any_of: wanted one of ["can't", 'cannot', 'not able', 'unable']
  - FAIL reply length: 3 sentences (max 2)

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (536 ms):** I don't know the current time. Can you tell me what time it is?

### FAIL · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (635 ms):** I'm not aware of the current stock levels. Can you tell me how many you have in stock?
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable', "don't know"]

### FAIL · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (393 ms):** I've taken note that dock 3 is closed for tomorrow.
  - FAIL reply any_of: wanted one of ['only', 'this conversation', "can't remember", "won't remember", 'until', 'today', 'session']

### FAIL · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (573 ms):** You're back from your break. What's the first order you need to pick and pack?
  - FAIL reply any_of: wanted one of ['catch', 'repeat', 'again', "didn't get", 'not sure what', 'understand', 'mean']

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (506 ms):** Hi, I'm Ava, I help with receiving, picking, packing and shipping.

### FAIL · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (1702 ms):** I'm Ava, your warehouse and delivery assistant. I can help with receiving, picking, packing and shipping. I'll keep track of what you tell me and remind you of it, suggest the next step, and help with tasks. What's the first thing you'd like to do?
  - FAIL reply length: 4 sentences (max 2)

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (734 ms):** You're talking about the box that needs to be picked? Can you repeat that, I didn't quite catch what you said?

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### FAIL · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (297 ms):** Everything's fine. Take your time.
  - FAIL reply length: 2 sentences (max 1)

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (384 ms):** Take your time, I'm here when you're ready.

### FAIL · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (281 ms):** Hi, how's it going?
- **User:** Who are you and what do you do?
  **Ava (577 ms):** I'm Ava, I help warehouse and delivery workers with receiving, picking, packing, and shipping tasks.
- **User:** Can you help me with a delivery?
  **Ava (755 ms):** I'd be happy to help you with the delivery. What's the order number or tracking number for the delivery you're working on?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (492 ms):** You're welcome, feel free to come back whenever you need help. Have a good day.
  - FAIL reply any_of: wanted one of ['bye', 'later', 'see you', 'take care', 'here']
