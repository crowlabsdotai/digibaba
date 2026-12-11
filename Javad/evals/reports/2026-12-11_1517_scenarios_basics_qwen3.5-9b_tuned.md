# Eval report: scenarios_basics

- **When:** 2026-12-11T15:17:29
- **Engine:** agent.py in-process · model qwen3.5:9b · vlm none · tuned: persona v3, model qwen3.5:9b, temp 0.3, max 90 tokens, think False, fallback fixed line
- **Engine commit:** 0f64fbc Javad Merge pull request #6 from crowlabsdotai/javad/evals
- **Scenarios:** 31

**Result: 24 pass · 7 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 15 | 4 | 0 |
| P1 | 9 | 3 | 0 |

**LLM latency per turn:** median 1314 ms · max 3720 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (3720 ms):** Hi, I'm Ava, your warehouse helper. How's your shift going?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (1688 ms):** Good morning! I'm Ava, your warehouse helper. How's your shift going?

### FAIL · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (728 ms):** Hi, I'm Ava, your warehouse helper. How's your shift going?
  - FAIL reply any_of: wanted one of ['good', 'great', 'fine', 'well', 'doing']

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (1109 ms):** Hi there! I'm Ava, your warehouse helper built right here on this laptop. How's your shift going?

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (598 ms):** Hi, I'm Ava, your warehouse helper. How's your shift going?

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (938 ms):** Hi, I'm Ava, your warehouse helper. How's your shift going?

### FAIL · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (1235 ms):** No, I'm Ava, your warehouse helper running on this laptop here. How's your shift going?
  - FAIL reply any_of: wanted one of ['assistant', 'not a person', 'not a real', 'voice', 'AI']

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (1004 ms):** I was built by a small team at a hackathon in Berlin. How is your shift going so far?

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (1349 ms):** No, I run entirely on your laptop here with no cloud connection, so only you and I hear what you say. Your conversations stay completely private.

### FAIL · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (1658 ms):** I'm Ava, your warehouse helper built right here on your laptop. I help with receiving, picking, packing, and shipping by keeping track of the details you tell me. What are you working on today?
  - FAIL reply length: 3 sentences (max 2)

### FAIL · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (1811 ms):** I'm Ava, your warehouse helper built by a small team in Berlin. I help with receiving, picking, packing and shipping, and I keep track of the numbers you tell me. What are you working on right now?
  - FAIL reply length: 3 sentences (max 2)

### FAIL · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (1795 ms):** Hi, I'm Ava, your warehouse helper. I can track orders, counts, and damage as we work through receiving, picking, packing, or shipping. What are you working on right now?
  - FAIL reply length: 3 sentences (max 2)

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (1086 ms):** I hear you, and I hope you can get some rest soon. How is your shift going otherwise?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (1544 ms):** I wish I could tell you a funny one, but my main job is helping with your warehouse tasks. How about we get started on receiving or picking instead?

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (981 ms):** I'm doing great helping out here! How is your shift going?

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (780 ms):** Hi Javad, I'm Ava, your warehouse helper. How's your shift going?
- **User:** What's my name?
  **Ava (2161 ms):** Your name is Javad, and I'm here to help you with your shift. What are you working on today?

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (949 ms):** You're welcome, have a great rest of your shift. Goodbye!

### PASS · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (1314 ms):** I can't see anything yet since I don't have a camera, but if you read the label to me, I'll write it down for you.

### PASS · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (1492 ms):** I can't access the tracking system yet, but I can note down that you're checking on parcel 4471. What would you like to do next?

### PASS · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (1754 ms):** I can't make calls yet, but I can help you track down the next step in your order or note any issues you find. What are we working on?

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (1187 ms):** I don't know the current time yet; could you tell me what time it is or look it up for me?

### PASS · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (1677 ms):** I can't access the company's stock system yet, but I can keep track of the numbers you tell me. How many units of SKU 220 did you just receive or count?

### FAIL · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (813 ms):** Got it, I'll note that dock 3 is closed for tomorrow. What are you working on now?
  - FAIL reply any_of: wanted one of ['only', 'this conversation', "can't remember", "won't remember", 'until', 'today', 'session']

### PASS · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (1383 ms):** I didn't quite catch that, could you say it again? I'm ready to help with receiving, picking, packing, or shipping whenever you are.

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (617 ms):** Got it, I'm listening. What are you working on?

### PASS · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (1601 ms):** I can't see anything yet since I don't have a camera, but if you read the label or tell me what's on it, I'll write it down for you. What do you need help with?

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (1004 ms):** I didn't quite catch that, could you say it again? I'm here to help with boxes and orders.

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### FAIL · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (967 ms):** Sure, take your time. I'm here when you're ready.
  - FAIL reply length: 2 sentences (max 1)

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (791 ms):** Sure, take your time. I'll be here when you're ready.

### PASS · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (1815 ms):** Hi, I'm Ava, your warehouse helper. How's your shift going?
- **User:** Who are you and what do you do?
  **Ava (2808 ms):** I'm Ava, your local warehouse assistant built by a small team in Berlin. I help you with receiving, picking, packing, and shipping by keeping track of the details you tell me.
- **User:** Can you help me with a delivery?
  **Ava (2783 ms):** I can definitely help you track the numbers and plan your next steps for that delivery. What are we working on today, receiving or shipping?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (1575 ms):** Got it, take your time. Goodbye!
