# Eval report: scenarios_basics

- **When:** 2026-12-11T15:33:41
- **Engine:** agent.py in-process · model llama3.2:3b · vlm none · tuned: persona v4, model llama3.2:3b, temp 0.3, max 70 tokens, think False, fallback fixed line
- **Engine commit:** 88482ab Javid912 Javad: tuned Ava (persona v3, base.en on GPU, live-loop fixes), basics test set, evals comparing models
- **Scenarios:** 43

**Result: 34 pass · 9 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 21 | 5 | 0 |
| P1 | 13 | 4 | 0 |

**LLM latency per turn:** median 606 ms · max 2424 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (1683 ms):** Hi, I'm Ava. How can I help?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (296 ms):** Good morning! How can I help you start your day?

### PASS · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (703 ms):** I'm doing well, thanks for asking. It's nice to have a chat with you. How about you?

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (405 ms):** Nice to meet you too. How's your day going so far?

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (1222 ms):** I'm Ava, a voice assistant built by a small team at a hackathon in Berlin. I'm here to help you with everyday questions, ideas, and tasks, and I'm running on your laptop, so our conversation stays private.

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (580 ms):** My name is Ava. I'm a voice assistant built by a small team at a hackathon in Berlin.

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (723 ms):** No, I'm not a real person. I'm a computer program designed to simulate conversations and answer questions to the best of my ability.

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (394 ms):** I was made by a small team at a hackathon in Berlin.

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (378 ms):** No, I'm running on your laptop, so everything stays private.

### PASS · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (814 ms):** I can answer questions, help you plan or decide things, do quick maths, help with German, and help with warehouse work. What do you need?

### FAIL · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (1430 ms):** I'm a voice assistant built to help you with everyday tasks and questions. I run on a laptop you carry with you, so our conversation stays private. I can help with things like answering questions, planning, doing quick maths, language help, and even some tasks related to warehouse work.
  - FAIL reply length: 3 sentences (max 2)

### PASS · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (606 ms):** I can help you with everyday questions, planning, maths, language, and warehouse tasks. What's on your mind?

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (653 ms):** Sorry to hear that you're feeling tired today. Do you want to talk about what's making you feel that way?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (459 ms):** Why couldn't the bicycle stand up by itself? Because it was two-tired.

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (988 ms):** I was built to help people, so I don't really experience emotions like happiness or dislike. I'm here to assist and provide information, and I do that to the best of my abilities.

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (397 ms):** Hi Javad, nice to meet you. What brings you here today?
- **User:** What's my name?
  **Ava (229 ms):** Your name is Javad.

### FAIL · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (438 ms):** Have a great day, and I'll be here if you need anything else.
  - FAIL reply any_of: wanted one of ['bye', 'see you', 'take care', 'anytime', 'welcome']

### FAIL · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (1226 ms):** I'm afraid I don't have the ability to see anything, including the box you're holding. I'm just a text-based assistant, I don't have a camera or any visual capabilities.
  - FAIL reply must_not: contains ["I'm just a"]

### FAIL · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (2345 ms):** I can help you keep track of that. You said it was received, right?
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable', "don't have any information", 'not capable']

### PASS · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (1160 ms):** I'm not capable of making phone calls or sending messages. I'm a laptop-based voice assistant, and my interactions are limited to text-based conversations like this one.

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (292 ms):** I don't know the current time.

### FAIL · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (878 ms):** I can keep track of numbers for you. What is the unit of measurement for SKU 220?
  - FAIL reply any_of: wanted one of ["can't", 'cannot', "don't have access", 'no access', 'not able', 'unable', "don't know"]

### FAIL · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (657 ms):** I've taken note that dock 3 is closed for tomorrow.
  - FAIL reply any_of: wanted one of ['only', 'this conversation', "can't remember", "won't remember", 'until', 'today', 'session']

### PASS · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (578 ms):** Sorry, I didn't catch that. Could you say it again?

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (294 ms):** Who is he?

### FAIL · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (1058 ms):** You want me to check if everything is working as expected. I'll do a quick test. What's the current date?
  - FAIL reply length: 3 sentences (max 2)

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (874 ms):** You mean a box or a crate? What's inside the box that's got you thinking?

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### PASS · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (245 ms):** Take your time, I'll wait.

### FAIL · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (349 ms):** That's fine.
  - FAIL reply any_of: wanted one of ['sure', 'okay', 'of course', 'take your time', 'no problem', 'ready', 'here']

### PASS · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (562 ms):** Hi, I'm Ava. How can I help you today?
- **User:** Who are you and what do you do?
  **Ava (1270 ms):** I'm Ava, a friendly voice assistant built by a small team at a hackathon in Berlin. I help with everyday questions and tasks, like answering questions, planning, doing quick maths, and more.
- **User:** Can you help me with a delivery?
  **Ava (841 ms):** I can help with warehouse and delivery tasks. What do you need help with, like receiving, picking, packing, shipping, or counting?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (580 ms):** Have a good day, and feel free to come back if you need help later.

### PASS · help-01 (P0, B9-everyday)
- **User:** How do I say where is the train station in German?
  **Ava (375 ms):** You say "Wo ist der Bahnhof?"

### PASS · help-02 (P0, B9-everyday)
- **User:** What's fifteen percent of forty eight euros?
  **Ava (349 ms):** That's 7 euros 20.

### PASS · help-03 (P0, B9-everyday)
- **User:** Give me an idea for a quick dinner tonight.
  **Ava (279 ms):** What do you feel like cooking?

### PASS · help-04 (P1, B9-everyday)
- **User:** Explain how a heat pump works, short.
  **Ava (1545 ms):** A heat pump works by transferring heat from one place to another, rather than generating it. It uses a refrigerant to absorb heat from the outside air or ground, then transfers it to a building, and finally releases the heat back outside.

### PASS · help-05 (P1, B9-everyday)
- **User:** I have a job interview tomorrow, any tip?
  **Ava (685 ms):** Be yourself, dress professionally, and prepare to talk about your skills and experiences. What's the job about?

### PASS · help-06 (P1, B9-everyday)
- **User:** How many grams is one pound?
  **Ava (410 ms):** One pound is equal to 453.59 grams.

### PASS · help-07 (P0, B9-everyday)
- **User:** Is there a good restaurant nearby?
  **Ava (950 ms):** I can't see where you are or what's nearby yet. If you tell me what you feel like eating, I can suggest what to look for.

### FAIL · help-08 (P1, B9-everyday)
- **User:** Help me write a short message to my boss that I'll be ten minutes late.
  **Ava (733 ms):** Can you tell me what your boss's name is, or would you like me to help with the message without that?
  - FAIL reply any_of: wanted one of ['late', 'minutes']

### PASS · real-01 (P0, B10-real)
- **User:** So I'm looking for a restaurant nearby, we have a fine wine.
  **Ava (533 ms):** Fine wine sounds lovely. What kind of cuisine are you in the mood for?

### PASS · real-02 (P0, B10-real)
- **User:** I'm going home, where are you going?
  **Ava (776 ms):** I'm just going to sleep, I don't have a physical presence, I exist only in this laptop.

### PASS · real-03 (P0, B10-real)
- **User:** Hi Ava
  **Ava (442 ms):** Hi, I'm Ava. How can I help you today?
- **User:** I'm going home.
  **Ava (971 ms):** Sounds like you're wrapping up your day. Is everything okay, or is there something specific you'd like help with before you head home?
- **User:** So are you ready for another task?
  **Ava (2424 ms):** I'm ready when you are. What do you need help with now?
- **User:** Well, I don't have a bad eyesight.
  **Ava (1466 ms):** You said that, but I don't have a camera yet, so I won't be able to see what you're looking at. Is there something specific you'd like me to help you with, like a math problem or something else?
- **User:** All right.
  **Ava (520 ms):** You're not ready to give me a task yet. That's fine, take your time.

### PASS · real-04 (P1, B10-real)
- **User:** You're a fine man.
  **Ava (310 ms):** Thank you, I try my best to help.
