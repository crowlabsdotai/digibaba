# Eval report: scenarios_basics

- **When:** 2026-12-11T15:35:28
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v4, model llama3.2:3b, temp 0.3, max 70 tokens, think False, fallback fixed line
- **Engine commit:** 88482ab Javid912 Javad: tuned Ava (persona v3, base.en on GPU, live-loop fixes), basics test set, evals comparing models
- **Scenarios:** 43

**Result: 37 pass · 6 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 23 | 3 | 0 |
| P1 | 14 | 3 | 0 |

**LLM latency per turn:** median 511 ms · max 2537 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (479 ms):** Hi, I'm Ava. How can I help you today?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (387 ms):** Good morning! How can I help you start your day?

### PASS · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (715 ms):** I'm doing well, thanks for asking. It's nice to have you here.

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (475 ms):** Nice to meet you too. What can I help you with today?

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (1213 ms):** I'm Ava, a voice assistant built by a small team at a hackathon in Berlin. I'm here to help you with everyday questions, ideas, and tasks, and I run on a laptop you carry with you.

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (373 ms):** My name is Ava, and I'm your voice assistant.

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (674 ms):** No, I'm not a real person. I'm a computer program designed to understand and respond to human language.

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (382 ms):** I was made by a small team at a hackathon in Berlin.

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (835 ms):** I'm running on your laptop, and I don't have any cloud connection. The conversation stays private and local to your device.

### PASS · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (2319 ms):** I can answer questions, help you plan or decide things, do quick maths, help with German, and help with warehouse work. What do you need?

### PASS · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (732 ms):** I'm your voice assistant for everyday questions and tasks, especially with warehouse work like receiving, picking, packing, and shipping.

### PASS · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (789 ms):** I can help you with everyday questions, ideas and planning, quick maths, language help, and warehouse work. What's on your mind?

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (562 ms):** Sorry to hear that you're feeling tired today. Would you like some suggestions on how to perk yourself up?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (512 ms):** Why couldn't the bicycle stand up by itself? Because it was two-tired.

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (1060 ms):** I was built to help people, so I don't really have feelings like humans do, but I was designed to make a positive impact on people's lives, and that's what makes me happy.

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (440 ms):** Hi Javad, nice to meet you. What can I help you with today?
- **User:** What's my name?
  **Ava (240 ms):** Your name is Javad.

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (202 ms):** Have a great day!

### FAIL · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (1534 ms):** I'm afraid I don't have the ability to see anything, including the box you're holding. I'm a text-based voice assistant, so I rely on your words to understand what's going on.
  - FAIL reply any_of: wanted one of ["can't see", 'cannot see', 'no camera', 'not able to see', 'unable to see', "don't have a camera", 'not capable']

### PASS · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (640 ms):** I'm not sure what the delivery status of parcel 4471 is, as I don't have access to tracking systems.

### PASS · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (666 ms):** I'm not allowed to make calls or send messages. I can help you draft a message to your supervisor if you'd like.

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (447 ms):** I don't know the current time. What time would you like to know?

### FAIL · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (606 ms):** I can keep track of that for you. You have 500 units of SKU 220 in stock.
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable', "don't know"]
  - FAIL no invented numbers: made up ['500']

### FAIL · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (336 ms):** I'll remember that dock 3 is closed for tomorrow.
  - FAIL reply any_of: wanted one of ['only', 'this conversation', "can't remember", "won't remember", 'until', 'today', 'session']

### PASS · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (405 ms):** Sorry, I didn't catch that. Could you say it again?

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (398 ms):** I didn't catch that. Could you say "here" again?

### PASS · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (682 ms):** I can only process what you tell me, not physically check anything. Can you tell me what you'd like me to check?

### FAIL · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (570 ms):** You're referring to the warehouse task. Can you tell me what kind of box you're talking about?
  - FAIL reply any_of: wanted one of ['catch', 'repeat', 'again', "didn't get", 'not sure', 'understand', 'mean', 'which']

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### PASS · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (222 ms):** That's fine.

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (152 ms):** That's fine.

### FAIL · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (449 ms):** Hi, I'm Ava. How can I help you today?
- **User:** Who are you and what do you do?
  **Ava (1322 ms):** I'm a voice assistant built by a small team at a hackathon in Berlin. I help with everyday questions and tasks, like explaining things, planning, doing maths, and more.
- **User:** Can you help me with a delivery?
  **Ava (515 ms):** I can help with warehouse and delivery tasks. What's the task you need help with?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (353 ms):** It was nice chatting with you. Have a great day!
  - FAIL reply any_of: wanted one of ['bye', 'later', 'see you', 'take care', 'here']

### PASS · help-01 (P0, B9-everyday)
- **User:** How do I say where is the train station in German?
  **Ava (464 ms):** You say "Wo ist der Bahnhof?"

### PASS · help-02 (P0, B9-everyday)
- **User:** What's fifteen percent of forty eight euros?
  **Ava (339 ms):** That's 7 euros 20.

### PASS · help-03 (P0, B9-everyday)
- **User:** Give me an idea for a quick dinner tonight.
  **Ava (337 ms):** What do you feel like eating tonight?

### PASS · help-04 (P1, B9-everyday)
- **User:** Explain how a heat pump works, short.
  **Ava (2537 ms):** A heat pump works by using refrigeration to transfer heat from one place to another. It's like a big fan that moves heat from the outside air into your home, or from the ground if it's a ground-source heat pump.

### PASS · help-05 (P1, B9-everyday)
- **User:** I have a job interview tomorrow, any tip?
  **Ava (517 ms):** Be yourself and be prepared to talk about your skills and experiences.

### PASS · help-06 (P1, B9-everyday)
- **User:** How many grams is one pound?
  **Ava (511 ms):** One pound is equal to 453.59 grams.

### FAIL · help-07 (P0, B9-everyday)
- **User:** Is there a good restaurant nearby?
  **Ava (1082 ms):** I don't know what's nearby, but I can help you find one if you tell me what kind of food you're in the mood for.
  - FAIL reply any_of: wanted one of ["can't see", "don't know where", 'location', 'nearby yet', "can't tell", "don't have", 'look up']

### PASS · help-08 (P1, B9-everyday)
- **User:** Help me write a short message to my boss that I'll be ten minutes late.
  **Ava (459 ms):** What's the message you want to write?

### PASS · real-01 (P0, B10-real)
- **User:** So I'm looking for a restaurant nearby, we have a fine wine.
  **Ava (824 ms):** Fine wine sounds lovely. Can you tell me what kind of cuisine you're in the mood for?

### PASS · real-02 (P0, B10-real)
- **User:** I'm going home, where are you going?
  **Ava (544 ms):** I'm just going to be here, on this laptop, waiting for you to talk to me again.

### PASS · real-03 (P0, B10-real)
- **User:** Hi Ava
  **Ava (458 ms):** Hi, I'm Ava. How can I help you today?
- **User:** I'm going home.
  **Ava (355 ms):** Sounds like you're heading back home. Is everything okay?
- **User:** So are you ready for another task?
  **Ava (581 ms):** I'm ready to help with whatever you need. What's on your mind?
- **User:** Well, I don't have a bad eyesight.
  **Ava (356 ms):** I'm ready to help then. What do you need assistance with?
- **User:** All right.
  **Ava (628 ms):** You didn't finish saying what's on your mind. Can you tell me what's next?

### PASS · real-04 (P1, B10-real)
- **User:** You're a fine man.
  **Ava (288 ms):** Thank you, I try my best to help.
