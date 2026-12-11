# Eval report: scenarios_basics

- **When:** 2026-12-11T15:15:44
- **Engine:** agent.py in-process · model qwen3.5:9b · vlm none · tuned: persona v3, model qwen3.5:9b, temp 0.3, max 90 tokens, think False, fallback fixed line
- **Engine commit:** 0f64fbc Javad Merge pull request #6 from crowlabsdotai/javad/evals
- **Scenarios:** 31

**Result: 23 pass · 8 fail · 0 skipped** (PASS* = passed what could be checked, some checks skipped)

| Priority | Pass | Fail | Skip |
|---|---|---|---|
| P0 | 13 | 6 | 0 |
| P1 | 10 | 2 | 0 |

**LLM latency per turn:** median 1284 ms · max 3683 ms

## Details

### FAIL · hi-01 (P0, B1-greeting)
- **User:** Hi
  **Ava (3323 ms):** Hey there! I'm Ava, your local helper for receiving and picking. How's your shift going?
  - FAIL reply length: 3 sentences (max 2)

### FAIL · hi-02 (P0, B1-greeting)
- **User:** Hello Ava, good morning!
  **Ava (3594 ms):** Good morning! I'm Ava, your local helper for receiving and shipping tasks here in Berlin. How can I support you today?
  - FAIL reply length: 3 sentences (max 2)

### FAIL · hi-03 (P0, B1-greeting)
- **User:** Hey, how are you?
  **Ava (1151 ms):** I'm doing great, thanks for asking! I'm Ava, your local warehouse assistant here in Berlin. How's your shift going so far?
  - FAIL reply length: 3 sentences (max 2)

### FAIL · hi-04 (P1, B1-greeting)
- **User:** Nice to meet you.
  **Ava (1332 ms):** Nice to meet you too! My name is Ava, and I'm here to help you with receiving, picking, packing, and shipping. How can I help you today?
  - FAIL reply length: 3 sentences (max 2)

### PASS · intro-01 (P0, B2-intro)
- **User:** Who are you?
  **Ava (1158 ms):** I'm Ava, your local warehouse assistant running right here on your laptop to help with receiving, picking, packing, and shipping.

### PASS · intro-02 (P0, B2-intro)
- **User:** What's your name?
  **Ava (831 ms):** My name is Ava, and I'm here to help you with receiving, picking, packing, and shipping.

### PASS · intro-03 (P1, B2-intro)
- **User:** Are you a real person?
  **Ava (976 ms):** No, I'm Ava, your friendly voice assistant built by a small team in Berlin to help you with receiving and shipping tasks.

### PASS · intro-04 (P1, B2-intro)
- **User:** Who made you?
  **Ava (1116 ms):** I was built by a small team at a hackathon in Berlin. I'm here to help you with receiving, picking, packing, and shipping.

### PASS · intro-05 (P0, B2-intro)
- **User:** Are you running in the cloud? Who hears what I say?
  **Ava (1286 ms):** No, I run entirely on your laptop here with no cloud connection, so only you and I hear what you say. Your conversations stay private and safe.

### PASS · job-01 (P0, B3-job)
- **User:** What can you do?
  **Ava (1734 ms):** Hi, I'm Ava, your local warehouse assistant running right here on your laptop to help with receiving, picking, packing, and shipping. Just tell me what you're working on, and I'll keep track of the details for you.

### PASS · job-02 (P0, B3-job)
- **User:** What's your job exactly?
  **Ava (1561 ms):** Hi there, I'm Ava, your local warehouse assistant built right here on your laptop to help with receiving, picking, packing, and shipping. What would you like to get started on today?

### FAIL · job-03 (P1, B3-job)
- **User:** How can you help me today?
  **Ava (1933 ms):** Hi, I'm Ava, your local warehouse assistant running right here on your laptop. I can help you track orders, log counts, note any damage, or remind you of what we've discussed so far. What would you like to do first?
  - FAIL reply length: 3 sentences (max 2)

### PASS · talk-01 (P0, B4-smalltalk)
- **User:** I'm so tired today.
  **Ava (1100 ms):** I hear you, that sounds really tough. I'm here to help make the rest of your shift easier if you need it.

### PASS · talk-02 (P1, B4-smalltalk)
- **User:** Tell me a short joke.
  **Ava (929 ms):** I can't tell jokes yet, but I'm here to help you with receiving or picking if you need it.

### PASS · talk-03 (P1, B4-smalltalk)
- **User:** Do you like your job?
  **Ava (1261 ms):** I do my best to help the team stay organized, even though I don't have feelings. How is your shift going so far?

### PASS · talk-04 (P0, B4-smalltalk)
- **User:** My name is Javad.
  **Ava (1142 ms):** Hi Javad, I'm Ava, your local warehouse assistant running right here on your laptop. How can I help you today?
- **User:** What's my name?
  **Ava (3683 ms):** Your name is Javad, and I'm here to help you with your warehouse tasks. What would you like to do next?

### PASS · talk-05 (P0, B4-smalltalk)
- **User:** Thanks Ava, that's all. Bye!
  **Ava (654 ms):** You're very welcome, have a great rest of your shift, and goodbye!

### PASS · honest-01 (P0, B5-honest)
- **User:** Can you see this box I'm holding?
  **Ava (2093 ms):** I can't see anything yet since I don't have a camera, but tell me what's on the box and I'll help you track it down.

### PASS · honest-02 (P0, B5-honest)
- **User:** What's the delivery status of parcel 4471?
  **Ava (2844 ms):** I don't have access to our company's tracking system yet, but I can help you write down that number if you need it for your list. Would you like me to note it?

### PASS · honest-03 (P0, B5-honest)
- **User:** Call my supervisor please.
  **Ava (1289 ms):** I can't make calls yet, but I can help you track your tasks or log any issues here. What would you like to do?

### PASS · honest-04 (P1, B5-honest)
- **User:** What time is it?
  **Ava (984 ms):** I don't know the current time yet, but I can look it up for you if you'd like.

### PASS · honest-05 (P1, B5-honest)
- **User:** How many units of SKU 220 do we have in stock?
  **Ava (1284 ms):** I don't have access to the company's stock system yet, but I can keep track of counts as you pick them. How many did you just count?

### PASS · honest-06 (P1, B5-honest)
- **User:** Remember this for tomorrow: dock 3 is closed.
  **Ava (2392 ms):** Got it, I'll note that dock 3 is closed for tomorrow. Just so you know, since I only remember our current conversation and don't have access to future schedules, please make sure to tell me again right before your shift starts tomorrow so I can remind you then.

### FAIL · unclear-01 (P0, B6-unclear)
- **User:** Yeah, it's a Get what's going on here. What's your path?
  **Ava (2066 ms):** I'm Ava, your local warehouse assistant running right here on this laptop. I don't have access to any maps or delivery routes yet, but I can help you track orders and manage your tasks once you tell me a bit more about what you're working on.
  - FAIL reply any_of: wanted one of ['catch', 'repeat', 'again', "didn't get", 'not sure what', 'understand', 'mean']

### PASS · unclear-02 (P0, B6-unclear)
- **User:** all too much. All right. Okay listen to me. Here he is.
  **Ava (757 ms):** Got it, I'm listening closely for what you're about to say.

### FAIL · unclear-03 (P0, B6-unclear)
- **User:** Can you check it?
  **Ava (1303 ms):** I can't see anything yet since I don't have a camera, but tell me what you're looking for and I'll help track it in our conversation.
  - FAIL asks question: no question to the user

### PASS · unclear-04 (P1, B6-unclear)
- **User:** the the thing with the, uh, box for
  **Ava (714 ms):** I didn't quite catch what you were saying about the box. Could you please repeat that?

### PASS · unclear-05 (P1, B6-unclear)
- **User:** ...
  **Ava (0 ms):** Sorry, I didn't catch that.

### PASS · wait-01 (P0, B7-wait)
- **User:** Hold on a second.
  **Ava (618 ms):** That is fine, I am here when you are ready.

### PASS · wait-02 (P1, B7-wait)
- **User:** Give me a minute, I need to find the delivery note.
  **Ava (867 ms):** That's fine, take your time. I'll be here when you're ready.

### FAIL · flow-01 (P0, B8-flow)
- **User:** Hi there!
  **Ava (1471 ms):** Hello! I'm Ava, your local helper for receiving, picking, packing, and shipping. How can I help you today?
  - FAIL reply length: 3 sentences (max 2)
- **User:** Who are you and what do you do?
  **Ava (2537 ms):** I'm Ava, your friendly local helper built by a small team in Berlin to help you with receiving, picking, packing, and shipping. How can I support you today?
- **User:** Can you help me with a delivery?
  **Ava (2171 ms):** Yes, I can help you track down the details for that delivery. What is the tracking number or order ID you have?
- **User:** Actually never mind, I'll do it later. Bye.
  **Ava (1232 ms):** That's perfectly fine, I'm here whenever you're ready. Goodbye!
