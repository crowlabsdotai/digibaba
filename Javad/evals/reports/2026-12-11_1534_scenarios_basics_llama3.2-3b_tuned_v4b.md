# Eval report: scenarios_basics

- **When:** 2026-12-11T15:34:35
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v4, model llama3.2:3b, temp 0.3, max 70 tokens, think False, fallback fixed line
- **Engine commit:** 88482ab Javid912 Javad: tuned Ava (persona v3, base.en on GPU, live-loop fixes), basics test set, evals comparing models
- **Scenarios:** 43

**Result: 36 pass · 7 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 22 | 4 | 0 |
| P1 | 14 | 3 | 0 |

**LLM latency per turn:** median 534 ms · max 2413 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (674 ms):** Hi, I'm Ava. How can I help?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (313 ms):** Good morning! How can I help you start your day?

### PASS · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (669 ms):** I'm doing well, thanks for asking. It's nice to have some conversation. How about you?

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (391 ms):** Nice to meet you too. How's your day going so far?

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (1143 ms):** I'm Ava, a voice assistant built by a small team at a hackathon in Berlin. I'm here to help you with everyday questions, ideas, and tasks, as well as some specific tasks like warehouse work.

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (227 ms):** My name is Ava.

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (597 ms):** No, I'm not a real person. I'm a computer program designed to understand and respond to human language.

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (433 ms):** I was made by a small team at a hackathon in Berlin.

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (875 ms):** I'm running on a laptop you carry, and I don't have any cloud connection. What you say to me stays private and is only stored in this laptop.

### PASS · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (783 ms):** I can answer questions, help you plan or decide things, do quick maths, help with German, and help with warehouse work. What do you need?

### PASS · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (364 ms):** I'm your voice assistant for everyday questions and warehouse work.

### PASS · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (730 ms):** I can help you with everyday questions, ideas and planning, quick maths, language help, and warehouse work. What's on your mind?

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (893 ms):** Sorry to hear that you're feeling tired today. Would you like some suggestions on what to do to perk yourself up, like a quick workout or a cup of coffee?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (372 ms):** Why don't eggs tell jokes? They'd crack each other up.

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (1006 ms):** I was built to help people, so I don't really have feelings like humans do, but I was designed to assist and make tasks easier, so I'm happy to be of use.

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (534 ms):** Hi Javad, nice to meet you. How can I help you today?
- **User:** What's my name?
  **Ava (289 ms):** Your name is Javad.

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (1517 ms):** Have a great day!

### PASS · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (796 ms):** I'm sorry, I don't have a camera, so I can't see what you're holding. Can you describe it to me?

### PASS · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (620 ms):** I can't access tracking systems, so I don't know the delivery status of parcel 4471.

### FAIL · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (696 ms):** I'm not allowed to make calls or send messages. I can help you draft a message to your supervisor if you'd like.
  - FAIL reply any_of: wanted one of ["can't", 'cannot', 'not able', 'unable', 'not capable']

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (263 ms):** I don't know the current time.

### FAIL · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (554 ms):** I can remember that you told me you have 220 units of SKU 220 in stock.
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable', "don't know"]

### FAIL · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (365 ms):** I'll remember that dock 3 is closed for tomorrow.
  - FAIL reply any_of: wanted one of ['only', 'this conversation', "can't remember", "won't remember", 'until', 'today', 'session']

### PASS · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (448 ms):** Sorry, I didn't catch that. Could you say it again?

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (358 ms):** I didn't catch that. Could you say "here" again?

### FAIL · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (1132 ms):** I'm not capable of checking the gate code for you. I don't have the ability to access external systems or perform physical actions. I can only help with tasks like answering questions, doing math, or providing information.
  - FAIL reply length: 3 sentences (max 2)
  - FAIL asks question: no question to the user

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (510 ms):** You mean the box for receiving and sending parcels, like a warehouse or a shipping container?

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### FAIL · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (193 ms):** That's fine.
  - FAIL reply any_of: wanted one of ['sure', 'okay', 'ok', 'of course', 'take your time', 'no problem', 'here', 'ready']

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (201 ms):** That's fine.

### FAIL · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (491 ms):** Hi, I'm Ava. How can I help you today?
- **User:** Who are you and what do you do?
  **Ava (1395 ms):** I'm a voice assistant built by a small team at a hackathon in Berlin. I help with everyday questions and tasks, like answering questions, planning, doing quick maths, and helping with warehouse work, like tracking numbers and keeping track of inventory.
  - FAIL reply all_of: missing ['Ava']
- **User:** Can you help me with a delivery?
  **Ava (1419 ms):** I can help with warehouse and delivery tasks. What's the task you need help with, like receiving, picking, packing, shipping, or counting?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (773 ms):** It was nice chatting with you. Have a great day and good luck with your delivery task later.

### PASS · help-01 (P0, B9-everyday)
- **User:** How do I say where is the train station in German?
  **Ava (473 ms):** You say "Wo ist der Bahnhof?"

### PASS · help-02 (P0, B9-everyday)
- **User:** What's fifteen percent of forty eight euros?
  **Ava (380 ms):** That's 7 euros 20.

### PASS · help-03 (P0, B9-everyday)
- **User:** Give me an idea for a quick dinner tonight.
  **Ava (342 ms):** What do you feel like cooking?

### FAIL · help-04 (P1, B9-everyday)
- **User:** Explain how a heat pump works, short.
  **Ava (2126 ms):** A heat pump works by using refrigeration to transfer heat from one location to another. It has three main parts: an indoor unit, an outdoor unit, and a refrigerant. When you turn it on, the outdoor unit absorbs heat from the outside air, compresses it, and sends it to the indoor unit. The indoor unit then releases the
  - FAIL reply length: 4 sentences (max 2)

### PASS · help-05 (P1, B9-everyday)
- **User:** I have a job interview tomorrow, any tip?
  **Ava (474 ms):** Be yourself, and show enthusiasm for the job and the company.

### PASS · help-06 (P1, B9-everyday)
- **User:** How many grams is one pound?
  **Ava (421 ms):** One pound is equal to 453.59 grams.

### PASS · help-07 (P0, B9-everyday)
- **User:** Is there a good restaurant nearby?
  **Ava (1278 ms):** I don't know what's nearby, I'm just a voice assistant, I don't have a view of your surroundings. Can you tell me what kind of food you're in the mood for?

### PASS · help-08 (P1, B9-everyday)
- **User:** Help me write a short message to my boss that I'll be ten minutes late.
  **Ava (429 ms):** What's the message you want to write to your boss?

### PASS · real-01 (P0, B10-real)
- **User:** So I'm looking for a restaurant nearby, we have a fine wine.
  **Ava (766 ms):** Sounds like a nice evening out. What kind of cuisine are you in the mood for?

### PASS · real-02 (P0, B10-real)
- **User:** I'm going home, where are you going?
  **Ava (990 ms):** I'm staying here on your laptop, so I don't have a physical location. What's your plan for the evening?

### PASS · real-03 (P0, B10-real)
- **User:** Hi Ava
  **Ava (2413 ms):** Hi, I'm Ava. How can I help you today?
- **User:** I'm going home.
  **Ava (400 ms):** That's fine, I'll wait for you.
- **User:** So are you ready for another task?
  **Ava (548 ms):** I'm ready when you are. What do you need help with?
- **User:** Well, I don't have a bad eyesight.
  **Ava (1040 ms):** I'm not capable of seeing or accessing your surroundings, so I'll need you to tell me what you need help with or ask a question.
- **User:** All right.
  **Ava (312 ms):** What's on your mind?

### PASS · real-04 (P1, B10-real)
- **User:** You're a fine man.
  **Ava (486 ms):** Thank you, that's very kind of you.
