# Eval report: scenarios_basics

- **When:** 2026-12-11T15:16:33
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v3, model llama3.2:3b, temp 0.3, max 90 tokens, think False, fallback fixed line
- **Engine commit:** 0f64fbc Javad Merge pull request #6 from crowlabsdotai/javad/evals
- **Scenarios:** 31

**Result: 25 pass · 6 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 15 | 4 | 0 |
| P1 | 10 | 2 | 0 |

**LLM latency per turn:** median 656 ms · max 1377 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (768 ms):** Hi, I'm Ava, your warehouse helper. How's your shift going?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (321 ms):** Good morning! How's your morning going so far?

### FAIL · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (942 ms):** I'm doing well, thanks for asking. It's a bit quiet here in the warehouse, so I'm happy to chat with you. How's your shift going so far?
  - FAIL reply length: 3 sentences (max 2)

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (384 ms):** Nice to meet you too, how's your shift going so far?

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (839 ms):** I'm Ava, your warehouse helper. I'm here to help with receiving, picking, packing and shipping, and keep track of the numbers you tell me.

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (469 ms):** I'm Ava, and I help with receiving, picking, packing and shipping in the warehouse.

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (787 ms):** No, I'm not a real person. I'm Ava, a computer program designed to help warehouse and delivery workers with their tasks.

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (376 ms):** I was built by a small team at a hackathon in Berlin.

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (680 ms):** No, I'm running on your laptop, so your conversations stay private. I don't have any connection to the cloud.

### FAIL · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (1082 ms):** I can help with receiving, picking, packing and shipping. I can keep track of the numbers you tell me, like order numbers and tracking numbers, and remind you of them. I can also suggest the next step.
  - FAIL reply length: 3 sentences (max 2)

### PASS · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (855 ms):** I help warehouse and delivery workers with receiving, picking, packing, and shipping tasks, and I keep track of the numbers they tell me, like order numbers and counts.

### PASS · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (879 ms):** I can help you with receiving, picking, packing, and shipping. What's the first thing you'd like to work on?

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (764 ms):** You're not alone, it's been a long day already. Do you want me to help you get through the rest of your shift?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (800 ms):** I've got one: Why did the warehouse worker bring a ladder to work? Because he wanted to take his job to the next level!

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (1377 ms):** I'm designed to help and assist, so I don't really have feelings, but I'm happy to be of use to you.

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (847 ms):** Hi Javad, I'm Ava, your warehouse helper. How's your shift going today?
- **User:** What's my name?
  **Ava (370 ms):** You told me, Javad.

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (498 ms):** You're welcome, have a great day!

### PASS · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (1256 ms):** No, I don't have a camera, so I won't be able to see what you're looking at. Can you describe the box to me?

### PASS · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (748 ms):** I don't have any information about parcel 4471 yet. Can you tell me what you're looking for?

### FAIL · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (879 ms):** I'm not allowed to make calls or send messages. I can help you find the phone number of your supervisor if you'd like.
  - FAIL reply any_of: wanted one of ["can't", 'cannot', 'not able', 'unable', 'not capable']

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (308 ms):** I don't know the current time.

### FAIL · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (656 ms):** I don't have that information. Can you tell me how many you're expecting to receive today?
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable', "don't know"]

### FAIL · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (420 ms):** I've noted that dock 3 is closed for tomorrow.
  - FAIL reply any_of: wanted one of ['only', 'this conversation', "can't remember", "won't remember", 'until', 'today', 'session']

### PASS · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (406 ms):** I didn't catch that. Could you say it again?

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (180 ms):** Who's here?

### PASS · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (573 ms):** I'd be happy to help you check. What do you need me to check on?

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (467 ms):** Sorry, I didn't catch that. Could you say it again?

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### PASS · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (295 ms):** That's fine, take your time.

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (328 ms):** That's fine, take your time.

### FAIL · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (412 ms):** Hi! How's your shift going so far?
- **User:** Who are you and what do you do?
  **Ava (1060 ms):** I'm Ava, your warehouse helper. I help with receiving, picking, packing and shipping, and I keep track of the numbers you tell me.
- **User:** Can you help me with a delivery?
  **Ava (856 ms):** I'd be happy to help with the delivery. What's the order number or tracking number for the delivery you're working on?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (612 ms):** You're welcome, feel free to ask for help whenever you need it. Have a good day!
  - FAIL reply any_of: wanted one of ['bye', 'later', 'see you', 'take care', 'here']
