# r9 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r9-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** There are 4 blockers (B1 to B4).

Reviewer: an independent agent that did not build this video. Skills followed: video-review-gate, motion-graphics-explainer, explainer-audio-mix.

Method:
- Read every frame of a 1 fps contact sheet at 480x270.
- Looked at full frames at each cut (0.2 s before and after) and at the busiest moment of each shot.
- Read 2.5 to 10 fps strips at every camera move, swarm or stream move, page turn and text change.
- Checked a phone-width sheet (390 px).
- Measured per-frame difference (192x108 grey), mean brightness, near-white pixels (Y ≥ 250 and Y ≥ 235, the same metric as r8), WCAG contrast at the labels, loudness and true peak.
- Read the camera keys and nodes in `units/world.json` to name the fixes.

**The human listen is still pending.** The audio stream is bit-identical to r8 (same MD5), so I could measure it but not hear it.

## What r9 fixed, with evidence

- **r8 B5, fixed.** "Generative Pre-trained / Transformer" now sits on the wall below the window, clear of the tower motes (`crop_124.5.png`).
- **ChatGPT timing (r8 note 8), fixed.** The T is written first, on "T" (122.05 s), and "ChatGPT" forms around it on its word (122.41 s) (`strips/s_121.6.png`).
- **Month cube colour (r8 B4), mostly fixed.**
  - The cube stays honey; the copper tint is gone.
  - The cream cube flows into a band at its base. The band climbs in ten eased pulses: 30.67, 31.17, 31.63, 32.13, 32.60, 33.10, 33.57, 34.07, 34.53 and 35.03 s, measured as peaks in the frame difference.
  - The band then re-forms the cream cube beside the month (35.5 to 36.5 s).
  - `plan/facts.md` now describes the band.
  - Evidence: `strips/s_29.6.png`, `strips/s_35.0.png`.
- **Cream motes (r8 note 1), fixed.** They rise out of the windows as one slowly turning cloud and gather straight into a cube. There is no X funnel and no hollow sphere (`strips/s_20.5.png`).
- **Cut into Act 2 (r8 note 7), fixed.** Brightness changes +8% (r8: +12%). Falling streams are on both sides of the cut (`grid_cuts.png`).
- **Camera hold for the electricity captions (part of r8 B2), fixed.**
  - The camera lands at 61.0 s.
  - From 61.0 to 63.5 s the frame difference is 0.4 to 0.5 per frame, while "electricity · one current / tokens · one stream" is read.
  - Evidence: `strips/s_59.6.png`.
- **Opening ball (r8 note 2), improved.** 4,898 px at Y ≥ 250 at 7.0 s (r8: 12,308).
- **The stream's clipping (part of r8 B2), reduced.**

  | Time | r9, px at Y ≥ 250 | r8, px at Y ≥ 250 |
  |---|---|---|
  | 58.3 s | 1,959 | 6,239 |
  | 59.5 s | 5,806 | 10,089 |
  | 60.5 s | 2,502 | 4,407 |

- **Act 3 page structure (part of r8 B1), better.**
  - Page 1 gathers the cat line and "Once upon a time" (81 to 96 s).
  - The title page covers it for the team (88 to 91 s).
  - The page turns at "Try it" (97.2 s, blank for about 0.4 s).
  - Beads travel the arcs during the answer pause.
- **Near windows (part of r8 B3), better.** They have soft edges and lamp-lit rooms (74.5 s). Ground haze is present. Four power-station stacks stand in the old district.

## Blockers

### B1. Act 3 is still a paper slideshow with a 7 s near-freeze (r8 B1, partly fixed)

**Timecode:** 1:17 to 1:54 (77 to 114 s). Worst part: 97.5 to 104.7 s.

**What is wrong**
- **Near-freeze from 97.5 to 104.7 s (7.2 s):** the mean frame difference is 0.17 per frame (r8: 0.13). The frame shows one typed line, "I tied my boat at the ___", on a cream page.
  - The arcs and beads are a strip of about 200x40 px out of 1920x1080. Nothing else moves.
  - The planned answer pause (99.16 to 100.38 s) is only 1.2 s of those 7.2 s.
- **The structure is still a sentence or two per page, five pages in 37 s:** the title, page 1, the title again, "I tied my boat/horse…", the translations, then "Transformer". Each page is a typed caption on a lit sheet, which is the person's "PowerPoint".
- **The room is still not seen from 80 to 113 s:** only bokeh and a dark window frame behind the paper.
  - The camera keys for this stretch (`units/world.json` `camera.pos` keys 57 to 70) each move the camera less than 1 m, from 22.5 to 24 m from the paper.
  - The lamp and desk appear only at 114 to 118 s.

**Evidence:** `sheet/sheet4.png`, `sheet/sheet5.png`, `strips/s_96.2.png`, `strips/s_98.0.png`, `diffsec.txt` (seconds 98 to 104)

**Exact fix:**
- In `units/world.json` `camera.pos` keys 64 to 68 (`@lookback.Before+0.6` to `@horse.post:end`), replace the 0.25 m pushes with one slow eased move along the desk, so the lamp, desk and wall are in frame while the boat line is answered.
- In `units/a3.json` nodes `attA` and `attB`, make the arcs carry visible honey motes from "boat" into the blank, at a size readable at 480 px (motes at least 12 px), so the pause has a primary motion.
- Let the paper fill less than 50% of the frame for at least one beat, so the room is the scene and not a backdrop.

### B2. The electricity minute is still rushed and sharp, now with a whole-city flash (r8 B2, partly fixed)

**Timecode:** 0:57 to 1:08 (57 to 68.3 s)

**What is wrong**
- **Flash on "many kinds of work":**
  - The whole city's windows switch to honey in about 0.5 s. Mean frame brightness goes from 87 to 128 (+48%) between 63.6 and 64.1 s (`strips/s_63.4.png`, `full/t63.5.png` against `full/t64.2.png`).
  - The node says "a soft disc that grows, so it reads as spreading, not as a box switching on". The render does the opposite: it is a switch-on.
  - Pixels at Y ≥ 235 rise from 17.9k to 30.9k.
- **The flash puts the label on top of honey:**
  - "tokens · one stream" (honey) is still on screen over the newly lit honey windows from 64.0 to 64.8 s.
  - Its contrast is 3.1:1 against the local median and 1.1:1 against the lit windows, under the 4.5:1 minimum (`crop_64.2_labels.png`).
- **The exit crane is the joint-fastest move in the film:**
  - It runs from `camera.pos` key 52 (`@stream.work:end+0.2`, 100 m up) to key 53 (`@minds.something+0.7`, 1,500 m up, 2.4 km away).
  - The frame difference ramps to 13.3 per frame at 65.6 s and holds about 8 to 68.3 s, all during "If machines multiplied the strength of our hands" (`diffsec.txt` 65 to 68).
  - r8 asked for moves in the gaps only, with a peak under about 5. The fast move has moved from the captions to the next sentence.
- **"light a room or run a factory" (57.8 to 60.5 s) still plays under a moving camera:** mean 7.5, peak 9.6 per frame.
  - The four stacks come into view only at about 59.4 s, after "factory" (58.91 s). They are thin, flat, untextured prisms near the horizon (`grid_power.png`).
- **The landing at 60.2 to 61.0 s decelerates in steps:** frame differences of 5.7, then 4.1 for 7 frames, 2.0 for 7 frames, then 0.6. That is the baked "linear" keys 21 to 51, sampled every 0.25 s, so the ease shows as a staircase.
- **The stream's core still clips:** 2.0k to 5.8k px at Y ≥ 250 from 58 to 65 s, against SOFT's "highlights roll off below white".

**Exact fix:**
- `units/world.json` `city.tint.gain`: replace the ramp `["@stream.many", 0] → ["@stream.many+0.6", 1, "inout"]` with a spread of at least 2.5 s that starts after the captions fade, for example from `@stream.work:end` to `@minds.multiplied:end`. Let the disc radius grow visibly over that time.
- `camera.pos` key 53: start the rise at `@stream.work:end` (64.44 s), end it no earlier than `@minds.hands:end+0.5`, and lower the climb or the travel, so the peak is under about 6 per frame. Give the move a sine ease in and out.
- `camera.pos` keys 41 to 51: resample the landing with a continuous sine ease, not linear 0.25 s segments.
- Bring the stacks into frame on "run a factory" (58.63 s), not after it.
- Cap the amber stream's gain (`populations` amber `gain`, near line 2775) so its core stays under 235.

### B3. The street city still reads as dated flat CG boxes (r8 B3, partly fixed)

**Timecode:** 0:55 to 1:16 (55 to 76 s) and 2:07 to 2:11 (127 to 131 s)

**What is wrong**
- **No facade texture:** at full size the west buildings at 60.5 s are flat lavender walls with a uniform grid of square windows (`crop_60.5_facade.png`). The promised stone (west) and glass (east) facades cannot be told apart at viewing size anywhere from 58 to 66 s.
- **The avenue still reads as white rails:** two dense rows of white dots, plus kerb lines, converge to the vanishing point, with white dots scattered over a flat dark ground plane (`crop_60.5_avenue.png`, `grid_city.png` 72.5 s).
- **The stacks are flat grey prisms.** At 74.5 s they stand directly behind "2022" (`crop_74.5.png`).

Against the dusk sky, the paper room and the photographic window props, this minute still reads as a low-poly render: the person's "sharp" and "feels dated". The near windows at 74.5 s show what the whole city should look like.

**Exact fix** (`units/world.json`):
- In the `facades` and wall material (`wall_why` near line 2700), apply a plate texture with tone variation per building, and vary window size and inset per era.
- In the `avenue` node (`size_why`, `avenueStep_why` near line 2506), lower the avenue rows to the side streets' brightness and blur them into a glow band, or remove the middle rows.
- Give the ground plane a surface (asphalt, plate) so it is not a flat dark void.
- Give the power-station stacks a material and a little haze, so they read as brick or concrete chimneys.

### B4. Act 4 is a frozen list on a still aerial, then 4.7 s of near-empty sky (r8 note 5 and note 9, raised to a blocker)

**Timecode:** 2:12 to 2:26 (132.1 to 146.3 s)

**Why it is now a blocker:** it has been open for three rounds and it plainly fails the person's "not PowerPoint" note.

**What is wrong**
- **132.1 to 141.4 s:**
  - The frame difference is 0.07 to 0.29 per frame. `camera.pos` keys 78 and 79 move the camera 30 m in 9 s at 1 km altitude.
  - The stage labels fade in on a static timeline, from "2017" to "today", with tick marks. Then "how it works / how to use it well / how to live alongside it" fade in around the line.
  - This is the gate's "static after a fade" smell and reads as a bullet list (`grid_end.png`, `sheet/sheet6.png`, `sheet/sheet7.png`).
  - "agents doing whole jobs" is stacked over "conversation", so which tick it labels is ambiguous (134 to 137 s).
- **141.6 s:** the cut to the sky is unconnected, with a brightness change of +19%.
- **141.6 to 146.3 s:** one small mote on a near-still sky (0.05 per frame) while "And we'll begin with a question that sounds simple" is said.

**Exact fix:**
- `units/world.json` `camera.pos` keys 78 and 79: a slow eased drift along the river, so each stage's stretch of the river comes into frame as it is named.
- `units/a4.json` nodes `st1` to `st5` and `al1` to `al3`: have honey motes travel the river and light each stage as it is spoken, instead of fading in text on a still line.
- Carry one mote from the river into the sky shot as the shared element for the 141.6 s cut (`camera.pos` key 80, `@along:end+0.3`).
- Start the question's camera move (key 81) on "question" (143.52 s), not at 146 s.

## Notes (not blockers on their own; each costs score)

1. **Month-cube band:** it is drawn as near-white horizontal streaks that run past the cube's left edge (`crop_33.0_cube.png`). It reads more as a scanner line than as layers of text. The ten pulses come about 2 per second and leave no trace, so the count itself cannot be read; the caption carries it.
2. **The pull-back at 13.2 to 13.9 s:** 13.7 per frame, the joint-fastest frames in the film (r8 note 4, open).
3. **"3.2 quadrillion" exit:** the type still warps into a wave as it dissolves and flies off the top (7.7 to 8.5 s). The ball starts to grow at about 8.3 s, so the overlap with the camera is now short (r8 note 3, partly fixed; `strips/s_7.6.png`).
4. **"the strength of our hands" caption:** it appears at about 69.0 s, 1.8 s after "hands" (67.17 s), because it waits for the crane. Words should appear when they are spoken.
5. **Paper flare at 76.6 s:** the lit page passes close to white (355k px at Y ≥ 240) and its title is faint until 77.0 s. It is brief, but it is a flare.
6. **Tower motes:** at 118.3 s they drift across the edge of "two stacks of six layers, as in the 2017 paper" as the camera backs out (`crop_118.3.png`).
7. **Opening:** 0 to 4.2 s is one mote on the sky (0.06 to 0.10 per frame). It is intended, but long (r8 note 9).
8. **Act 2 facade around the four windows** (40 to 54 s) is still flat vector geometry (r8 note 13).
9. **Narration rate (listen pending):** the same take as r8. The token line runs at 4.29 w/s, Google at 4.20, and "Along the way" at 3.97, against SOFT's 2.5 to 2.8 (r8 note 11).
10. **Music:** voice minus music, median per line, is 24.7 to 36.2 dB, above the 20 to 25 dB range, so it may be barely felt. Left as is, with the reason recorded (r8 note 10); listen pending.
11. **Phone width:** the 50 px Plex labels ("split as in OpenAI's own example", "May 2024", "≈ 300 trillion tokens", "an illustration…", "two stacks…", the end card) are tiny on a phone (`phone/phone_sheet.png`; r8 note 12).
12. **"2022" (74.5 s)** sits over lit windows with a stack behind it. Readable, but busy.

## Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS (report −14.06) | −14 | PASS |
| True peak | −1.2 dBTP (report −1.25) | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Voice − music per line | median 24.7 to 36.2 dB; p10 20.1 to 28.4; lowest single frames: howmuch 12.7, power 11.4 | ≥ 20 (music about 22) | PASS; the music is quiet (note 10) |
| Voice − effects | no effects (`effects: []`) | ≥ 20 | PASS |
| Noise bed | none; the audio is identical to r8 (MD5 0b102368…) | none | PASS |
| Must-read text | Lora at about 70 px; titles about 104 px; the number about 132 px | ≥ 63 | PASS |
| Secondary text | Plex at about 50 px | ≥ 48 | PASS (tiny on a phone) |
| Title safe | all text inside 90% | ≥ 54 / 96 px | PASS |
| Contrast | captions 4.9 to 9.7:1 at 70.5 s; "tokens · one stream" 3.1:1 (1.1:1 over lit windows) at 64.0 to 64.8 s | 4.5:1 | **FAIL** (B2) |
| No particle crossing text | the B5 text is clear; a few tower motes touch the "two stacks…" label at 118.3 s | none | marginal (note 6) |
| Strokes | arcs 4 to 10 px; series line 4 to 6 px | ≥ 2 / about 6 | PASS |
| Subject ≥ 50% of width | the paper fills about 55 to 60% of the width in Act 3 (r8: 30 to 45%); one mote only at 0 to 4.2 and 141.6 to 146.3 s | — | PASS in Act 3; bookends are intended |
| Unintended near-freeze | 97.5 to 104.7 s, 0.17 per frame (1.2 s of it planned); 132.1 to 141.4 s, 0.07 to 0.29; 141.6 to 146.3 s, 0.05 | intended only | **FAIL** (B1, B4) |
| Camera holds while text is read | electricity captions held, 0.4 to 0.5 per frame (fixed) | hold | PASS |
| Fastest camera | 13.3 per frame at 65.6 s during speech; 13.7 at 13.5 s | soft, under about 6 to 8 | **FAIL** (B2, note 2) |
| Flash | +48% mean brightness in 0.5 s at 63.6 to 64.1 s | no hard pop | **FAIL** (B2) |
| Near-white | stream 2.0k to 5.8k px at Y ≥ 250 (58 to 65 s); ball 4.9k (7.0 s); cube 0 to 9 | roll off below white | **FAIL**, reduced (B2) |
| Cuts | 39.73 s: +8%, matched on streams; 71.63 s: −7%, matched on the river; 141.6 s: +19%, not connected | ≤ 10% and shared | partly (B4) |
| Black gaps | none | ≤ 0.5 s | PASS |
| Duration | 155.5 s; cues unchanged from r8 | — | info |

## Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook | 0 to 8.5 s | mostly empty frame 0 to 4.2 s (note 7); number warps on exit (note 3) |
| Token tiles | 9.5 to 12.8 s | none |
| Month swarm, Google, May 2024, 300× | 12.8 to 20 s | fast pull-back at 13.2 to 13.9 s (note 2) |
| People's text | 21 to 28 s | none (fixed) |
| Cube and band | 28 to 36 s | streaky near-white band (note 1) |
| Drain | 36 to 39.7 s | none |
| Four windows | 39.7 to 54 s | flat facade (note 8) |
| Pull-back, electricity | 54 to 61 s | rushed camera; factory late and flat; box city; white rails; clipped stream (B2, B3) |
| One stream | 61 to 64.4 s | camera holds (fixed); whole-city flash at 63.7 s; label on honey (B2) |
| Crane to hands and minds | 64.4 to 71.6 s | joint-fastest crane in the film during speech; hands caption late (B2, note 4) |
| Year count into 2017 | 71.6 to 77 s | flat boxes, prism stacks, rails (B3); paper flare at 76.6 s (note 5) |
| 2017 room, paper | 77 to 113 s | a sentence per page; room unseen; 7.2 s near-freeze (B1) |
| Transformer, ChatGPT, pull-out | 113 to 131 s | minor mote/label touch at 118.3 s (note 6); otherwise the film's best continuous move; B5 fixed |
| Series line, three lines | 131 to 141.6 s | static after a fade; reads as a list (B4) |
| Sky, question, end card | 141.6 to 155.5 s | unconnected +19% cut; 4.7 s of near-empty sky (B4); end card clean |

## Round 8 blockers and notes, checked against this render

| r8 item | r9 status | Evidence |
|---|---|---|
| B1 Act 3 slideshow, 7 s freeze | **partly fixed**. Pages now gather (5 pages, not 9); beads on the arcs; paper fills about 55 to 60%. Still a sentence per page, room unseen, 7.2 s at 0.17 per frame | → B1; `strips/s_98.0.png` |
| B2 electricity rushed, no factory, laser stream | **partly fixed**. The captions are held and the stream is dimmer. New: the 0.5 s city flash and the label contrast drop; the crane at 13.3 per frame; the factory is late and flat; the core still clips | → B2; `strips/s_63.4.png`, `grid_power.png` |
| B3 box city, emissive grids, white rails | **partly fixed**. Soft lamp-lit near windows, haze, stacks. Facades are still untextured with grid windows, and the dotted rows still read as rails | → B3; `crop_60.5_facade.png`, `crop_60.5_avenue.png` |
| B4 copper cube, unreadable 10.7 | **mostly fixed**. Honey kept; the cream band climbs in ten pulses and returns to its cube; facts.md matches. The band is streaky and the count leaves no trace | note 1; `strips/s_29.6.png` |
| B5 GPT expansion over the towers | **fixed** | `crop_124.5.png` |
| Note 1 cream funnel | **fixed** | `strips/s_20.5.png` |
| Note 2 clipped ball | **improved** (4.9k px, r8 12.3k) | `full/t7.0.png` |
| Note 3 number exit | **partly fixed** | note 3, `strips/s_7.6.png` |
| Note 4 fastest pull-back | open | note 2 |
| Note 5 Act 4 holds | open, **raised to B4** | → B4 |
| Note 6 cut into the question (+18%) | open (+19%) | → B4 |
| Note 7 cut into Act 2 (+12%) | **fixed** (+8%, matched) | `grid_cuts.png` |
| Note 8 ChatGPT early, 2017 window | **fixed** for timing (T on "T", ChatGPT on its word); the 2017 window still doubles as the ChatGPT window (accepted) | `strips/s_121.6.png` |
| Note 9 empty bookends | open | note 7, B4 |
| Note 10 music level | answered (left as is: lowering it would push the tee line's p10 under 20 dB) | note 10 |
| Note 11 narration rate | open, listen pending | note 9 |
| Note 12 phone labels | open | `phone/phone_sheet.png` |
| Note 13 flat facade, Act 2 | open | note 8 |
| Note 14 "2022" over rooftops | open (busy, readable) | note 12, `crop_74.5.png` |

## Reconciliation with the person's notes

| Note | Status | Evidence |
|---|---|---|
| 1a. Soft, not sharp (look) | **open**. Softer: the cream cloud, honey-only cube, held captions, dimmer stream, lamp-lit near windows, haze. Still sharp: the 0.5 s city flash (63.7 s), the 13.3 per frame crane (65.6 s), clipped stream cores, the box city with white rails, the streaky band | B2, B3, note 1 |
| 1b. Softer transcript, arc fact → connection → meaning → beginning → invitation | **resolved** (unchanged from r8). Second person, hedged claims; ends on Section Zero's question, then "Next · Chapter 0: How would you turn a word into numbers?" (146 to 155.5 s) | `grid_end.png` |
| 2. No randomness; swarm stays swarm, stream stays stream | **mostly resolved**. The cream rises as a swarm; the month is a swarm and then streams when it goes to work; the band has a defined meaning. Still unexplained: the honey dotted line crossing the avenue diagonally at 58 to 65 s, which reads as neither swarm nor river; the stacked "agents" label | `grid_power.png`, B4 |
| 3a. Story and scene structure | **mostly resolved**. Four acts in four places, linked by matched moves; Act 3 is still page by page, and Act 4 is a still list | B1, B4 |
| 3b. Visual grammar and planned choreography | **partly resolved**. Written and mostly followed. Broken: "holds still while words are read" is kept now, but "nothing faster than the eye can follow" is not (65.6 s); the flash breaks "a soft disc that grows" in the node's own `why` | B2 |
| 3c. Crude token motion with hard regions | **resolved** for the swarms; the band is streaky | note 1 |
| 3d. Screenshot self-review | **done, still misses things**. The 64.2 s label contrast and the flash are each visible in one still | `crop_64.2_labels.png` |
| 3e. Unnatural narration pacing | **mostly resolved (listen pending)**. One take, no time-stretch; some brisk lines | note 9 |
| 3f. Feels dated | **open** | B3 |
| 4a. Style, personality, depth | **partly resolved** | B3 |
| 4b. Research-backed; nothing objectively incorrect | **resolved for facts** (see below). Objectively wrong render items: the 64.0 to 64.8 s contrast fail | B2 |
| 4c. Not PowerPoint | **open (better)**. Act 3 pages, the Act 4 list | B1, B4 |

### Fact check

Checked against `plan/facts.md` and the sources it names. I did not browse.

All of these agree:
- **Google's monthly figure:** 3.2 quadrillion tokens a month, by Google's own count. Against 9.7 trillion in May 2024 that is about 330×, so "more than 300× in two years" holds.
- **Public text:** Epoch AI's estimate of about 300 trillion tokens is shown as an estimate. The month is 10.7× that, so "more than 10×" holds.
- **Repetition:** "Much of it is the same text…" is hedged, with no figure.
- **The tokenizer example:** the "hamburger" split is labelled as OpenAI's example.
- **The window jobs:** 384,400 km to the Moon on average (NASA mean); the Spanish sentence is correct.
- **The 2017 paper:** "Attention Is All You Need" (arXiv 1706.03762).
  - All eight authors are listed in order.
  - 28.4 BLEU English-to-German, a new record.
  - 41.8 BLEU English-to-French, a new single-model record.
  - The German and French translations of the cat sentence are correct.
  - Two stacks of N = 6 layers; both towers show six rows.
- **ChatGPT:** GPT = Generative Pre-trained Transformer.
- **Illustrations:** the attention arcs are labelled as an illustration.

The 3.2 quadrillion figure (Google I/O, May 2026) is consistent with Google's earlier published figures (480 trillion at I/O 2025), but I cannot confirm it myself.

## Craft scores (0 to 5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 3 | Act 3 (one idea per page, room unseen) and Act 4 (a list). Acts 1 and 2 have clear ideas per beat |
| Motion craft | 3 | 64.4 to 68.3 s crane (peak 13.3 per frame) and 63.7 s flash; stepped landing at 60.2 to 61.0 s; 7 s freeze at 97.5 s. Good: cream cloud, band pulses, the T in ChatGPT, the 113 to 131 s pull-out |
| Visual assets and depth | **2** | 55 to 76 s: untextured boxes, grid windows, dotted rails, prism stacks. Good: window props, title page, lamp-lit near windows |
| Legibility | 4 | label at 3.1:1 at 64.0 to 64.8 s; tiny 50 px labels on a phone |
| Transitions | 3 | 141.6 s (+19%, unconnected). 39.73 and 71.63 s are now good |
| Audio | 3 | levels and separation textbook; no effects, no bed; music likely too low to feel; brisk lines; listen pending |

One category is at 2, which blocks delivery by the gate's own rule.

## Estimated score from the person: about 53/100 (likely range 48 to 58)

That is up from about 50 for r8.

**They will notice and like:**
- The B5 label fix.
- A cube that stays honey, with the cream stock visibly measured against it.
- The cream rising as a calm cloud.
- The held electricity captions.
- The T in ChatGPT appearing on its word.
- The softer lamp-lit windows.
- The first 40 s, the four windows, the Transformer pull-out and the ending question, which still hold together as one film.

**What will cap the score is the same three places their notes point at:**
- **The middle minute** still looks like a dated box city. It now has a sudden whole-city switch-on and the film's fastest crane, under "the strength of our hands": "sharp", "dated".
- **Act 3** is still typed sentences on a lit page, with a 7 s near-static frame: "PowerPoint".
- **The close** is a frozen timeline and a still list: "PowerPoint".

None of these are fine-tuning; each needs a re-direction of its shot.

## Evidence paths (all under /home/claude/q4/r9-review/)

- Contact sheets, 1 fps at 480x270: `sheet/sheet0.png` … `sheet/sheet7.png` (20 s each; labels are seconds). Single frames: `f1/t000s.png` … `f1/t155s.png`.
- Full frames: `full/t*.png`. Two-by-two grids:

  | Grid | Covers |
  |---|---|
  | `grid_power.png` | 58.3, 59.5, 63.5, 64.2, 65.5, 66.5 s |
  | `grid_city.png` | 60.5, 72.5, 74.5, 129.5 s |
  | `grid_cuts.png` | 39.53/39.93, 71.43/71.83, 76.6/77.0 s |
  | `grid_end.png` | 132.5, 140.0, 141.4, 141.8, 146.5, 152.0 s |

- Crops:
  - `crop_64.2_labels.png` (B2 contrast)
  - `crop_60.5_facade.png`, `crop_60.5_avenue.png` (B3)
  - `crop_33.0_cube.png` (note 1)
  - `crop_124.5.png` (B5 fixed)
  - `crop_118.3.png` (note 6)
  - `crop_74.5.png`, `crop_70.5_captions.png`, `crop_25.5.png`, `crop_11.5.png`
- Motion strips (start time in the name, offsets on the tiles):
  - `strips/s_4.2.png`, `s_7.6.png`, `s_12.4.png`, `s_20.5.png`, `s_29.6.png`, `s_35.0.png`
  - `s_53.8.png`, `s_59.6.png`, `s_63.4.png`
  - `s_96.2.png`, `s_98.0.png`, `s_113.2.png`, `s_121.6.png`
- Phone width (390 px): `phone/phone_sheet.png`.
- Data:
  - Frame difference per frame: `diff.npy`; per second: `diffsec.txt`.
  - Mean brightness: `mean.npy`.
  - Loudness: `ebur.txt`; mix report at `/home/claude/q4/render/r9-review.mix.report.json`.
  - Word timings: `words.txt` (cues unchanged).
