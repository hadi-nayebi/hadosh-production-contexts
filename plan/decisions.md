# Quadrillion, Claude cut: decision log

Each line: date, round, decision, reason. The full reasoning for every visual choice is in the JSON "why" fields on the branch quadrillions/claude-scale.

- Dec 13, r1-r3: build as a video-agnostic HTML compiler + JSON decision layer + assets (Hadi's rule). Script kept within 20% of the published 336 words (v4: 400 words).
- Dec 13, r3: Hadi scored the cut at most 20/100. Decision: start over from a written plan (plan/DIRECTOR.md: story arc, scenes, visual grammar) before production.
- Dec 14, r4: one place for the whole film: a city at blue hour; west is the past, east the present; tokens flow west to east. Reason: one place gives continuity between acts instead of slides.
- Dec 14: Hadi's rules adopted: at most 1% random choices; swarm vs stream decided per shot; screenshot-check every effect; soft, not sharp; Chapter 0 leads into Chapter 1.
- Dec 14, r5-r8: softer look (plan/SOFT.md): lifted shadows, haze, rounded type, slower camera; narration at natural speed, no speed changes.
- Dec 15, r9: independent review about 53/100. Fixed: GPT label, month cube colour, ChatGPT timing, captions held while read.
- Dec 16, r10: Act 4 camera travels along the river as stages are named; electricity light spreads slowly; Act 3 camera circles the desk; city materials (stone/glass windows, brick stacks, lamp pools). Independent review about 55/100: not ready.
- Dec 16, r10: conclusion: the code-drawn box city has plateaued (three reviews in a row call it flat and dated). Question sent to Hadi before building more: keep refining the 3D city, or move the city to soft painted backdrop plates.
- Dec 16: process change: the reviewer is calibrated against Hadi's own scores (r3 at most 20, the 2:57 cut under 20), not against measured checks; stills per act go to Drive before each full render; one question to Hadi before any choice that changes the result.
- Dec 19, r15: figure-ground rule. The place is a stage, never a character: the city and study are graded to low saturation (0.38), low contrast (0.45) around one mid value, highlights compressed above 0.30, and softened behind the page while it is read; window lights clustered and scaled to 45%. Characters (swarm, tokens, numbers, captions, pages) are never graded and keep full colour and contrast. Reason: Hadi, Dec 19: the city style competed with the visual elements. Set in units/world.json (world.stage) with its why.
- Dec 19, r15: end question shows no numbers (the vector row was removed). Reason: the answer belongs to the next film; numbers on screen gave it away (Hadi, Dec 19).
- Dec 19, r15: swarm per shot: the opening ball now opens into a murmuration; dimmer behind the word tiles; Transformer stacks are clean rows of 12 tokens per layer (144, was about 1,200 fuzzy dots). Reasons in the act JSON why fields.
- Dec 19, r15: transcript v5 (plan/TRANSCRIPT-r15.md): back to Hadi's wording, 81% his, +17.4%; additions kept only where they helped. New take requested in HQ s-claude-q4-006; the cut keeps the v4 take until it arrives.
- Dec 20, r16: Hadi scored round 15 at 30 (the transcript degraded; visuals better but below average; more than half of the motion graphics random against the words). Transcript v6: every published word kept in order (100%), only four additions that help a general viewer (token definition, boat/horse, ChatGPT line, closing question), +18.8%, 84% his. Line-by-line table in plan/TRANSCRIPT-r16.md. One take requested (HQ s-claude-q4-007).
