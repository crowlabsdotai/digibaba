# Track C: Story (identity, UI design, demo, pitch, submission)

**Owner:** _name_ (UI/UX, product design)
**Status:** done: — · doing: — · blocked: —

You own how Ava looks, sounds and is presented: the **2-minute pitch**, the **backup demo video** and the **submission**. You'll find the work in `pitch/` and `design/`. Read [../PLAN.md](../PLAN.md) first; the technical parts are not yours to worry about.

## P0: Inputs the engineers need early
- **C0.1** **Get the submission requirements now**: platform, deadline, required fields, video length and format, whether a public repo or slides are required, and the judging criteria. Paste them into `pitch/SUBMISSION.md`. Everything else is shaped by this.
- **C0.2** **Demo scenario** (`pitch/DEMO.md`): a real 5–10 minute walk near the venue, with 4–5 beats that show each ability. Starting draft:
  1. "Hey Ava, where am I?" → location
  2. Points the camera at a building: "What's this?" → vision
  3. "Is it open today? Anything happening there?" → web search
  4. "I need a coffee. Take me to the closest good café." → nearby + directions
  5. Walking, Ava speaks the turns herself → "You've arrived, enjoy!"

  Walk the route once. Note the spots with bad GPS (tall buildings) and noise.

## P1: Ava's identity
- **C1.1** Personality brief, half a page: who Ava is, her tone, what she never does. Track A turns this into the system prompt (`server/ava/persona.md`), and you review it.
- **C1.2** Voice: listen to the Kokoro English voices (for example `af_heart`, `af_bella`, `bf_emma`; ask A for samples) and pick one.
- **C1.3** Visual identity: name lockup, colour, an "orb" that shows her states (idle / listening / thinking / speaking / using a tool), app icon (512 px + 192 px) and PWA splash screen.

## P2: PWA design (one screen, phone held while walking)
- **C2.1** In Figma (or similar): Start screen; main screen with orb, live captions, push-to-talk, 👁 look button and route card (next turn + distance + mini map); error toast. Design for one-handed use, outdoor glare (high contrast) and big touch targets.
- **C2.2** Hand off to B as CSS variables (colours, type, spacing) plus orb animation specs (CSS/Lottie) in `design/`. B builds it in P4.

## P3: Pitch (2 minutes, timed)
- **C3.1** Story outline, `pitch/PITCH.md`. Suggested timing:
  | Time | Beat |
  |---|---|
  | 0:00–0:15 | **Hook**: today's city assistants send your voice, your camera and your location to someone's cloud. |
  | 0:15–0:25 | **Meet Ava**: a companion who sees, hears and guides you, with her whole brain in your backpack. |
  | 0:25–1:20 | **Demo**: live if it's stable, else the video. Show the beats from DEMO.md. |
  | 1:20–1:40 | **How**: phone = senses, laptop = brain, zero cloud AI. One clean architecture diagram and the latency number from A. |
  | 1:40–2:00 | **Why it matters and what's next**: privacy, works with any phone, the next steps from PLAN. Then team and ask. |
- **C3.2** Slides: 4–6 slides at most, mostly visual. The architecture diagram should be readable in 3 seconds.
- **C3.3** Rehearse at least twice with a timer, the second time with the whole team.

## P4: Backup video (mandatory)
- **C4.1** Film the demo walk as soon as P3 works. Use a screen recording of the phone plus a second phone filming the street and person, with Ava's audio captured. Cut it to ≤55 s for the pitch, plus the full length if the submission wants it.
- **C4.2** Overlay small captions ("running on the laptop in the backpack, no cloud AI").

## Freeze: Submission
- **C5.1** Fill in `pitch/SUBMISSION.md`: name, tagline, description (problem / solution / how it works / what's next), tech list, team, links.
- **C5.2** Assets: 3–4 screenshots, architecture diagram, video link, repo link. Check the repo README looks presentable.
- **C5.3** Submit **at least 1 hour before the deadline**, then check that the submission renders correctly.

## Done means
The pitch fits in 2:00 with a timer, the backup video exists and the submission is in.
