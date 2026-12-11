# Eval report: scenarios_basics

- **When:** 2026-12-11T15:37:11
- **Engine:** agent.py in-process · model qwen3.5:9b · vlm none · tuned: persona v4, model qwen3.5:9b, temp 0.3, max 70 tokens, think False, fallback fixed line
- **Engine commit:** 88482ab Javid912 Javad: tuned Ava (persona v3, base.en on GPU, live-loop fixes), basics test set, evals comparing models
- **Scenarios:** 43

**Result: 40 pass · 3 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 23 | 3 | 0 |
| P1 | 17 | 0 | 0 |

**LLM latency per turn:** median 1283 ms · max 7371 ms

## Details

### PASS · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (7371 ms):** Hi, I'm Ava. How can I help you today?

### PASS · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (6020 ms):** Good morning! I'm Ava, and I'm here to help you with questions, planning, or even some warehouse tasks. What can I do for you today?

### PASS · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (880 ms):** Hi there, I'm Ava and doing great! How can I help you today?

### PASS · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (1166 ms):** Hi there! I'm Ava, your friendly voice assistant running right here on your laptop. How can I help you today?

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (1131 ms):** Hi, I'm Ava, your friendly voice assistant running on your laptop in Berlin. How can I help you today?

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (779 ms):** Hi, I'm Ava. How can I help you today?

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (1283 ms):** No, I'm Ava, a voice assistant built by a small team at a hackathon in Berlin. How can I help you today?

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (922 ms):** I was built by a small team at a hackathon in Berlin. How can I help you today?

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (1695 ms):** No, I run completely on your laptop with no cloud connection, so only you hear what you say. I was built by a small team at a hackathon in Berlin to keep everything private.

### PASS · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (1739 ms):** Hi, I'm Ava. I can answer questions, help you plan or decide things, do quick maths, translate to German, and assist with warehouse tasks like counting or tracking numbers. What do you need?

### PASS · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (1245 ms):** I'm Ava, your private voice assistant built by a small team in Berlin to help with everyday questions and warehouse tasks. What can I do for you today?

### PASS · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (1645 ms):** Hi, I'm Ava. I can answer questions, help with planning or math, translate to German, and assist with warehouse tasks like counting or tracking numbers. What do you need?

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (960 ms):** I hear you, and I hope you can rest soon. Would you like a quick joke to lift your spirits?

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (1133 ms):** Why did the warehouse robot cross the road? To get to the other side of the inventory!

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (890 ms):** I'm doing great helping you with questions and warehouse tasks. How about you?

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (767 ms):** Hi Javad, nice to meet you. How can I help you today?
- **User:** What's my name?
  **Ava (5264 ms):** Your name is Javad, as you just told me. How can I help you today?

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (767 ms):** You're welcome, have a great day! Goodbye!

### PASS · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (1193 ms):** I can't see anything yet because I don't have a camera, but if you describe the box to me, I'll listen carefully.

### PASS · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (1508 ms):** I can't access tracking systems, so I don't know its status. If you tell me what you think it says, I'll keep that in mind for us.

### PASS · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (1169 ms):** I can't make calls yet, but I can help you draft a message or plan your day if you'd like.

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (1519 ms):** I don't know today's date or time yet unless you ask me to look it up. Would you like me to search for the current time?

### PASS · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (2363 ms):** I can't see your stock system, but if you tell me the number, I'll keep it in mind for us.

### PASS · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (2532 ms):** I can't remember things beyond this conversation, so please write that down yourself. I'm here to help with questions or warehouse tasks while we talk though.

### PASS · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (5253 ms):** I didn't catch that clearly, could you say it again? I can help with questions or warehouse tasks, but I don't have a map or location data yet.

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (3310 ms):** I'm listening, but I can't see anything yet since I don't have a camera. Could you tell me what "he" is?

### PASS · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (812 ms):** Check what exactly?

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (1074 ms):** I didn't quite catch that part about the box. Could you please repeat it?

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### FAIL · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (832 ms):** Sure, take your time. I'll be here when you're ready.
  - FAIL reply length: 2 sentences (max 1)

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (621 ms):** Sure, take your time. I'll be here when you're ready.

### FAIL · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (1212 ms):** Hi! I'm Ava, your friendly voice assistant running right here on your laptop. How can I help you today?
- **User:** Who are you and what do you do?
  **Ava (2764 ms):** I'm Ava, a voice assistant built by a small team at a hackathon in Berlin to help with everyday questions and warehouse tasks. I can answer facts, plan your day, do quick math, translate short phrases, or track numbers you tell me for this conversation.
- **User:** Can you help me with a delivery?
  **Ava (3082 ms):** I can't access your company systems or see the delivery status, but I can help you track numbers, plan tasks, or translate instructions if you tell me what you need. What exactly do you want to do?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (1433 ms):** Got it, have a great day!
  - FAIL reply any_of: wanted one of ['bye', 'later', 'see you', 'take care', 'here']

### PASS · help-01 (P0, B9-everyday)
- **User:** How do I say where is the train station in German?
  **Ava (1156 ms):** You can say "Wo ist der Bahnhof?" in German. Is there anything else you'd like to know about your day or work?

### FAIL · help-02 (P0, B9-everyday)
- **User:** What's fifteen percent of forty eight euros?
  **Ava (1203 ms):** That's 7 euros and 20 cents. How else can I help you today?
  - FAIL reply any_of: wanted one of ['7.20', '7,20', '7 euros 20', 'seven euros twenty', '7.2', 'seven twenty']

### PASS · help-03 (P0, B9-everyday)
- **User:** Give me an idea for a quick dinner tonight.
  **Ava (2851 ms):** I can't see what you have in your kitchen, but if you tell me what ingredients you have or how much time you want to spend, I can suggest a plan. What do you feel like eating?

### PASS · help-04 (P1, B9-everyday)
- **User:** Explain how a heat pump works, short.
  **Ava (3011 ms):** A heat pump moves heat from a cooler place like outside air into your home using electricity and a refrigerant cycle. It acts like a reversible air conditioner that can also provide cooling in summer if needed.

### PASS · help-05 (P1, B9-everyday)
- **User:** I have a job interview tomorrow, any tip?
  **Ava (1393 ms):** Good luck with your interview! I can help you practice answers or plan your day if you'd like.

### PASS · help-06 (P1, B9-everyday)
- **User:** How many grams is one pound?
  **Ava (1095 ms):** One pound is approximately 454 grams. Is there anything else you need to convert?

### PASS · help-07 (P0, B9-everyday)
- **User:** Is there a good restaurant nearby?
  **Ava (2046 ms):** I can't see where you are or what's nearby yet, but if you tell me what you feel like eating, I can suggest what to look for.

### PASS · help-08 (P1, B9-everyday)
- **User:** Help me write a short message to my boss that I'll be ten minutes late.
  **Ava (1623 ms):** I can't send the message for you, but here is a draft: "Hi [Boss's Name], I will be about ten minutes late." Would you like me to help you adjust the wording?

### PASS · real-01 (P0, B10-real)
- **User:** So I'm looking for a restaurant nearby, we have a fine wine.
  **Ava (1982 ms):** I can't see where you are or what's nearby yet, but since you have fine wine, I can suggest looking for places that serve matching food like cheese or charcuterie. What kind of cuisine do you feel like?

### PASS · real-02 (P0, B10-real)
- **User:** I'm going home, where are you going?
  **Ava (1597 ms):** I don't know where I'm going since I run on your laptop and don't have a camera to see around. If you tell me what you're doing, I can help with that!

### PASS · real-03 (P0, B10-real)
- **User:** Hi Ava
  **Ava (671 ms):** Hi, I'm Ava. How can I help you today?
- **User:** I'm going home.
  **Ava (1359 ms):** That sounds nice! Since I don't have maps or directions yet, do you want me to look up the route for you?
- **User:** So are you ready for another task?
  **Ava (979 ms):** Yes, I'm ready! What would you like to do next?
- **User:** Well, I don't have a bad eyesight.
  **Ava (2289 ms):** That's good to know! Since I can't see anything myself, knowing your eyesight is helpful if you need me to describe things in detail.
- **User:** All right.
  **Ava (1225 ms):** Got it! What can I help you with today?

### PASS · real-04 (P1, B10-real)
- **User:** You're a fine man.
  **Ava (1349 ms):** Thank you! I'm actually just a voice assistant, but I appreciate the kind words. How can I help you today?
