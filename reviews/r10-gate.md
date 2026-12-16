# r10 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r10-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** 5 blockers (B1 to B5). Three of them are the same three places that capped round 9 (the Act 3 page hold, the middle-minute city and crane, the closing list); B5 is a measured contrast fail.

Reviewer: an independent agent that did not build this video. Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards as the brief asks.

Method:
- Read every frame of the 1 fps contact sheets (`/home/claude/q4/r10/sheet/s01..s06.png`, 480x270).
- Full frames at every cut (0.2 s before and after) and at the busiest moment of each shot.
- Motion strips (1.25 to 10 fps) at every camera move, swarm/stream move and text change.
- Per-frame difference (192x108 grey), mean brightness, near-white pixel counts, WCAG contrast sampled along the captions, loudness and true peak (ffmpeg ebur128), audio level through the answer pause.
- Compared each motion measure with round 9's own data (`/home/claude/q4/r9-review/diff.npy`).
- Read the camera keys, tint ramp and caption nodes in `units/world.json` and `units/a2.json` to name each fix. Nothing in the worktree was changed.

**The human listen is still pending.** The audio stream is bit-identical to r8 and r9 (audio MD5 0b102368e822440073e7ca840327b864), so it was measured, not heard.

## What r10 fixed, with evidence

- **City flash (r9 B2), fixed.** No switch-on: mean brightness falls 91 → 89 → 77 → 69 from 64 to 67 s while the honey spreads under the crane. The honey caption is never on lit honey windows (contrast 7.1:1 at 64.6 s). `grid_crane.png`.
- **Stepped landing (r9 B2), fixed.** 60.2 to 61.0 s now decays smoothly per frame, 8.9 → 0.3, with no plateaus (`diffsec.txt`, `strips/s_54.0.png`).
- **Stacks late (r9 B2), fixed.** The four stacks are in frame on "factory" (58.0 s, `strips/s_54.0.png`).
- **Act 4 opening (r9 B4), mostly fixed.** The camera now trucks east along the river during the stages (130.6 to 136 s, mean 3.4 per frame, r9 0.12). Each stage's dot glows as it is said; labels leave at the frame edge. "agents doing whole jobs" now has its own tick to its own dot (`full/t134.6.png`).
- **Sky after the last cut (r9 B4), better.** It descends at 0.6 to 1.2 per frame (r9 0.05). The lit city fills the bottom of the frame (`strips/s_128.6.png`).
- **Arc beads (part of r9 B1), fixed.** They are 10 to 16 px, honey, and read as tokens riding the arcs during the boat pause (`grid_boat_orbit.png`).
- **Title-safe on the hands, minds, 2017 and stage captions:** the recheck (`/home/claude/q4/r10/qa/re.md`) reports 0 failures. The sheet agrees: "the strength of our hands" at 69 s starts about 115 px from the left edge.

## Blockers

### B1. Act 3 is still a page with a typed sentence, near-frozen for 7 to 8 s (r9 B1, still open)

**Timecode:** 1:37.5 to 1:47.7 (97.5 to 107.7 s), inside the 77 to 113 s paper sequence.

**What is wrong**
- **The hold is no softer than r9.**
  - Mean frame difference from 97.5 to 104.7 s is 0.15 per frame (r9 0.17); from 99.2 to 107.7 s it is 0.19 (r9 0.23).
  - The planned answer pause (99.16 to 100.38 s) is 1.2 s of that.
- **The round 10 "24 degree orbit" is not visible.**
  - `camera.pos` keys 153 to 155 move the camera 2.4 m sideways around a page about 6 m away.
  - On screen the page shifts 50 px and grows 6% in width (columns 373 to 1481 at 99.4 s; 423 to 1596 at 107.6 s).
  - The page faces the camera the whole time and the room behind it is blurred bokeh, so nothing shows parallax. The viewer sees a still slide (`grid_boat_orbit.png`, `strips/s_96.0.png`).
- **The structure is unchanged:**
  - 36 s of cream pages, one sentence or two per page: the title, the cat line and "Once upon a time", the title again, "I tied my boat/horse…", the translations, then a blank page with "Transformer".
  - The room (lamp, desk, wall) is not seen until 114 s.
  - This is the person's "PowerPoint" note, in the film's longest act.

**Exact fix**
- `units/world.json` `camera.pos` keys 151 to 155 (`@lookback.Before+0.6` → `@horse.post:end`):
  - Replace the sub-metre pushes and the hidden orbit with one slow eased move that pulls back and along the desk.
  - The page should drop under about 45% of frame width, so the lamp, desk and wall (`room17`, `room17_wl`, `room17_wr` plates) are in frame and in parallax while the boat line is answered.
- Alternatively, take the page off its frontal axis, about 30 to 35 degrees, so the orbit reads as a move.
- `units/a3.json` `attA`/`attB`: keep the new beads.
- Let the room's lamp light shift or a mote drift through the room during 101 to 105 s. The pause then has a secondary motion layer that is not on the paper.

### B2. The middle minute still has the film's fastest crane and fast moves under speech (r9 B2, partly fixed)

**Timecode:** 0:57.5 to 1:00.5 and 1:04.6 to 1:08.6

**What is wrong**
- **The crane is faster than in r9.**
  - From key 139 (`@stream.work:end+0.2`) to key 140 (`@minds.something+0.7`, `glide`) the camera travels about 2.3 km and climbs 950 m in about 4.8 s.
  - The frame difference ramps to **14.5 per frame at 65.5 s** (r9 13.3), the fastest frames in the film. It averages 8.8 from 64.5 to 68.6 s.
  - All of it plays under "If machines multiplied the strength of our hands".
  - It breaks the film's own grammar ("no move crosses more than about 0.8 of its depth per second", "moves only between ideas") and SOFT ("nothing faster than the eye can follow").
- **"light a room or run a factory" (57.8 to 59.4 s) plays under a 9.3 to 9.4 per frame move** (peak 11.5), up from r9's 7.5 mean.
- **The stream's core still clips.** At Y ≥ 250 it covers 3.0k (58.3 s), 6.9k (59.5 s), 2.9k (60.5 s), 3.1k (62.0 s) and 4.3k px (64.0 s). That is no better than r9 (2.0k to 5.8k), against SOFT's "highlights roll off below white". It still draws as a jagged, lightning-like bolt from the sky (`full/t62.0.png`).
- **The "hands" caption still arrives about 2.2 s after "hands"** (67.17 s). Its `in` waits for `@minds.something:end+0.2`, about 69.4 s (r9 note 4).

**Exact fix**
- `units/world.json` `camera.pos` key 140:
  - Start the rise on `@stream.work:end` and land no earlier than `@minds.minds:end`, a span of about 6 s rather than 4.8 s.
  - Halve the climb and the travel, for example to 500 m up and 1.2 km out, enough to frame the cold district and the honey district side by side.
  - Use `sine`, not `glide`, so the peak stays under about 6 per frame.
- Keys 21 to 138 (the lift out of the street, `@lang:end+0.517` onward): stretch the move so it rises in the gap after "energy" (56.0 to 57.0 s) and holds while "light a room or run a factory" is said.
- `populations` amber stream `gain`: cap it so its core stays under Y 235.
- `units/a2.json` `s17-phys` `in.at`: set it to `@minds.hands` once the crane is slower.

### B3. The street city still reads as dated, flat CG boxes (r9 B3, partly fixed)

**Timecode:** 0:57 to 1:16 (57 to 76 s) and 2:08 to 2:21 (128 to 141 s)

**What is wrong**
- **No readable surface at viewing size.**
  - At full size (`crop_62.0_facade.png`), the buildings are flat lavender boxes with a dense grid of identical lit rectangles.
  - The round 10 stone and glass difference, the courses, the mullions and the brick stacks cannot be read at 1920 px, let alone at 480 px.
  - The roofs are flat untextured slabs.
- **The avenue's single median row now reads as one white rail,** with two bright kerb lines converging to the horizon. The lamp pools are too faint to read as light on asphalt (`full/t62.0.png`).
- **The wide aerial (66 to 71 s) is a field of untextured boxes.** The "industrial past" district is a flat pale-cyan slab grid with three thin stick stacks (`grid_crane.png`, 67.5 s).
- **The 2017 street (74.8 to 76 s, 128.8 s) is a flat grey wall over a near-black flat ground.**
- **The Act 4 aerial (130 to 141 s) is a grey grid of identical roofs.**
- Next to the photographic shop windows and the Blender room, this minute still looks like an early-2000s procedural city: the person's "feels dated" and "sharp".

**Exact fix** (`units/world.json`)
- Facade and wall material (`wall_why` area):
  - A plate texture per era, at a scale that reads at 1080p: stone blocks and cornices west, glass bands east.
  - Vary window size and lit share per building, with about 40% of windows lit, not 70%.
  - Add roof furniture (parapets, plant rooms, water towers) so the roofs are not slabs.
- Avenue median: dim the median and kerb lamps to the side streets' level and widen the pools until they read as light on road.
- Old district: give it brick or dark stone, not a flat cyan tint. The colour can stay as the window light only.
- `ground`: a visible texture at 50 to 1,000 m, so the Act 4 aerial and the 2017 street are not flat fills.

### B4. The close still ends on a still three-line list, then an unconnected cut (r9 B4, narrowed)

**Timecode:** 2:16.6 to 2:21.6 (136.6 to 141.6 s)

**What is wrong**
- The truck along the river now carries the stages (fixed). Then, during "Along the way, we'll learn how it works, how to use it well, and how to live alongside it", the frame settles to 0.2 to 0.45 per frame (137 to 141.4 s).
  - Three serif phrases fade in around a horizontal line on a flat grey aerial.
  - That is the gate's "static after a fade" smell, and it reads as three bullets on a slide (`full/t139.0.png`).
- **The cut at 141.6 s is still not matched.**
  - It goes from a top-down aerial with a horizontal line to a horizon shot with a single mote.
  - Brightness rises +15% (65.3 → 75.2) in one frame, with a frame difference of 16.0.
  - The mote in the sky is not the head of the river in the shot before (`grid_cuts.png`, bottom row).

**Exact fix**
- `units/world.json` `camera.pos` keys 167 and 168 (`@along.how-0.2` → `@along:end`): keep a slow eased drift or rise through the whole line, so the river and the city move under the three phrases.
- `units/a4.json` `al1` to `al3`: tie each phrase to something on the river (a mote leaving the river's head for each), not to free positions around it.
- Key 169 (`@along:end+0.3`, `hold`): end the river shot on the river's bright head moving up out of frame, and open the sky shot with that same mote entering from the bottom. The single mote is then the shared element. Match the brightness within 10%.

### B5. "electricity · one current" fails contrast over the pink sky (new; measured)

**Timecode:** 1:01.4 to 1:04.9 (61.4 to 64.9 s)

**What is wrong**
- The cold-blue caption (text about rgb 185,201,234) sits on a sky that warms toward the right.
- Measured WCAG contrast along the line at 62.0 s:

  | Part of the caption | Contrast |
  |---|---|
  | "elec" | 5.0:1 |
  | "tricity" | 4.0 to 4.6:1 |
  | "one" | 3.7:1 |
  | "current" | 3.0 to 3.3:1 |

  It is the same at 64.6 s. The limit is 4.5:1 (`crop_62.0_captions.png`).
- The text check reported 0 failures, so its contrast sampling does not catch a background gradient under one caption.

**Exact fix:** in `units/a2.json` `s15-e` (tier `cold`), do one of these:
- Move both captions down onto the darker band of the sky (or left, over the buildings).
- Give the cold tier the same soft dark backing that the Act 4 labels have.
- Lighten the cold colour toward rgb 215,226,245 for this line.

Then add a per-glyph background sample to `tools/qa/text_check.py` so gradients are caught.

## Notes (not blockers alone; each costs score)

1. **Pull-back at 12.8 to 14.4 s:** 10.9 mean, peak 13.8 per frame, a full-frame field of motes rushing under "And that is just Google, by its own count" (r8 note 4, r9 note 2; open; `strips/s_12.6.png`).
2. **Paper flare at 76.1 to 76.9 s:**
   - Up to 380k px at Y ≥ 240 (r9 355k).
   - Mean brightness doubles (58 → 116) in about 1 s.
   - The title is faint until 77.0 s (r9 note 5, open; `strips/s_71.2.png`).
3. **Month-cube band (30.5 to 35.5 s):** still white horizontal streaks that run past the cube's left edge, 7.7k to 11.7k px at Y ≥ 235. Reads as a scanner line (r9 note 1, open; `crop_33.0_cube.png`).
4. **"3.2 quadrillion" exit (7.7 to 8.6 s):** the type still warps into a wave as it flies off the top (r9 note 3, open; `strips/s_4.0.png`).
5. **The opening ball** at 7.0 s has 7.3k px at Y ≥ 250 (r9 4.9k, sampled the same way). Not softer.
6. **Unexplained honey dotted line** crossing the avenue diagonally (58 to 66 s). It is neither a flock nor a stream lane in the grammar (r9 reconciliation item 2, open; `full/t62.0.png`).
7. **Opening 0 to 4.2 s:** one mote on a near-still sky (0.10 per frame). Intended, but long (r9 note 7).
8. **Act 2 facade** around the four windows (40 to 54 s) and the 2017 street face (74.8 to 76 s) are flat panels (r9 note 8).
9. **Narration rate (listen pending):** the same take as r9. The token line runs at 4.29 w/s, Google at 4.20 and "Along the way" at 3.97, against SOFT's 2.5 to 2.8.
10. **Digital silence** at 99.3 to 100.15 s: the whole mix is at true zero during the answer pause. It is designed (SOFT: the score's stop falls in the pause) but must be judged by ear. A hard drop to digital zero can read as a dropout; a −60 dB room tone or the reverb tail of the last chord would keep it soft.
11. **Phone width:** "May 2024", "≈ 300 trillion tokens (an estimate)", "two stacks of six layers…" and the end card's "Next · Chapter 0…" are about 6 px tall at 390 px (r9 note 11, open; `phone/phone_sheet.png`).
12. **End card wording:** the spoken and on-screen question is "How could a computer turn a word into numbers, and still keep its meaning?" and the line under it reads "Next · Chapter 0: How would you turn a word into numbers?" The second is Section Zero's real title, so it is correct, but two near-identical questions on one card read as a repeat.
13. **"Much of it is the same text, passing through again and again."** It is stated as fact with no figure. `plan/facts.md` supports that repeats are common (Gemini context caching docs) but says Google publishes no share. It is hedged by "much", which is acceptable, but it is the one line a sceptical viewer could challenge.

## Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS | −14 | PASS |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Voice − music per line (mix report) | median 26.9 to 30.8 dB; lowest single frames: howmuch 12.7, power 11.4 | ≥ 20 | PASS (music quiet; unchanged) |
| Voice − effects | no effects | ≥ 20 | PASS |
| Noise bed | none; digital silence at 99.3 to 100.15 s (designed) | none | PASS (note 10) |
| Audio changed since r9 | no (same audio MD5 as r8 and r9) | — | info |
| Text size tiers / title-safe | text check plus recheck: 0 failures | tier minimums, 90% safe | PASS |
| Contrast | "electricity · one current" 3.0 to 5.0:1 along the line (61.4 to 64.9 s); "tokens · one stream" 7.1:1 | 4.5:1 | **FAIL** (B5) |
| Strokes | arcs 4 to 10 px; series line 4 to 6 px; tick lines about 2 px | ≥ 2 | PASS |
| Fastest camera during speech | 14.5 per frame at 65.5 s; 13.8 at 13.5 s; 9.3 to 11.5 at 58 to 60 s | soft, under about 6 to 8 | **FAIL** (B2, note 1) |
| Unintended near-freeze | 97.5 to 107.7 s at 0.15 to 0.19 (1.2 s planned); 137 to 141.4 s at 0.2 to 0.45 | intended holds only | **FAIL** (B1, B4) |
| Intended holds | 0 to 4.2 s opening mote; 146.3 to 155.5 s end card (0.15) | listed | info |
| Flash | none at 63 to 65 s (fixed); paper flare 76.1 to 76.9 s, brightness ×2 in 1 s | no hard pop | marginal (note 2) |
| Near-white (Y ≥ 250) | stream 2.9k to 6.9k px (58 to 65 s); ball 7.3k (7.0 s); ChatGPT window 3.0k (121 s) | roll off below white | **FAIL** (B2, note 5) |
| Cuts (brightness, match) | 39.73 s +4%, matched on streams; 71.63 s −7%, matched on the stream; 129.03 s +3%, window trail into the river; 141.6 s +15%, not matched | ≤ 10% and shared | partly (B4) |
| Single-frame pops | none besides the four cuts | none | PASS |
| Black gaps | none | ≤ 0.5 s | PASS |
| Duration | 155.5 s; cues unchanged from r8 | — | info |

## Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook | 0 to 8.6 s | mostly empty frame 0 to 4.2 s (note 7); number warps on exit (note 4); clipped ball (note 5) |
| Token tiles | 9.5 to 12.8 s | none |
| Month swarm, Google, May 2024, 300× | 12.8 to 20 s | arbitrary fast pull-back 12.8 to 14.4 s (note 1) |
| People's text | 20 to 28 s | none |
| Cube and band | 28 to 36 s | streaky near-white band (note 3) |
| Drain | 36 to 39.7 s | none |
| Four windows | 39.7 to 54 s | flat facade (note 8) |
| Lift-out, electricity | 54 to 61 s | fast move under speech; box city; rail; clipped bolt (B2, B3) |
| One stream | 61 to 64.6 s | camera holds (good); caption contrast (B5); box city (B3) |
| Crane to hands and minds | 64.6 to 71.6 s | fastest move in the film under speech; flat-box aerial; late hands caption (B2, B3) |
| Year count into 2017 | 71.6 to 77 s | flat walls and ground (B3); paper flare (note 2) |
| 2017 room, pages | 77 to 113 s | one sentence per page; room unseen; static after a fade 97.5 to 107.7 s (B1) |
| Transformer, ChatGPT, pull-out | 113 to 129 s | blank page with one word at 113 to 116 s (minor); otherwise the film's best continuous passage |
| Series stages | 129 to 136.6 s | flat grey aerial (B3); otherwise fixed: truck plus glowing dots |
| Three lines | 136.6 to 141.6 s | static after a fade; reads as a list (B4) |
| Sky, question, end card | 141.6 to 155.5 s | unconnected +15% cut (B4); then good: descending sky, word-by-word question, clean end card |

## Round 9 blockers and notes, checked against this render

| r9 item | r10 status | Evidence |
|---|---|---|
| B1 Act 3 slideshow, 7 s freeze | **still open**. Beads fixed. The orbit is not visible; the hold is 0.15 per frame (r9 0.17); the room is unseen | → B1; `grid_boat_orbit.png`, `strips/s_96.0.png` |
| B2 flash, crane, rushed factory, steps, clipping | **partly fixed**. Flash, steps and stack timing fixed. The crane is faster (14.5); 58 to 60 s is faster (9.4 mean); the core still clips | → B2; `grid_crane.png`, `strips/s_61.0.png` |
| B3 box city, rails, flat stacks | **partly fixed** in data, not on screen. Material changes are invisible at 1080p; the median reads as one rail | → B3; `crop_62.0_facade.png`, `crop_62.0_avenue.png` |
| B4 frozen list, empty sky, unconnected cut | **mostly fixed** for the stages and the sky; still open for the "along" list (4.8 s) and the 141.6 s cut | → B4; `strips/s_128.6.png`, `full/t139.0.png` |
| Note 1 band streaks | open | note 3 |
| Note 2 fast pull-back 13.5 s | open (13.8) | note 1 |
| Note 3 number exit warp | open | note 4 |
| Note 4 hands caption late | open (about 2.2 s) | B2 |
| Note 5 paper flare | open (380k px) | note 2 |
| Note 6 tower motes touch label | marginal, unchanged | `grid_act3end.png` (118.3 s) |
| Note 7 empty opening | open (intended) | note 7 |
| Note 8 Act 2 facade flat | open | note 8 |
| Note 9 narration rate | open, listen pending | note 9 |
| Note 10 music level | answered in r9 (left as is) | mix report |
| Note 11 phone labels | open | note 11 |
| Note 12 "2022" busy | improved: it sits on the sky above the stacks (74.4 s) | `strips/s_71.2.png` |

## Reconciliation with the person's notes

| Note | Status | Evidence |
|---|---|---|
| 1a. Soft, not sharp (look) | **open**. Softer than r9: no flash, smooth landing, slow Act 4 truck, a moving final sky. Still sharp: the 14.5 per frame crane (65.5 s), 9 to 11 per frame moves under speech (58 to 60 s, 12.8 to 14.4 s), the clipped lightning-like bolt, the white rail, the flat box city, the white band streaks, the 76 s flare | B2, B3, notes 1 to 3 |
| 1b. Softer transcript, arc fact → connection → meaning → beginning → invitation | **resolved** (unchanged since r8). Second person, hedged, questions; ends on Section Zero's question and "Next · Chapter 0" | `grid_act3end.png` (152 s) |
| 2. No randomness; a swarm stays a swarm, a stream stays a stream | **mostly resolved**. The month is a flock; people's text rises as a flock; tokens at work run in lanes; the river runs west to east; time is left to right. Open: the diagonal honey dotted line (note 6); the stream drawn as a wandering bolt; the band's streaks | notes 3 and 6, `full/t62.0.png` |
| 3a. Story and scene structure | **mostly resolved**. Four acts in four places, each with its own idea. Act 3 is still told page by page | B1 |
| 3b. Visual grammar and planned choreography | **partly resolved**. The grammar is written (`video.json` `grammar`) and mostly followed. The film breaks its own camera rule ("about 0.8 of its depth per second", "moves only between ideas") at 58 to 60 s and 64.6 to 68.6 s | B2 |
| 3c. Crude, predictable token motion with hard regions | **mostly resolved**. The swarms are good. The bolt and the band are the two crude ones | B2, note 3 |
| 3d. Screenshot self-review | **done, still misses things**. The text QA passed a 3.0:1 caption. The claimed Act 3 orbit and city materials were not checked on screen at viewing size | B1, B3, B5 |
| 3e. Unnatural narration pacing | **mostly resolved (listen pending)**. One take, no time-stretch, pauses resized only in silence; several lines are brisk | note 9 |
| 3f. Feels dated | **open** | B3 |
| 4a. Style, personality, depth | **partly resolved**. The windows, the 2017 room and the ending have personality; the city does not | B3 |
| 4b. Research-backed; nothing objectively incorrect | **resolved for facts** (see below). Objectively wrong in the render: the B5 contrast fail and the clipped highlights SOFT forbids | B2, B5 |
| 4c. Not PowerPoint | **open (narrower)**. The Act 3 page hold and the "along" list | B1, B4 |

### Fact check

Checked against `plan/facts.md` and the sources it names, without browsing.

All agree with what is on screen and in the narration:
- **The month:** 3.2 quadrillion tokens a month (Google I/O, May 2026), "by its own count".
- **Growth:** 9.7 trillion in May 2024, which gives about 330×, so "more than 300×" holds.
- **Public text:** about 300 trillion tokens of usable public human text (Epoch AI), shown as an estimate. 10.7× gives "more than 10×".
- **Tokenizer example:** "hamburger" → ham/bur/ger, labelled as OpenAI's example.
- **Window jobs:** 384,400 km to the Moon "on average"; the Spanish sentence; the lease labelled as an illustration.
- **The 2017 paper:**
  - "Attention Is All You Need" (arXiv 1706.03762), by a team at Google.
  - 28.4 BLEU English to German (a new record) and 41.8 BLEU English to French (a new single-model record).
  - The German and French translations of the cat sentence.
  - Two stacks of N = 6 layers; both towers show six rows at 118 s.
- **ChatGPT:** GPT = Generative Pre-trained Transformer.
- **Illustrations:** the attention arcs are labelled as an illustration.
- **End card:** "Chapter 0: How would you turn a word into numbers?" matches Section Zero's title in `plan/CONTEXT.md`.

Not independently confirmable here: the 3.2 quadrillion figure itself. It is consistent with Google's earlier published figures (9.7T in 2024, 480T in 2025). See note 13 on the "same text" line.

## Craft scores (0 to 5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 3 | Act 3 pages (one sentence per page, room unseen) and the "along" list. Acts 1 and 2 and the Act 4 stages have one clear idea per beat |
| Motion craft | 3 | 64.6 to 68.6 s crane (14.5 per frame, worse than r9) and the 97.5 to 107.7 s hold. Good: the flocks, the smooth landing, the T in ChatGPT, the Act 4 truck, the final descent |
| Visual assets and depth | **2** | 57 to 76 s and 129 to 141 s: untextured boxes, grid windows, a white median rail, a flat ground, a cyan slab district. Good: the shop windows, the 2017 room and paper, the towers |
| Legibility | 3 | "electricity · one current" at 3.0:1 (B5); tiny Plex labels at phone width |
| Transitions | 3 | 141.6 s (+15%, not matched). 39.73, 71.63 and 129.03 s are matched |
| Audio | 3 | levels textbook, no effects or bed, but unchanged since r8; brisk lines; music likely too quiet to feel; digital silence at 99.3 s; listen pending |

One category is at 2, which blocks delivery by the gate's own rule.

## Estimated score from the person: about 55/100 (likely range 50 to 60)

That is up from about 53 for r9.

**What they will notice and like:**
- No more city flash.
- The stages carried along the river with glowing years.
- A final sky that moves into the question.
- Beads that visibly ride the attention arcs.
- The first 40 s, the four windows, the Transformer and ChatGPT passage and the ending question still hold together as one film.

**What will keep it in the 50s:**
- **The middle minute** is unchanged where they look first. The city is still flat CG boxes, and the camera rushes harder than before under "the strength of our hands": "sharp", "dated".
- **Act 3** is still a lit page holding one typed sentence for most of 10 s. The round 10 orbit cannot be seen: "PowerPoint".
- **The close** still ends on three phrases around a line before a jump cut.

Each of these is a re-direction of a shot or a material pass, not a parameter nudge.

## Evidence paths (all under /home/claude/q4/r10-review/)

- Contact sheets, 1 fps at 480x270: `/home/claude/q4/r10/sheet/s01.png` … `s06.png` (30 s each).
- Full frames: `full/t*.png`, covering:
  - 7.0, 25.5, 33.0
  - 39.53/39.93, 60.5, 62.0, 64.6, 66.0, 67.5, 69.8, 71.43/71.83, 74.5, 76.6, 77.0
  - 98.0, 99.4, 103.0, 104.5, 107.6
  - 115.0, 118.3, 124.5, 128.83/129.23, 130.6, 134.6, 139.0, 141.4/141.8, 152.0
- Grids:
  - `grid_cuts.png` (all four cuts, before and after)
  - `grid_crane.png` (64.6, 66.0, 67.5, 69.8 s)
  - `grid_boat_orbit.png` (99.4, 103.0, 107.6 s)
  - `grid_boat_98_104.5.png`
  - `grid_act3end.png` (115.0, 118.3, 124.5, 152.0 s)
- Crops:
  - `crop_62.0_captions.png` (B5)
  - `crop_62.0_facade.png`, `crop_62.0_avenue.png` (B3)
  - `crop_33.0_cube.png` (note 3)
  - `crop_141.4_lineend.png`
- Motion strips (start time in the name, timestamps on the tiles):
  - `strips/s_4.0.png` (hook, 3 fps)
  - `strips/s_12.6.png` (pull-back, 10 fps)
  - `strips/s_54.0.png` (lift-out, 2 fps)
  - `strips/s_61.0.png` (hold and crane, 2.5 fps)
  - `strips/s_71.2.png` (year count, 2.5 fps)
  - `strips/s_96.0.png` (boat hold, 1.25 fps)
  - `strips/s_128.6.png` (Act 4, 1.25 fps)
- Phone width (390 px): `phone/phone_sheet.png`.
- Data:
  - Per-frame difference `diff.npy`; per second `diffsec.txt`.
  - Mean brightness `mean.npy`; near-white counts `w250.npy`, `w235.npy`.
  - Loudness `ebur.txt`; mix report `/home/claude/q4/render/r10-review.mix.report.json`.
  - Word timings `words.txt` (copied from r9; cues unchanged).
- Strip script: `bin/strip.sh`.
