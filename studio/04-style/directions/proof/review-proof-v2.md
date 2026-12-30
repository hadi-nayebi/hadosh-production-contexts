# Review: proof v2 (Direction A hybrid), fresh art director / cinematographer

Reviewer: fresh agent, did not build the proof or write earlier reviews. Date: 2026-12-30.
**Verdict: FIX, one bounded pass.** Scores: KF01 5.5, KF02 6, KF12 5.5, KF20 5 (mean 5.5; v1 5.1). Bar: 6 each from a fresh reviewer. Moving test: on budget and clean, but the camera does not visibly move, so it does not test the real move.

## 1. Cold read (before reading any notes)

Written from the PNGs at full size, the 480/390 copies and the decoded moving test, before opening proof.md or either review.

**KF01, her at her window (0:00.8).**
- The story reads in one look: a woman at a laptop at night; her question rises off the laptop in a glowing line to "hamburger near me?". The type is big, cream, calm, on the dark room wall. It reads at 390 px.
- The frame is a window in a wall. The two wall flanks are still about 45 % of the width (left 0-450, right 1300-1920). They are soft mauve plaster with gentle value washes, no stains any more, but they are still empty and they are the biggest thing in the picture.
- The figure is a clay puppet. The face is the weak point at full size: the two eyes are different sizes and heights, the nose is a large ball that sticks out past the cheek line in profile, and the hair is a helmet with a large dark lobe on her left side that still reads as an earmuff or headphone; a small pale knob (the ear) sits in the hair.
- Her far arm reaches straight out behind the lid with no visible forearm or hand; her near hand is a pale blob on the keys.
- The laptop lid is lit silver on its edge and the bezel glows cool. Better than a black slab, but the screen light on her face and hands is weak: she still looks lit by the lamp.
- Props are blockout boxes: a brown frame with a grey rectangle for a picture, a dark chair slab, a desk with a cut-off corner.
- The left jamb is a cold grey vertical strip that reads as an unshaded plane.
- Verdict of the eye: a tidy, legible blockout render, toy-like, not a finished film frame.

**KF02, the city, the cloud and "hamburger near me?" (0:05.6).**
- The most cinematic of the four: a high dusk view down a river with lamp beads, a designed brick-and-stone block with a slate mansard in the foreground, a dome and spire on the horizon, three tower types, real haze. The palette (blue-violet sky into peach afterglow) is soft and pleasant.
- The cloud is big (about 600 px wide) and dominant. It now reads as a cumulus, a cartoon cauliflower one, but its underside is a perfectly flat, hard-edged disc with a scalloped outline: a cloud sitting on a plate, or a hat. The flat floor is the first thing I would change.
- The cloud's base touches the top of the nearest tower (around x 800-900, y 495-525): a tangency that pins the cloud to the building.
- The tokens: a fan of gold streaks flies out of the base leftward and down toward the far left horizon, plus a few short columns straight down under the base. In a still they read as sparks or a firework spray leaving the cloud, flying away from the city we are looking at, not words rising into it. The streams' sources (far windows) are invisible at this size. One dotted chain of beads runs diagonally from the cloud down to her roof near the "h". Direction of travel cannot be read.
- The caption lies along the dark slate mansard, tilted about -8 deg. Contrast is excellent and nothing busy sits under the glyphs. The tilt reads as text painted on the roof, which is a slightly odd idea for "her question".
- The street trees are dark grey boulders.
- Most of the middle ground is still box blocks with window grids; with the haze and landmarks it reads as a skyline, not a sea of windows.

**KF12, the balcony, "Running late." (0:46.0).**
- The idea reads: a woman on a phone at her balcony; a glowing line goes from her face to "Running late.".
- Framing: she is small, in the lower right (head about 150 px), body cut by the rail. About 45 % of the frame is the left shutter and wall (a dark brown board panel and mauve plaster), a big low-value empty block that carries only the words.
- The thread starts at her cheek, beside her mouth, and sweeps up-left across the shutter edge. It reads as a beam or a wire from her cheek more than speech.
- The phone hand: a mitten pressed to the cheek; the phone is a thin dark sliver, readable only because we know.
- The standard lamp is very bright and its shade is cut by the right jamb; the books are cut by the same jamb. Two hard tangents on one edge.
- Above the shutter, two grey planks hang at y about 100-150 (hinges or a lintel, but they read as floating boards). A translucent grey bracket floats at the top right.
- The room (a dark wardrobe, a picture frame with a grey rectangle, a shelf of book blocks) is a blockout set. The rail is a dark bar along the bottom with a thin blue rim.
- Warm brown overall; the rose of dusk is weak.

**KF20, the region at night (1:16.4).**
- A satellite-like dusk view over a dark land with a smooth coast and a sky-coloured sea; a lit web of roads and towns runs between two glowing stations with plumes. The sky grade (mauve into blue) is soft and good.
- The two plumes are lit from below and read as torch or searchlight beams more than steam. The left station core is a hard white ellipse: a puck or a landing pad.
- The cloud is a small cartoon puff (about 110 px) sitting just over the right city: readable as the cloud, but it looks parked on the ground.
- The lower 40 % of the frame is empty, flat, untextured dark land. No relief, fields or rivers; one large dead area.
- The towns render as square dot lattices (bottom centre, bottom right): they read as debug grids, the 1 % randomness rule pushed into visible regularity.
- Fine, faint grey road lines in the far band read as a map overlay.
- It says "electricity network at night". It does not yet say "industrial revolution": there is no factory, chimney, rail or furnace form, only two lit plumes.

**Moving test (60 frames, 2.0 s, film 75.40-77.37 s).**
- To the eye it is a locked-off shot: I cannot see the camera move. The left station and the cloud move under 6 px in 2 s; the horizon does not move at all (row 298 on frames 1-60).
- The web brightens between frames 21 and 28 (about a quarter of a second), then holds; far inland towns come up again between frames 40 and 45. It reads as a fade-up of the lights, not as a wave running outward from the stations.
- No shimmer, no flicker, no noise crawl.

## 2. Measurements I took myself

Scripts: `/tmp/rv2/s/mtype.py` (type), `/tmp/rv2/s/wall.py` (surface), plus frame tracking on the 60 frames decoded from `moving_test_kf20_1080p.mp4` into `/tmp/rv2/mt/`. Type method: cream-glyph mask, core median relative luminance against the 95th percentile of a ring 2-6 px outside the glyphs; em from the measured x-height band (Lora x-height 0.5 em); halo = ring median / band 10-16 px out. KF02's line was de-rotated 8 deg before measuring.

| Item | KF01 | KF02 (tilted line) | KF12 | Limit | Result |
|---|---|---|---|---|---|
| Em (x-height method) | 70 px (both lines) | 76 px | 66 px | >= 63 | pass (proof: 67.6-72.7 / 71.5-83.5 / 65.5-66.5; consistent) |
| Contrast, ring p95 | 8.0 (line 1), 5.4 (line 2) | 8.3 | 5.08 | >= 4.5 | pass |
| Contrast, ring p99 | 7.9 / 5.3 | 7.2 | 4.77 | warning only | all over 4.5; v1's local collisions are gone |
| Halo (ring / outer band) | 1.07-1.11 | 1.01 | 0.85 | no halo | pass by eye: KF01's 1.1 is the lamp gradient on the wall, KF12's 0.85 is the text spanning wall, dark shutter and pilaster; no glow or shadow ring is visible at 3x (`/tmp/rv2/kf12_txt.png`) |
| Title-safe (96-1824 x 54-1026) | ink 678-1043 x 179-319 | ink about 1061-1790 x 840-995 | ink 342-749 x 374-440 | inside | pass |
| Text to nearest thread | 35 px | thread starts left of the "h" | 25 px | no crossing | pass |

I checked the still only (one frame per shot); the proof's 60-frame type crops are consistent with my still values, so I accept its every-frame claim.

**Surface** (appendix-C method: fine = L minus 3 px blur, mid = 3 px blur minus 20 px blur, relative to local mean; my implementation reads lower than the builder's but moves the same way):

| Patch | v1 fine / mid | v2 fine / mid | Bible rule |
|---|---|---|---|
| KF01 right wall (1470-1900 x 80-900) | 1.23 / 1.98 % | **0.45 / 0.72 %** | fine 1.5-4, mid 3-8; "under about 1 % reads as a flat fill" |
| KF12 left wall (20-320 x 80-1000) | 1.63 / 2.62 % | **0.67 / 1.24 %** | same |
| Builder's own (wall_check.json) | 1.92 / 3.05, 2.57 / 3.61 % | 0.80 / 1.03, 1.10 / 1.64 % | same |

Both methods agree: the near walls are now a flat fill by the bible's own definition. KF12's "board shutter" shows no boards even after a 1 % levels stretch (`/tmp/rv2/kf12_shutter_stretch.png`): it is a plain dark gradient panel.

**Moving test 2** (verified, not taken from the json):

| Item | Measured | Note |
|---|---|---|
| Render time (`frames/kf20/times.json`, 60 entries) | mean 11.98 s, max 15.6 s | matches the proof; budget 25 s |
| Camera motion on screen | horizon row 298 on all 60 frames; left station x 307 -> 302, cloud x 1532 -> 1533; spacing between them 1225 -> 1231 px (+0.5 %) | **the move is invisible**: under 3 px/s of image motion. The proof's "420 m/s dolly" is real in metres but, at 27-30 km, does nothing on screen |
| Planned move at this point | camera review v7: 1:14.4-1:23.6 spans 8-25 km of altitude with pitch -25 to -42 deg (about 17 km in 9 s, roughly 1.9 km/s); animatic notes read the flow at 1:11.6-1:14.3 at 114-275 px/s | the test runs about 4-5x slower than the layout and about 40-90x less image motion (if the region move matches the flow speeds the animatic notes measured just before it), so it does not test 2.3 px lights in depth |
| Noise / flicker | sky step 0.01 levels; foreground land step 0.03-0.04 levels | clean |
| The wave | bright-pixel count in the land band 11.8k (frames 1-20) -> 27.2k (frame 29): the rise runs frames 21-28 = film 76.07-76.30 s | "multiplied" is film 75.85-76.37 (take01 word 74.25 + the 1.600 s offset in `plan_checks/v8_times.py`; verified). The visible rise starts 0.22 s after the word's onset and ends inside the word: on the word, a touch late |
| Far towns | far band 611 -> 1881 bright px over frames 38-49 (film 76.6-77.0 s), +37 % in one step (frame 42 to 43), matching the proof's own 38 % note | lands on "this could", after the word; steep |
| Does it read as a wave? | no: the front crosses 50 km in about 0.25 s, so the eye sees a fade-up of the whole web, not light running outward from the stations | |

## 3. Previous proof review (v1): fix by fix

Done = visible in the v2 render; partly = landed but the look problem it was meant to solve remains; not = absent.

| Fix | Status | Evidence in the v2 renders |
|---|---|---|
| G1 cloud: 5-7 cauliflower masses, no lobe under 8 %, soft wrap, translucent edge, no rim; reads as cumulus at 1080/390/64 px | **Done, one fault left** | Reads as a cumulus at all three sizes (sheet row 4). Left: the underside is one hard, flat, scalloped floor, so in KF02 it reads as a cloud sitting on a plate; heads are evenly rounded (cartoon cauliflower, acceptable for the soft look); the floor is tangent to the nearest tower's roof (`/tmp/rv2/kf02_tangent.png`) |
| G2 walls: remove flecks | **Done** | 0 flecks; no stains |
| G2 halve fine grain | **Done, overshot** | now 0.45-1.1 % fine, 0.7-1.6 % mid: a flat fill under the bible's rule (section 8) |
| G2 large soft value shifts, designed elements, no plain surface over 30 % | **Partly** | KF01 has gentle washes but its right flank (x 1305-1920, 32 % of the width) is one plain surface; KF12's shutters carry no boards, so wall + shutter is about 36 % low-detail area on the left |
| G3 rooms: 3-4 props with form and light | **Partly** | the props are there (KF01 lamp, side table, chair, desk, print; KF12 lamp, cupboard, books, picture) but they are blockout boxes: both pictures are a brown frame round a grey rectangle; the chair is a black slab |
| G4 cast shadows on faces | **Partly** | present in the shader, barely visible at 1080 (no nose or hair shadow reads) |
| G4 motivated screen spill | **Partly** | bezel glow, keyboard glow and a cool pool on the desk landed; her face and hands still read lamp-lit and neutral grey-white |
| G4 gripping hands, arm lengths | **Partly** | KF12's rail hand is palm-down and gripping (good); arm length unchanged (proof admits it) |
| G4 thread never inside the mouth | **Done** | KF12's breath starts 38 px off the lips. It now reads as leaving her cheek (section 6) |
| G5 tens of streams, tapered streaks, no thread | **Done** | 32 streams, tapered heads, no connecting threads |
| G5 her words in the same token language | **Partly** | same gold, but bigger beads in a straight chain: a string of pearls laid against the tower |
| G5 sources in frame | **Not** | the far sources are under the horizon haze; streams appear out of the sky above the skyline |
| G5 no crossings, every line, every frame (KF20 included) | **Done** (spot-checked on the stills; the proof reports 0 on every 6th frame) | |
| G6 quiet stage behind text, p99 warning | **Done** | p99 7.9 / 7.2 / 4.77; no window, dormer, horizon or thread within 16 px |
| G7 colour script | **Done** | four frames now differ clearly (warm room in a bluer wall, blue dusk, rose dusk, blue night); KF12 reads warm-brown more than rose |
| G8 second moving test on KF20 with the wave | **Partly** | rendered, clean and on budget, but the camera does not visibly move and the wave reads as a fade-up (section 7) |
| KF01 reframe: window and room at least 60 % of width, head 260-300 px | **Partly** | head 286 px (done); opening 450-1300 = 44 % of the width (not) |
| KF01 lit screen, spill on face, hands, desk | **Partly** | see G4 |
| KF01 desk inside the reveal | **Done** | |
| KF01 hair lump | **Not** | the dark lobe and a pale ear knob remain (`/tmp/rv2/kf01_face.png`) |
| KF01 left jamb warm or motivated | **Not** | still a cold grey strip (x 400-450) |
| KF02 caption on the dark mansard | **Done** | tilted -8 deg along the slate; 8.3:1 |
| KF02 trees: lighter crown rim, varied silhouette | **Not** | still dark grey boulders |
| KF02 bluer sky above the cloud | **Done** | |
| KF12 wall at most 30 % or designed | **Partly** | shutters added but they render as plain panels |
| KF12 rail mid value, thinner | **Done** | |
| KF12 upper arm 15 % shorter | **Not** | |
| KF12 pouf | **Done** | cropped below the rail |
| KF12 room props | **Partly** | as G3 |
| KF20 land 40-45, sea holds the sky colour | **Done** | median 44 (proof); sea is a sky mirror |
| KF20 left station at least 10 % inside | **Done** | x 299 (16 %) |
| KF20 plumes 3-4x, lit from below | **Done, new misread** | big and warm, but they read as searchlight or torch beams; the station base is a white puck |
| KF20 web along roads, curved, dimmer, no crossing, none through the cloud | **Done** | but each power line is a white and a dark-blue line side by side: a doubled stroke |
| KF20 rural lights along roads instead of scatter | **Done, new fault** | the town cores are square dot lattices (hash marks) at bottom centre and bottom right |
| KF20 coast steps | **Done** | smooth |
| KF20 cloud gap and moon shadow | **Partly** | at 112 px no gap or shadow reads; the cloud still looks parked on the city |

**Tally (36 items):** 19 done (5 of them with a fault left, an overshoot or a new misread), 12 partly, 5 not.

## 4. Lock review: seven conditions

| # | Condition | Status | Why |
|---|---|---|---|
| 1 | Lit faces where the story acts; bodies fixed; phone a phone | **Partly** | Faces read at 390 px in KF01 and KF12; KF12's hand and phone work. KF01, the first face of the film at 286 px, shows a jagged skin-to-hair edge, mismatched eyes, a grey-white unlit-looking skin, a hair lobe like an earmuff, and a hand that is two pale blobs. |
| 2 | Baked surface skin on near hero surfaces and rooms; KF12 wall not a flat plane over 45 % | **Partly, slipped** | KF02's brick and stone block is good. The near plaster is now a flat fill by the bible's measure (section 2); KF12's shutters have no boards; rooms are blockout. Lower than v1 on texture, better on softness. |
| 3 | One cloud; pouched base; motes fade before it; no underglow; locked size; KF20 >= 60 px | **Met, with the floor to fix** | Reads as a cumulus everywhere; 112 px in KF20. The flat plate floor is the remaining misread. |
| 4 | Rising flow reads as rising in a still; narrows into the base; sources in frame; her thread joins; no crossings | **Mostly** | Rising and narrowing read; no crossings; her thread joins. Sources are not visible. |
| 5 | Framing: KF12 dead wall; KF20 flat horizon, sea <= 20 %, "industrial"; KF02 facade, towers | **Partly** | KF20 horizon and sea (13 %) met; KF02 met. KF12's left 36 % is still low-detail; KF20 says "power network", not "industrial". |
| 6 | Moving test: 60 frames 1080p, blur, mean <= 25 s, no shimmer, lights >= 2 px | **Met on cost; not representative** | 11.98 s mean verified. The camera is effectively static, so shimmer of 2.3 px lights under the layout's real descent is still untested. |
| 7 | Type: em >= 63, title-safe, >= 4.5:1 every frame, no halo; threads >= 8 px | **Met** | My measures: 66-76 px, 5.08-8.3:1, no halo, title-safe. |

**Fresh-reviewer bar (each of the four frames >= 6):** not met; one frame reaches it (section 6).

## 5. v1 vs v2

| Frame | v1 (review) | v2 (mine) | What moved |
|---|---|---|---|
| KF01 | 5 | **5.5** | Bigger figure, lamp and props, lit lid, no stains, desk fixed. The bigger face now exposes the puppet faults; the walls went from stained to empty. |
| KF02 | 5.5 | **6** | The cloud now reads as a cloud (the biggest single gain in the set); caption on a quiet mansard; a real flow volume; bluer sky. Left: plate floor, tower tangent, pearl-string thread, invisible sources, boulder trees. |
| KF12 | 5.5 | **5.5** | Rail, hand, pouf, breath and room props all fixed; but the frame is still a small figure in a big low-detail panel, and new faults appeared (floating planks over the shutter, lamp and books cut by the jamb). |
| KF20 | 4.5 | **5** | Values, station placement, plumes and coast fixed; the lower 40 % is empty, the plumes read as beams, towns as hash grids. |
| Mean | 5.1 | **5.5** | +0.4 a frame. Real progress, mostly from the cloud and from removing defects; the look itself (puppet figures, blockout props, plain walls) is unchanged. |

## 6. Scores, misreads, exact fixes (per frame)

Calibration: the client gave our previous key frames about 21/100 and the visuals 10/100; a 7 is a frame I would put in front of him without apology; 6 is the lock bar. Scores at full size, checked at 480 and 390 px.

### P_KF01: 5.5
- **Works:** the story in one look; big calm type; a warm lamp-lit room in a cooler wall; the lid now catches light; no stains; reads at 390 px.
- **Misreads a normal viewer will have:** "a puppet with a helmet and earmuffs"; "her face is torn at the hairline" (jagged skin/hair edge at 1080, `/tmp/rv2/kf01_face.png`); "a giant laptop" (the lid is wider than her shoulders) with a dark round smudge on its back; "a small window in a big pink wall".
- **Exact fixes:**
  1. Head: make the hair shell overlap the skin by a clean margin so no skin-hair intersection jags show; mirror the eyes (same size, same height); shrink the nose ball about 30 % and sink it into the face; make the bob's curtains follow the skull and end at the jaw (remove the side lobe); hide the ear knob.
  2. Skin: a warm skin albedo with the screen as the visible key (screen side of face and hands brighter and cooler than the lamp side); today the face reads grey-white.
  3. Hands: four fingers visible on the keys on the near hand; the far forearm visible over the keyboard, not lost behind the lid.
  4. Laptop: lid width at most her shoulder width; remove the circular falloff spot on the lid back.
  5. Frame: no plain surface over 25 % of the width. Either widen the opening to at least 55 % of the frame, or put designed elements on the right flank (a drainpipe and the edge of the neighbour's shuttered window, a window box on the sill).
  6. Left jamb: warm it with room spill or give it the sky gradient it would reflect; no flat grey strip.
  7. Props: a painted picture in the frame (low contrast landscape), a chair with a rounded top rail and a lamp rim.

### P_KF02: 6 (meets the bar, not yet a 7)
- **Works:** a cinematic establishing frame: river lead-in, haze, dome and spire, three tower types, a designed brick-and-stone block, soft blue-to-peach dusk; the cloud reads as a cloud; a real flow; a calm, well-placed caption.
- **Misreads:** "a cloud sitting on a plate" (hard flat floor); "the cloud rests on the tower" (tangency); "sparks shooting out of the cloud toward the left" (sources invisible, the fan's shallow angle from the horizon); "a string of pearls" (her thread); "grey boulders on the quay" (trees).
- **Exact fixes:**
  1. Cloud floor: no hard flat disc. Give each mass a shallow convex sag (two or three soft pouches across the floor), a 15-25 m translucent fade at the floor's outline, and a value grade lighter toward the afterglow; check the outline never reads as one scalloped ring.
  2. At least 40 px of sky between the cloud floor and any roof on screen (lift the cloud or reframe so the tower clears it).
  3. Sources: start about a third of the streams at mid-ground lit windows 300-800 m out that visibly brighten as a token leaves, with a steep first rise (45 deg or more on screen) before the turn to the base, so "windows send words up" reads in the still.
  4. Her words: the same tapered streak shape as the crowd, 1.3-1.5x brighter, routed through open sky left of the tower, not across its face.
  5. Trees: a lighter value (+15 L), an afterglow rim on the crowns, two or three crown shapes.

### P_KF12: 5.5
- **Works:** the idea is instant (voice to "Running late."); the hand grips the rail; no pouf; rail now light and thin; warm room with props; type passes.
- **Misreads:** "a tiny woman in a big brown panel" (head about 150 px; the left 36 % is a plain wall and a board-less shutter); "a beam coming out of her cheek"; "planks floating above the door" (two grey bars at y 100-150) and a ghost bracket top right; "the lamp and books are cut off" (both cut by the right jamb); "a mitten on her face".
- **Exact fixes:**
  1. Shutter: real boards (5-6 vertical boards, joints 4-6 px with AO, a Z-brace) in a painted mid value (muted sage or grey-blue); keep the words on its darker field at >= 4.5:1.
  2. Delete or attach the floating bars (as hinge straps on the shutter) and remove the translucent bracket.
  3. Bigger figure: head at least 200 px (longer lens or move in), so she owns the right half.
  4. Thread: leave from in front of the lips, travel 40-60 px away from the face horizontally before it rises, tapering in; the phone's lit edge visible between fingers.
  5. Lamp fully inside the window, at least 30 px clear of the jamb, shade peak under 240/255; books whole or clearly behind the jamb.
  6. Upper arm 15 % shorter (the lock review's item, still open); blend the hand-to-cheek contact.

### P_KF20: 5
- **Works:** a soft night sky; flat horizon; little sea; a smooth coast; the web of light along roads; the cloud over our city; the stations inside the frame.
- **Misreads:** "two searchlights" or "torches" (plumes as lit cones); "a landing pad" (the white puck); "hash marks" (lattice towns); "a map overlay" (faint grey far roads); "a cloud parked on the ground"; "the bottom half is empty". Nothing says *industrial revolution*.
- **Exact fixes:**
  1. Stations: replace the puck with a lit industrial form at 2-3x scale (3-5 blocks, 2-3 chimneys or cooling towers), warm-lit; plumes as billowing, broken steam from the stacks, lit from below and fading upward, never a smooth cone.
  2. Lower 40 %: dim but readable land: hill shading (mid relief 2-4 %), a river or two catching the sky, a rail line from each station; the empty area is the main dead space of the set.
  3. Towns: organic street patterns (curved grid following the roads, density falling from the centre), no square lattices.
  4. Power lines: one 2 px warm stroke each, dimmer than the roads; drop the dark twin line.
  5. Far grey road lines: either lights or nothing.
  6. Cloud: a visible dark gap (8 px or more) between floor and city glow, a moonlit rim, its shadow visible on the land.
  7. Wave: see section 7.

## 7. Moving test

- **Passes:** render cost (11.98 s mean, 15.6 s max, verified from `frames/kf20/times.json`), no shimmer, no flicker, no noise crawl, lights >= 2 px.
- **Does not prove what it was for.** The point of G8 was the 2.3 px lights under the real region move. The camera's image motion is under 3 px/s (horizon fixed; landmarks drift 1-5 px in 60 frames). The camera review places an 8-25 km altitude change with a pitch change over 1:14.4-1:23.6; that is roughly 4-5x the test's speed and, at the lower altitudes, tens to hundreds of px/s on screen. A static frame cannot shimmer.
- **The wave** sits on the word (visible rise at 76.07-76.30 against "multiplied" 75.85-76.37) but reads as a fade-up of the whole web, because the front covers the frame in about a quarter of a second. The far towns rise later (76.6-77.0, on "this could") with a 37 % step in one frame.
- **Fix before rebuild:**
  1. Re-run 60 frames on the layout's own camera path for this span (or its fastest 2 s within 1:14.4-1:23.6), at the layout's speed; report image motion in px/s and the shimmer measure under that motion.
  2. Wave: start at the stations at 75.85 s with a bright leading edge on the lines; let the front travel for 15-20 frames (0.5-0.7 s), lighting towns in order of distance; it may finish after the word, but it must read as light running outward.
  3. Far towns: rise over 10 frames or more, no step over 15 %, and inside the "multiplied ... power" phrase (by 77.8 s, "power," ends at 77.84).

## 8. Fine grain: review vs bible 3-8 % rule

- **The conflict as stated:** review-proof-v1 G2 said "halve the fine-grain amplitude"; the bible (style-bible-v1 surface rule, appendix C; restated in review-style-v3 and review-bible-v2) sets fine grain 1.5-4 % and mid relief 3-8 % on any wall over 10 % of the frame, and says under about 1 % reads as a flat fill. The builder halved both bands and the walls fell to 0.8-1.1 % fine and 1.0-1.6 % mid (mine: 0.45-0.67 / 0.72-1.24 %).
- **What each was protecting.** The v1 review objected to a *character*: orange flecks and dark blotches that read as stains, from dabs flipping into the warm key at the terminator. The bible protects *presence*: the client's own words were "no style, no skin, no texture". The flecks were the real fault; halving was the means, and it overshot.
- **Which governs: the bible's amplitude band, with the review's character limits.** A plain wall over 30 % of a frame is exactly where the client looks for skin. Set:
  - fine 1.5-2.0 % (the soft end of the band) from a hue-locked tooth (value only; no warm/cool flip at the terminator);
  - mid 3-4 % from dabs 2x larger than v1's (as review-bible-v2 asked), darkening clipped at about -6 % so no blotch reads as a stain;
  - zero flecks (keep the v2 fleck test as a gate);
  - an eye check at 1080 and 390 next to the v1 crop: "painted plaster", never "stained".
- Large soft value shifts stay; they are composition, not texture, and do not count toward the band.

## 9. Verdict

**FIX, one bounded pass.** Three of the four frames are under the lock bar of 6 (5.5, 6, 5.5, 5; mean 5.5, up from 5.1), and the moving test did not test motion. Do not rebuild the 36 key frames yet. Re-render the same four frames and a new moving test with the changes below, then a fresh score. If that pass reaches 6 on each frame, go straight to the 36 without another proof round.

Almost every change below is a fix to a shared asset (the head and hair, the cloud floor, the plaster, the prop kit, the station and town kit, the stream rule), so it carries into all 36 frames rather than being spent on four.

**The changes, in order of score impact:**
1. **The heroine's head and hands** (KF01 fixes 1-3). She is the first face of the film. The fixes are: a clean hairline, mirrored eyes, a smaller nose, a bob that follows the skull with no earmuff lobe, warm skin lit by the screen, and fingers on the keys. Apply the same rules to the neighbour.
2. **The cloud floor**: soft, sagging, translucent edge, no plate; at least 40 px of sky between the floor and any roof (KF02 fixes 1-2).
3. **Plaster back inside the bible's band**: fine 1.5-2 %, mid 3-4 %, hue-locked, no flecks (section 8). Add designed elements so no plain surface exceeds 25 % of a frame: real boards on the KF12 shutter, the KF01 right flank.
4. **KF20's industrial read**: lit station forms with chimneys and billowing steam instead of pucks and cones; organic towns; dim relief, rivers and rail in the empty lower 40 %; single power strokes; the cloud lifted, with a gap.
5. **Visible sources and her thread**: mid-ground windows that visibly emit, with a steep first rise; her words in the crowd's streak shape, kept off the tower.
6. **Small craft faults, each objectively wrong**:
   - KF12: the floating bars, the ghost bracket, the lamp and books cut by the jamb, the head under 200 px, and the thread leaving her cheek.
   - KF01: the cold jamb, the oversized lid with its spot, and the blockout pictures and chair.
   - KF02: the boulder trees.
7. **Moving test 3**:
   - Use the layout's real camera path and speed.
   - The wave travels outward for 15-20 frames.
   - The far towns rise with no step over 15 %.

**Fixes to carry into the 36 once v3 passes:**
- items 1-6 as kit rules;
- type (em 63+, 4.5:1 at p95 and p99 as a warning, 16 px quiet stage);
- the stream rules (sources visible, no crossings checked every 6th frame, one token language);
- the colour script as landed in v2;
- moving tests at the layout's real speed for every region-scale move.

## 10. What the 36-frame set could score

| State | Our calibrated scale | Likely client score |
|---|---|---|
| 36 frames rebuilt in v2's look as it stands (frames about 5-6) | about 50/100 | about 35-45 |
| With the section 9 fixes landed and confirmed on these four (frames about 6-6.5, best 7: KF02, KF20, the sea and board frames) | about 58-65/100 | about 45-55 |
| What it would take to go higher | Animator-grade character design and posing (the figures are the weakest element and appear in roughly half the film), a designed prop and city kit, and paint-over keys before the build | |

The jump from 10/100 to 45-55 for the client is realistic only if the figures improve; they are the element he will judge first. SAND remains unseen by me and by the builders (no copy in the repo), so any claim of "SAND level" would be a guess; this look is soft, lit and legible, but still simpler than a hand-finished film.

Evidence crops: `/tmp/rv2/kf01_face.png`, `/tmp/rv2/kf01_desk.png`, `/tmp/rv2/kf02_tangent.png`, `/tmp/rv2/kf02_fan.png`, `/tmp/rv2/kf12_txt.png`, `/tmp/rv2/kf12_fig.png`, `/tmp/rv2/kf12_shutter_stretch.png`, `/tmp/rv2/kf20_left.png`, `/tmp/rv2/mt_sheet.jpg`, `/tmp/rv2/mt_wave.jpg`, `/tmp/rv2/masks.png`.
