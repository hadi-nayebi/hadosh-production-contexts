# Unit 5 two-way passage — pacing v2 (job J02, Dec 24, 2026 ~12:50 EST)

Replaces the pause table in `PACING-TWO-WAY.md` (superseded 12:40). Research only: no Blender, no renders, no voice generation.

**Hadi's rules:**
- 12:40: "never go above and accepted research value… Don't choose any arbitrary number."
- 12:43: "If you have to add one pros to fill the gap then you can do it but you cannot create long pauses… find a good prose to fill that gap."

**WORDING GOES TO HADI BEFORE ANY GENERATION.** No fal call until he approves the exact line.

## Research values used

From `unit1-ravi-v4/pause-research.md`, with the same sources as Unit 1. Each gap uses the audiobook median for its type, so no number is picked by hand:

| Type | Range | Value used | Source of the value |
|---|---|---|---|
| Sentence, same idea | 0.70–0.95 s | **0.87 s (26 f)** | Bailly & Gouvernayre 2012, between sentences ~874 ms |
| Idea / section shift | 1.1–1.5 s | **1.43 s (43 f)** | Bailly & Gouvernayre 2012, between paragraphs ~1426 ms |
| Colon-like sentence break (second sentence completes the first) | — | keep as recorded | Unit 1 precedent, pause #5: a longer gap would split them |

Gaps were measured on the delivered voice track `unit5-ravi-v2/work/audio/u5-v2-voice.wav` with `silencedetect` (-42 dB, ≥0.12 s), the same method as Unit 1. Frames are v5b frames. The builder re-measures exact sample edges before cutting.

**Speaking rate:** measured over all of Unit 5 at **21.8 characters per second** (1,448 chars of speech in 66.4 s). Durations of new lines are estimated from that rate.

## 1. Every pause in the passage

| # | v5b frames | Before / after | Type | Now | Chosen | Change |
|---|---|---|---|---|---|---|
| G0 | 1522–1538 | "…draw these arrows." / "As straight lines…" | colon-like (the two ways follow) | 0.53 s | 0.53 s | keep |
| G1 | 1593–1647 | "…from the distant origin." / "Or bend them…" | sentence | **1.80 s, above range (never reviewed)** | becomes two sentence gaps, 0.87 s each, around new line L1 | +L1 −0.06 s |
| G2 | 1697–1715 | "…at the local origin." / "Their fourth coordinate…" | sentence | 0.58 s | 0.87 s | +9 f |
| G3 | 1765–1783 | "…is identical." / "Here we magnify…" | sentence | 0.60 s | 0.87 s | +8 f |
| G4 | 1853–1870 | "…in the other three." / "We'll stay with…" | sentence | 0.55 s | 0.87 s | +10 f |
| G5 | 1965–1999 | "…when we need it." / "On the tray…" | section shift (local → shared comparison) | 1.12 s | 1.43 s | +9 f |
| — | 2821–2854 | "We'll come back to that." / "Now look back…" | section shift (item 27) | 1.10 s | keep, in range | 0 |
| G6 | 2937–2953 | "…toward the local origin." / "As the shafts line up…" | sentence | 0.52 s | 0.87 s | +10 f |

No pause exceeds its range. The longest silence in the passage is G5 at 1.43 s.

## 2. Where the picture needs more than words plus in-range pauses

| Visual phase | Needs | What carries it now |
|---|---|---|
| Slide toward the tips, arrows bunch up, straight lines turn dashed | ~5.0 s (camera at authored speed ~3.6 s, plus dashing readable) | **Gap: only ~1 s at in-range pauses. New line L1 fills it.** |
| Bend on "Or bend them at the local origin." | 1.9 s | the words themselves (item 25 approved: bend starts on "Or", complete on "origin") |
| Landing: dashed lines vanish behind the curves | ~1.3 s | **runs under "Their fourth coordinate is identical."** The picture shows what the words say (the shared part is the same, so it disappears behind the bend). No line needed. |
| Still beat on the landed view | ~0.9–1.3 s | G3, 0.87 s, after "identical." |
| Look-back slide and handover | ~5–6 s | slide 2854–2997 plus G6 (+10 f). The handover runs under "As the shafts line up", which names exactly what is shown. No line needed. |

### Line L1 (required): insert after "As straight lines from the distant origin.", before "Or bend them at the local origin."

| Option | Wording | Chars | Spoken (est.) | Covers |
|---|---|---|---|---|
| **L1-C (recommended)** | "Move in toward the tips, and that shared stretch fades into the background." | 75 | 3.44 s (103 f) | the slide and the dashing |
| L1-B | "Near the tips, that long shared stretch looks the same for every boat." | 70 | 3.21 s (96 f) | the slide and the dashing |

**Why C:** it narrates only what the viewer sees (moving in, with the shared part fading to dashes), so it shows rather than explains. It follows "From the side, most of each arrow runs together." and doesn't pre-empt B054 ("From here, they point almost the same way."). B states the meaning outright ("the same for every boat"), which is closer to over-explaining and overlaps B054.

**With C, the slide window** (end of "distant origin." to "bend") is 26 + 103 + 26 + 3 = **158 f (5.3 s)**, which covers the ~5.0 s need. With B it is 151 f (5.0 s).

The passage then reads: "There are two ways to draw these arrows. As straight lines from the distant origin. *Move in toward the tips, and that shared stretch fades into the background.* Or bend them at the local origin. Their fourth coordinate is identical…" The added line stays on the straight-line way, so "Or" still contrasts the two ways.

### Line L2 (fallback only, not recommended): insert after "Or bend them at the local origin."

Use L2 only if the GG3 proof review finds the landing unreadable under "Their fourth coordinate is identical."

| Option | Wording | Chars | Spoken (est.) |
|---|---|---|---|
| L2-A (pick if needed) | "Now the shared part hides behind the bend." | 42 | 1.93 s (58 f) |
| L2-B | "From here, the shared part sits behind the curve." | 49 | 2.25 s (67 f) |

**Recommendation: no L2.** The existing sentence already says what the landing shows.

## 3. Lengths and music

| | L1-C (recommended) | L1-B |
|---|---|---|
| G1 change: 26 + line + 26 − 54 f | +101 f | +94 f |
| G2–G6 | +46 f | +46 f |
| **Unit 5 total** | **+147 f (+4.90 s): 3,095 → 3,242 f (1:48.1)** | +140 f: 3,235 f (1:47.8) |
| Unit 6 music end (was 240.739 s) | **245.64 s, margin 4.36 s to the 250 s target** | 245.41 s, margin 4.59 s |
| If L2-A is also used | +207 f, Unit 6 music ends 247.64 s, margin 2.36 s | |

Music stays one continuous run per unit, changed by volume only. Unit 5 simply plays longer, and Unit 6's in-point moves by the same amount to stay seamless.

Compared with the superseded plan (+235 f, margin 1.43 s): Unit 5 is 88 frames shorter and the margin is three times larger.

## Builder notes

- **Picture method:** the G1 span holds new camera keys (slide plus dashing), so it needs no hold. G5 falls on a still picture, so a hold is fine there. G2 (mid-landing), G3 (light sweep) and G6 (mid-slide) need a smooth time-warp, never a hold-insert. G4 straddles the unbend start (f1857): insert at f1855 or warp.
- **Words stay bit-identical**; only room tone is added at G2–G6. L1 is a new voice clip.
- The existing `unit5-ravi-v2/work/audio/u5-v7-voice.wav` (111.0 s) was built on the superseded five-pause plan. Do not use it; rebuild after L1 is approved and generated (job J03).
- **Until Hadi approves L1**, GG3 and the proof clip can be built with a room-tone placeholder of L1's length (103 f). Mark it placeholder; it never ships.

## 4. fal cost (after Hadi approves the wording)

Chatterbox bills $0.025 per request (1,000-character minimum, so one short line = one unit).

- **L1, 3 takes: 3 requests = $0.075.**
- Better practice per Hadi's fal direction (lines combined, forced alignment, then split): generate L1 *with its neighbours* in one request ("As straight lines from the distant origin. Move in toward the tips… Or bend them at the local origin.", 192 chars, still 1 unit), then keep only L1, or the whole group if it flows better. **Still $0.025 per take, $0.075 for 3 takes.**
- If L2 is also needed: +$0.075. **Maximum total $0.15.** The last recorded balance was $10.93 (Dec 23).
- Voice reference: the approved `narration-find/fal-urls/0ab4181a_atRNYPzccMU1kyymyQ7XD_approved-unit-one-voice.mp3`, using the settings documented in `narration-find/BATCH-PIPELINE.md`. Score the takes with the calibrated scorecard and listen for an intonation match at both seams.
