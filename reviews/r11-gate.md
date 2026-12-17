# r11 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r11-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** 5 blockers:
- B1. The middle-minute crane flies past a lit tower: brightness up 67%, a building pops into frame, and it is now the fastest move in the film (64.6 to 71.6 s; regressed).
- B2. The cut at 71.63 s drops brightness 26% and is not matched (regressed).
- B3. The street and aerial city still reads as dated CG boxes (unchanged, waiting on the person's choice).
- B4. Act 3 is still 36 s of one page with one sentence at a time (narrowed).
- B5. The close still ends on three phrases around a line (narrowed).

Calibrated estimate of the person's score: **about 33/100 (likely range 28 to 40).** Round 10 scores about 32 on the same rubric. The uncalibrated round 10 review said 55.

Reviewer: an independent agent that did not build this video. Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards. Nothing in the worktree was changed, nothing was rendered with render.mjs, and every file was written under /home/claude/q4/r11-review/.

## 1. Calibration (done first, on r4)

### Method

- **Contact sheets:** r4-review.mp4 (2:57) at 1 fps, 480x270 (`r4/sheet/s01..s06.png`). Every frame was read.
- **Motion strips at 10 fps:**
  - 13.4 s: the swarm into the cube.
  - 45.4 s: the word ring into the stream.
  - 59.8 s: the screen into the lease.
  - 62.5 s
  - 140.6 s: the Transformer hold.
- **Per-frame measures for both cuts:**
  - frame difference (192x108 grey)
  - mean brightness
  - near-white pixel count at full resolution

  Data: `data/r4/`, `data/r11/`.

### What r4 shows, in the person's terms

| Person's note on r4 | Seen in r4 |
|---|---|
| **No story or scene structure** | Every line brings a new, unrelated prop on a dark navy field over a noise-textured city floor: a caramel cube (0 to 3 s), word tiles, a cube of cubes, a laptop, a lease clipboard, a departure board, an isometric "physical power / cognitive power" diorama, a 2017 building, a lamp-lit desk, a translation card, a shelf "Transformer", a line of stacks, and the caramel cube again. There is no place that carries the film. |
| **Crude, predictable swarms with hard regions** | Dots compress into a hard-edged cube in 1 s (13.9 to 15.1 s, frame difference above 12). The word ring tears into a rectangular slab that slides off as a stream (45.6 to 46.6 s). |
| **Hard transitions** | A screen-to-lease wipe with a 49 per frame jump (60.1 s). A −39% cut (62.83 s). Four whip blurs (101.3, 111.5, 115.9, 131.6 s), each 15 to 25% brightness jumps. 32 jumps over 25 in total. |
| **Feels dated** | Saturated amber on navy, plastic tiles, a dotted noise floor, and IBM Plex labels everywhere. |
| **PowerPoint** | Captions stacked over props ("1 word, 1 token", "likely next words (illustrative)", "line thickness: how much attention"), and a static Transformer for 3 s (139.5 to 142.5 s). |

### The rubric

Six craft categories, each scored 0 to 5 against the person's bar, not against the measured checks:
- 5 is a studio film he would publish next to Section Zero.
- 3 is competent but visibly flawed.
- 1 means the category fails his notes.

| Category | Weight | Why |
|---|---|---|
| Direction (story, scene, one idea per beat, cohesion) | 0.25 | his first and most repeated note |
| Motion craft (soft, intentional, swarm/stream grammar) | 0.20 | notes 1 and 2 |
| Visual assets and depth (dated or not, tactile or not) | 0.20 | "feels dated", "soft vs sharp" |
| Transitions | 0.15 | |
| Legibility | 0.10 | |
| Audio and narration | 0.10 | |

**Mapping:** score = 100 × (weighted mean / 5)^1.5.

**Why the curve was tightened:**
- A linear map (weighted mean × 20) gives r4 26. That breaks the calibration rule (the person scored r4 below 20), so linear was rejected.
- The person's scale is convex: a film that is weak in every category gets almost nothing. The exponent 1.5 is the smallest round exponent that puts r4 under 20 with the honest category scores below.
- Sensitivity: r4 would need every category 0.5 higher before it crossed 20.
- **Gate cap:** any category at 2 or below blocks delivery, whatever the number.

### r4 scores

| Category | r4 | Weakest shot |
|---|---|---|
| Direction | 1 | 0 to 60 s, one unrelated prop per line |
| Motion craft | 1 | 13.9 to 15.1 s cube compression; 45.6 to 46.6 s slab |
| Visual assets and depth | 2 | navy field and noise floor; the Blender room (100 to 148 s) is its one real place |
| Transitions | 1 | 60.1 s (49 per frame), 62.83 s (−39%), four whips |
| Legibility | 2 | many 24 to 30 px captions at 1080p |
| Audio and narration | 1 | sped and slowed takes (his note) |

- **Weighted mean:** 1.30.
- **Score:** 100 × 0.26^1.5 = **13/100**.
- **Check:** under 20, as the person scored it. The rubric is valid.

## 2. Round 11 against r4, category by category

| Category | r4 | r11 | Where the difference shows |
|---|---|---|---|
| Direction | 1 | **3** | r11 has four places with one meaning each and one recurring character, the honey mote: a dusk sky over the city, four shop windows, a 2017 room, a river of years. Examples: the windows at 39.7 to 54 s, the river at 126 to 141 s. It still loses: 36 s of a single cream page (77 to 113 s, B4) and the three-phrase list (137 to 141.5 s, B5). |
| Motion craft | 1 | **2** | Better: the r11 flocks are slow and round, and streams keep to lanes (0 to 40 s). The crane is now the worst move in either film's soft sections (B1). Frames over 8 per frame: r4 312, r11 321, so r11 is no calmer overall. The 12.8 to 14.4 s pull-back is unchanged (10.7 mean). |
| Visual assets and depth | 2 | **2** | Better than r4: dusk, lifted blacks, paper, glass windows. The city (57 to 76 s, 126 to 141 s) is still untextured boxes with grids of lit rectangles (B3). In r11 the honey aerial at 66 to 71 s makes it more prominent, not less. |
| Transitions | 1 | **2** | 39.73 s is matched on the streams and 141.6 s is now matched on position. 71.63 s regressed to −26% and is unmatched (B2). The phrases hard-cut off at 141.6 s. |
| Legibility | 2 | **3** | The electricity caption is fixed (6.2 to 7.8:1). The serif captions are clean. Phone width is still about 6 px for "May 2024", "split as in OpenAI's own example", the translation scores and the end-card "Next" line (`phone/phone_sheet.png`). |
| Audio and narration | 1 | **3** | One natural take, no stretching, textbook levels. The audio is unchanged since r8. The narration runs 3.2 to 4.3 words per second against SOFT's own 2.5 to 2.8. Listen pending. |

- **r11 weighted mean:** 2.45.
- **Score:** 100 × 0.49^1.5 = **34**. My estimate of the person's score is **about 33 (28 to 40)**: the new flash and pop sit in the minute he looks at hardest.
- **Round 10 on the same rubric:** direction 3, motion 2, assets 2, transitions 2, legibility 2 (the B5 contrast fail), audio 3. That gives a weighted mean of 2.35, or **32**.
- **So round 11 is about +2.** The B5, B1 and B4 work earned it; the B2 work spent most of it.

**The single change that would raise the score most:** settle B3 and replace the 3D box city with soft painted plates (the person's choice is pending). Then re-block the middle minute in that new city as one slow, high move.
- The city is on screen for about 40 s: 57 to 76 s and 126 to 141 s.
- It carries his three open notes: "dated", "sharp", and the camera that rushes.
- Painted plates remove the tower fly-past by construction.
- A material pass on the boxes will not get there: round 10 tried and nothing changed at viewing size.

## 3. Blockers (with the exact fix)

### B1. The crane flies past a lit tower: a flash, a pop, and the fastest move in the film (regressed from r10 B2)

**Timecode:** 1:04.6 to 1:11.0 (64.6 to 71.0 s), under "If machines multiplied the strength of our hands…".

**What is wrong**
- **Too fast where it is meant to be slow.** The new geometric crane starts at roof height (`camera.pos` key 139, y = 100 m) and climbs through the tower tops. The frame difference ramps from 0.3 at 64.5 s to **15.6 mean and 25.0 peak from 65.8 to 67.2 s**, on "multiplied the strength of our hands". Round 10 peaked at 14.5. The round 11 note says the speed near the roofs is low, but on screen that is exactly where it is fastest, because the roofs are close.
- **A flash.** From 65.9 to 66.4 s a lit tower slides across the left half of the frame, metres from the lens (`full/t66.0.png`, `full/t66.4.png`, `strips/r11_64.5.png`). Mean brightness goes 87 → **145 (+67%) in 0.5 s**. This is the city flash that r9 B2 removed, now caused by proximity instead of a switch-on.
- **A two-frame pop at 67.667 and 67.700 s.** A tower appears at the right edge from nothing, with frame differences of 36.4 and then 40.9, and brightness −8% then +10% (`grid_pop_67.7.png`). The camera (`camera.pos` keys around 183 to 185, near [1186, 206, 196]) passes through or beside a tower and the near plane clips it. This is objectively wrong and lands on the word "hands".
- **The captions are read during a move.** The camera is still moving at 5 to 7 per frame from 67.2 to 70.9 s. The film's grammar says "hold while text is read".
- **The old district barely reads** as a pale slab with three sticks (`full/t69.8.png`). The whole wide shot is honey, so "the reach of our minds" has no district of its own to stand on.

**Exact fix** (`units/world.json`)
- `camera.pos` keys 139 to 237: start the crane above the tallest tower along the path, at 1.5 times its height, and route x and z down a street axis, never over a tower footprint. Alternatively, exclude towers within 60 m of the path in `city`.
- Re-sample the path and verify a still every 0.2 s from 64.6 to 71 s (`render.mjs --stills`). Require a frame difference under about 6 per frame and brightness steps under 10% per second.
- Land the move at `@minds.hands` and hold while both captions are read.
- `fog.density`: the key at `@minds.strength` (0.000108) makes the honey city 60% brighter. Keep it at 0.000288 or ramp it over 3 s.

### B2. The cut at 71.63 s is unmatched, with a −26% brightness drop (regressed)

**Timecode:** 1:11.6. The cut goes from the honey aerial (mean 91.7) to the 2026 street (67.9) in one frame (frame difference 36.1). In round 10 this cut was −7% and matched on the stream. Now the stream is a faint thread in the aerial and absent from the first street frame (`grid_cuts_71_141.png`, top row).

**Exact fix:**
- `units/world.json` `grade.exposure`: add a key that brings the aerial down to the street's level over the last 1.5 s before `@minds:end+0.85`.
- Also undo the fog drop in B1.
- Keep the stream (`populations`, amber stream gain) visible through the cut, at the same screen position on both sides, as it was in round 10.

### B3. The street and aerial city still reads as dated CG boxes (round 10 B3; unchanged by design)

**Timecode:** 0:57 to 1:16 and 2:06 to 2:21.

**What is wrong**
- Unchanged from round 10: flat untextured boxes, grids of identical lit rectangles, slab roofs, a flat ground, and a pale-cyan slab for the old district (`full/t69.8.png`, `full/t129.23.png`).
- Round 11 made it more visible. Thinner fog and the honey wide shot put about 3 s of near-full-frame box city at 66 to 70 s.
- At 128.8 s the lower half of the frame is an empty, out-of-focus dark ground (`full/t128.83.png`).

**What it costs:** about 8 to 10 points on its own, and it is what reads as "dated" and "sharp".

**Fix:** the person's choice, between painted plates and keeping the 3D city. With plates, the B1 crane becomes a slow push across layered plates.

### B4. Act 3 is still one page with one sentence at a time (round 10 B1, narrowed)

**Timecode:** 1:17 to 1:53 (77 to 113 s).

**What is fixed:** the orbit now reads as a move. The page turns about 40 degrees and drifts across 98 to 107.6 s, at a mean of 0.26 per frame against round 10's 0.15 (`strips/r11_97.5.png`, `grid_orbit.png`).

**What is still wrong**
- The page fills 55 to 65% of the frame for the whole 36 s.
- The room is bokeh. The lamp, desk and wall are never seen as a place.
- Each beat is one typed line on cream: the title, the cat line, "Once upon a time", the title again, the boat and horse lines, the translations, "Transformer".
- This is still the "PowerPoint" pattern, in the film's longest act.

**Exact fix:** `units/world.json` `camera.pos` key 239 (`@begin.Need:end`, `dolly`) and keys 249 to 251.
- Pull back during "People had long hoped…" (79 to 83 s), so the page drops under 45% of frame width and the lamp, desk and window plates (`room17*`) stay in frame with parallax.
- Push in only for the boat/horse beat.
- Give the room one secondary motion layer: lamp light or motes in the room, not on the page.

### B5. The close still ends on three phrases around a line (round 10 B4, narrowed)

**Timecode:** 2:16.6 to 2:21.6 (136.6 to 141.6 s).

**What is fixed**
- The drift is now visible: 0.71 per frame, up from 0.2 to 0.45.
- The cut is matched on position: the last token appears at about 76%/60% of the frame, where the river's head was (`strips/r11_140.9.png`).
- The brightness step is +9% (it was +15%).

**What is still wrong**
- The picture is still three serif phrases around a thin line on a flat grey grid (`strips/r11_136.4.png`): three bullets.
- The phrases are hard-cut off at 141.6 s instead of leaving.
- The mote fades in over 0.12 s from very faint, so on a phone the match reads as a cut to an empty sky.
- A small dark dash sits at the line's west end throughout (137 to 141.5 s). It is unexplained.

**Exact fix**
- `units/a4.json` `al1` to `al3`: tie each phrase to a mote leaving the river's head, and fade the phrases out before `@along:end`.
- `units/world.json` keys 263 to 265: end on the river's head moving up out of frame.
- Remove or explain the dash at the river's west end.

## 4. Notes (each costs score; none alone blocks)

1. **Pull-back at 12.8 to 14.4 s:** mean 10.7, peak 13.5 per frame, under "And that is just Google, by its own count". Open since r8.
2. **The electricity bolt** is still a jagged, near-white bolt from the sky: 6.7k to 7.3k px at Y ≥ 250 from 58 to 59 s. The move from 57.8 to 59.4 s ("light a room or run a factory") runs at 8.9 mean, 11.2 peak. Unchanged.
3. **The B5 dark backing works**, but it reads as a dark smudge box over the left sky (`crops/crop_62.0_both.png`). It is acceptable.
4. **Paper glow at 76 to 77 s:** brightness 58 → 111 in about 1 s. Unchanged.
5. **Month-cube band (30.5 to 35.5 s):** a white horizontal ring sweeping the cube. Unchanged.
6. **Opening 0 to 4.7 s** is near-frozen (one mote, 0.05 to 0.12 per frame). Intended, but long for an opener.
7. **The narration pace** (3.2 to 4.3 words per second on most lines) does not meet SOFT's own 2.5 to 2.8. It is the same take as r8 to r10. Listen pending.
8. **Digital silence at about 99.2 to 100.2 s**, in the answer pause. It is designed; judge it by ear.
9. **Phone-width labels** at about 6 px (`phone/phone_sheet.png`). Open since r9.
10. **The builder's stills missed B1.** Stills at 64.6, 66.0, 67.5, 69.5 and 71.0 s (`/home/claude/q4/r11/stills`) did not catch the 67.67 s pop or the 66.4 s fly-past. A crane needs stills at no more than 0.2 s spacing, plus the frame-difference series.

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS | −14 | PASS |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Voice − music (mix report, per line) | medians 27.7 to 30.8 dB; lowest single frames about 12.7 (howmuch) | ≥ 20 | PASS (unchanged) |
| Voice − effects / noise bed | no effects; no bed; digital silence about 99.2 to 100.2 s | — | PASS (note 8) |
| Audio changed since r10 | no (stream MD5 aadc1d9f… identical in r10 and r11) | — | info |
| Text size, title-safe (builder QA) | 0 failures on recheck; first pass had 2 (47 px at 106.5 to 108 s, fixed) | tiers, 90% | PASS |
| Contrast, "electricity · one current" | 6.2 to 7.8:1 along the line (62.0 s) | 4.5:1 | PASS (fixed) |
| Fastest motion under speech | 25.0 per frame at 66.43 s (r10 14.5); 13.5 at 13.5 s | soft, under about 6 to 8 | **FAIL** (B1) |
| Single-frame pops | 67.667 and 67.700 s (36.4, 40.9, tower clip) | none | **FAIL** (B1) |
| Flash | +67% brightness 65.9 to 66.4 s | no hard pop | **FAIL** (B1) |
| Cuts (brightness, match) | 39.73 s +4%, matched; 71.63 s −26%, unmatched; 141.60 s +9%, position-matched | ≤ 10% and shared | **FAIL** at 71.63 (B2) |
| Near-freeze | 0 to 4.7 s (intended); 122.5 to 125.6 s (ChatGPT hold, intended); 149.4 to 155.5 s (end card) | listed | PASS |
| Black gaps | none | ≤ 0.5 s | PASS |
| Near-white (Y ≥ 250) | frames above 5k px: 67 (r4 151); the bolt is 7.3k at 59 s | roll off | marginal (note 2) |

## 6. Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook | 0 to 8.6 s | mostly empty frame 0 to 4.7 s (note 6) |
| Tiles, month flock, Google | 8.6 to 20 s | arbitrary fast pull-back 12.8 to 14.4 s (note 1) |
| People's text, cube, band | 20 to 36 s | streaky band (note 5) |
| Streams into windows | 36 to 54 s | none: the film's best stretch |
| Lift-out, electricity, one stream | 54 to 64.6 s | fast move 57.8 to 59.4 s; box city; bolt (B3, note 2) |
| Crane, hands and minds | 64.6 to 71.6 s | flash, tower pop, fastest move, box-city aerial, captions read in motion (B1, B3) |
| Year count to 2017 | 71.6 to 77 s | unmatched −26% cut (B2); flat walls; paper glow (note 4) |
| 2017 page | 77 to 113 s | one sentence per page, room unseen (B4) |
| Transformer, ChatGPT, river | 113 to 129 s | the empty dark ground at 128.8 s (B3) |
| Series stages | 129 to 136.6 s | flat grey aerial (B3) |
| Three phrases | 136.6 to 141.6 s | list on a flat grid; hard text cut; stray dash (B5) |
| Sky, question, end card | 141.6 to 155.5 s | none |

## 7. Round 10 blockers, checked against round 11

| r10 item | r11 status | Evidence |
|---|---|---|
| B1 Act 3 hold | **partly fixed**. The orbit is visible (0.26 per frame); the page-only act remains | B4; `strips/r11_97.5.png`, `grid_orbit.png` |
| B2 crane | **regressed**. Peak 25.0 (was 14.5), +67% flash, tower pop. Fixed: the caption now lands on "hands" (about 67.2 s); the bolt in the wide shot is fainter | B1; `strips/r11_64.5.png`, `grid_pop_67.7.png`, `grid_crane.png` |
| B3 box city | **open** (not built, by design) | B3 |
| B4 close | **partly fixed**. Drift 0.71; position-matched cut; +9%. The list remains; the text hard-cuts | B5; `strips/r11_136.4.png`, `strips/r11_140.9.png` |
| B5 contrast | **fixed**. 6.2 to 7.8:1 | `crops/crop_62.0_both.png` |
| Notes 1 to 9, 11 (pull-back, flare, band, exit warp, ball, honey line, opening, facades, rate, phone) | open, unchanged | notes |
| New in r11 | the 71.63 s cut regressed from −7% to −26% | B2; `grid_cuts_71_141.png` |

## 8. Reconciliation with the person's notes

| Note | Status | Evidence |
|---|---|---|
| 1a. Soft, not sharp (look) | **open**. Dusk, lifted blacks, round motes and the serif are soft (0 to 54 s, 141 to 155 s). Still sharp: the 66 s tower flash, the 67.7 s pop, the 25 per frame crane, the 13.5 s pull-back, the bolt, the box city | B1, B3, notes 1 and 2 |
| 1b. Softer transcript; arc fact → connection → meaning → beginning → invitation | **resolved** (script v4, unchanged since r8). It ends on Section Zero's question and "Next · Chapter 0" | `script-v4.txt`; 146 to 155 s |
| 2. No randomness; a swarm stays a swarm, a stream stays a stream | **mostly resolved**. Flocks for amounts, lanes for work, west-to-east time. Open: the jagged bolt; the crane path through towers reads as accident, not choice | note 2, B1 |
| 3a. Story and scene structure | **mostly resolved**. Four acts in four places. Act 3 is still told page by page | B4 |
| 3b. Visual grammar and planned choreography | **partly resolved**. The grammar is written (`video.json` `grammar`). The crane breaks "hold while text is read" and the camera-speed rule | B1 |
| 3c. Crude, predictable motion with hard regions | **mostly resolved** for the swarms. Open: the band and the bolt | notes 2 and 5 |
| 3d. Screenshot self-review | **open**. Stills were taken, but too sparse to catch the B1 pop and fly-past | note 10 |
| 3e. Unnatural narration pacing | **resolved for sped/slowed takes** (one take). The rate is still brisk; listen pending | note 7 |
| 3f. Feels dated | **open** | B3 |
| 4a. Style, personality, depth | **partly resolved**. The windows, the 2017 room and the ending have it; the city does not | B3 |
| 4b. Research-backed; nothing objectively incorrect | **facts resolved** (below). Objectively wrong in the render: the 67.7 s pop, the 66 s flash, the 71.63 s cut | B1, B2 |
| 4c. Not PowerPoint | **open (narrower)** | B4, B5 |

### Fact check

Checked against `plan/facts.md` without browsing. Everything agrees:
- **The month:** 3.2 quadrillion tokens a month, Google I/O May 2026, "by its own count".
- **Growth:** 9.7T in May 2024, which gives 330×, so "more than 300×" holds.
- **Public text:** about 300T tokens of usable public text, Epoch AI, shown as "an estimate". 10.7× gives "more than 10×".
- **Tokenizer:** ham/bur/ger, labelled as OpenAI's own example.
- **The Moon:** 384,400 km, "on average".
- **Spanish:** "¿Dónde está la estación de tren?"
- **The paper:** "Attention Is All You Need", 2017, a Google team. 28.4 BLEU English to German, "a new record". 41.8 BLEU English to French, "a new single-model record". The German and French cat sentences are correct. Two stacks of six layers.
- **ChatGPT:** GPT = Generative Pre-trained Transformer.
- **Illustrations:** the attention arcs are labelled as an illustration.

Not independently confirmable here: the May 2026 keynote figure itself (`facts.md` cites the keynote; it is consistent with Google's earlier 9.7T and 480T). "Much of it is the same text…" is hedged and has no figure, which is acceptable.

## 9. Craft scores, side by side

| Category | Weight | r4 | r10 | r11 |
|---|---|---|---|---|
| Direction | 0.25 | 1 | 3 | 3 |
| Motion craft | 0.20 | 1 | 2 | **2** (the crane regressed) |
| Visual assets and depth | 0.20 | 2 | 2 | **2** |
| Transitions | 0.15 | 1 | 2 | **2** |
| Legibility | 0.10 | 2 | 2 | 3 |
| Audio and narration | 0.10 | 1 | 3 | 3 |
| Weighted mean | | 1.30 | 2.35 | 2.45 |
| Score, 100 × (m/5)^1.5 | | **13** (the person scored below 20) | 32 | **34**; estimate **about 33 (28 to 40)** |

Three categories are at 2, so delivery is blocked by the gate's own rule.

## 10. Evidence (all under /home/claude/q4/r11-review/)

- **Contact sheets** (1 fps, 480x270): `r4/sheet/s01..s06.png` and `r11/sheet/s01..s06.png`.
- **Strips:**
  - r11 at 10 fps: `strips/r11_64.5.png`, `strips/r11_68.5.png` (crane), `strips/r11_140.9.png` (cut).
  - r11 at slower rates: `strips/r11_97.5.png` (orbit, 1 fps), `strips/r11_136.4.png` (list, 2 fps).
  - r4 at 10 fps: `strips/r4_13.4.png`, `strips/r4_45.4.png`, `strips/r4_59.8.png`, `strips/r4_62.5.png`, `strips/r4_140.6.png`.
- **Full frames** (`full/t*.png`), covering:
  - 7.0, 39.53/39.93, 62.0, 64.0
  - 66.0, 66.4, 67.633/67.667/67.700/67.733, 69.5, 69.8
  - 71.433, 71.6/71.633/71.833, 76.4
  - 97.7, 102.6, 107.5
  - 128.83/129.23, 141.4/141.567/141.6/141.8
- **Grids:**
  - `grid_crane.png`, `grid_pop_67.7.png`
  - `grid_cuts_71_141.png`, `grid_cuts_other.png`
  - `grid_orbit.png`
- **Crops:** `crops/crop_62.0_captions.png`, `crops/crop_62.0_both.png`.
- **Phone width:** `phone/phone_sheet.png` (390 px).
- **Data:**
  - Per frame: `data/r11/` and `data/r4/` hold `diff.npy`, `mean.npy`, `w250.npy`, `w235.npy`, and per second `diffsec.txt`.
  - Loudness: `data/ebur_r11.txt`.
  - Word timings in film time: `data/words.txt`.
  - Mix report: `/home/claude/q4/render/r11-review.mix.report.json`.
- **Scripts:** `bin/sheet.sh`, `bin/strip.sh`, `bin/frames.sh`, `bin/measure.py`, `bin/contrast.py`.
- **The human listen is still pending.**
