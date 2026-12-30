# Review: style proof v1 (Direction A hybrid: P_KF01, P_KF02, P_KF12, P_KF20, moving test KF02)

Reviewer: a fresh art director and cinematographer. I did not build the proof and did not write earlier reviews.
Calibration: round 3 key frames scored about 21/100 by the client; the direction study A scored 5.2 a frame from the last fresh reviewer. A 7 is a frame I would put in front of the client without apology. The client asks for finished, appealing, cinematic frames and points to SAND (unseen by me; no copy is in the repo).
Scratch: `/tmp/rv/` (crops, the 60 moving-test frames pulled from the 1080p mp4, my own measuring scripts `/tmp/rv/scripts/mtype.py` and `ringhot.py`).

**Verdict: FIX.** No frame reaches the 6 the lock review requires (my scores are 5, 5.5, 5.5 and 4.5, a mean of 5.1 against direction A's 5.2). The measured conditions mostly pass. The look does not: the hero cloud now reads as dough, the near walls read as stained, and KF20 got darker and less legible. Do not rebuild the 36 key frames until the fixes in section 7 are shown on these same four frames.

## 1. Cold read (written before reading proof.md)

**KF01, her at her window (0:00.8).**
- A cute, readable face: dark eyes on the laptop, blush, a small mouth. The desk lamp is warm and the cream type sits on the dark room. The story reads at once: she is typing "hamburger near me?".
- About 55-60 % of the frame is wall. It is lilac plaster with darker blotches and orange flecks, which reads as water stains or grime rather than soft paint. That is dead area, and it is not soft.
- The figure is small: the head is about 180 px of a 1080 frame.
- The laptop is a pure black slab with no screen edge glow and no light on her hands or the desk. Her face looks lamp-lit and neutral, not lit by a cool screen.
- The desk top runs through the right jamb: the board ends in front of the warm reveal surface (crop `/tmp/rv/kf01_desk.png`). That is geometry passing through the wall.
- The hair has a lump on her left side that reads as an earmuff or headphone.
- The left jamb is a cold blue strip and the right jamb is warm orange: two light sources fighting.
- The thread starts in the air above the laptop lid and climbs to the text. It is clear enough.

**KF02, the city, the cloud and "hamburger near me?" (0:05.6).**
- The most finished frame of the four.
  - Her block in the foreground is a real designed facade: brick, stone surrounds, a mansard with dormers.
  - The river leads the eye in, with reflections and lamp beads.
  - The towers have three distinct shapes.
  - The base of the cloud is no longer a saucer.
- **The cloud reads as melted putty, bread dough or a brain, not a cloud.** One smooth skin with small warts on the crown and a hard, specular-looking rim, like clay or plastic. A's popcorn read as "cloud, badly made". This reads as "a lilac blob".
- Nine gold streams arc from the rooftops into the cloud base. Each is a string of beads on a continuous thread: fairy lights, or necklaces strung from the cloud. In a still, which way the beads travel can't be read.
- Nine thin strings is a small flow for a line about **3.2 quadrillion tokens**. The script's beat is "an immense volume, more than any single place can hold".
- Her stream is a fat white tube, a different visual language from the gold beads. It runs from the cloud, across the front of the left tower, to the "?", and then hooks down to a lit window like a fishing hook. It reads as a cable, not as her words joining the flow.
- The caption sits on a busy roofline. Three lit amber windows touch the ascender of the "b"; dormers and a pale cornice sit inside "near me" (crops `/tmp/rv/kf02_hb.png`, `/tmp/rv/kf02_me.png`). That is not a quiet stage behind must-read text.
- The trees are dark boulders.
- The whole frame is one lilac-peach value range.

**KF12, the balcony, "Running late." (0:46.0).**
- The face, the phone and the voice turning into text read instantly. The warm room behind her is welcome. The protagonist's window and the railing stubs are gone.
- About 55 % of the frame is still wall: the left 42 % and a strip on the right. It now has the same stained-plaster grain as KF01, with warm speckle.
- **The glowing thread comes out of the inside of her mouth.** It reads as a glowing straw or noodle she is sucking, not as a voice.
- The near hand lies palm-out on the rail with the fingers spread, like a wave or a hand on glass. The arm is long for the body.
- She sits on a purple blob (a pouf or a balloon skirt).
- The heavy black railing bars cage the lower third and run across her body.
- The room is flat brown and mustard boxes, and the books are five coloured blocks.

**KF20, the region at night (1:16.4).**
- The horizon is now flat and the sea small.
- The cloud reads as a real cumulus puff. It is bright, but it sits on the land as if parked, with no gap or shadow.
- The frame is darker and colder than A. The land median is 33 of 255 against A's 41, and the sea has lost A's sky colour.
- The land is a near-black slab under a uniform scatter of single white dots. That reads as a starfield or sensor noise, and it is not grown along roads.
- Straight white lines join the cities: a node graph.
- A dim maroon line runs beside a white one from the left station and crosses it before the central city (crop `/tmp/rv/kf20_left.png`). White lines also pass through the cloud.
- The left power station is cut by the left frame edge (x about 0-40), outside action-safe. The plumes are small grey wisps.
- The far coastline is stair-stepped (x 1150-1350, y 290-450).
- Nothing says **industrial** or **multiplied**.

**Moving test (60 frames, 2.0 s, 30 fps).**
- A steady, smooth pull-back with a slight rise and turn. The text slides with the world.
- The text's x-step is a constant 3-4 px a frame and its em falls evenly by 0.3-0.5 px a frame: no stop-start.
- No visible shimmer on the skyline lights or the water.
- In frames 1-27 the top of the "h" and the "?" touch the bright horizon band and the white thread.
- The beads slide along their threads like a cable car. That is clearer in motion than in a still, but they still read as fairy lights.

## 2. Measured checks (my own, on the PNGs and the decoded mp4)

The method follows `pkit_measure` (core median, ring 2-6 px out at its 95th percentile). The mask is my own (cream hue test). Em is derived independently from the measured x-height and Lora SemiBold's metrics (xHeight 500/1000).

| Item | KF01 | KF02 still | KF12 | Moving test (60 frames) | Limit | Result |
|---|---|---|---|---|---|---|
| Em (my x-height method) | 72 px | 76 px | 72 px | 72-94 px (PNG), 72-92 px (mp4) | ≥ 63 | pass (proof claims 67.6-90.2; consistent) |
| Contrast, ring p95 | 10.9:1 | 5.47:1 | 5.24:1 | min 5.09:1 (PNG), 5.04:1 (mp4) | ≥ 4.5 | pass |
| Contrast, ring p99 (stricter, for information) | 9.7 | 4.49 | 4.96 | min 1.78 (frame 19); under 4.5 on 49 of 60 frames | none set | local collisions (see note) |
| Halo (ring median / outer band) | 0.98 | 0.94 | 0.98 | 0.91-1.00 | no halo | pass |
| Title-safe (ink box inside 96-1824 × 54-1026) | yes | yes | yes | all 60 | inside | pass |
| Render time (`frames/kf02/times.json`, 60 entries) | | | | mean 15.27 s, max 18.0 s, min 12.5 s | ≤ 25 s mean | pass (matches `moving_test.json`) |
| Skyline speck energy, frame step | | | | mean 1.1 %, max 4.3 %; second difference max 2.3 % | no shimmer | pass |
| Sky top band, frame step | | | | 0.02 8-bit levels | no flicker | pass |
| River and quay high-pass energy, frame step | | | | mean 0.5 %, max 1.7 % | no flicker | pass |
| Camera path | | | | text x-step 3-4 px/frame, em step -0.3 to -0.5 px/frame | continuous | pass |

**Note on the p99 figures.** The agreed rule (p95) passes everywhere. The p99 failures are real small collisions, all of them visible:
- lit windows touching the "b" in KF02
- dormers between "r" and "m"
- in move frames 1-27, the "h" ascender on the bright horizon and the white thread passing close to the "?"

They are not a halo and not a rule fail. They are a quiet-stage fail behind must-read text, and they get fixed in layout (section 7).

## 3. The seven lock conditions

| # | Condition | Status | Evidence |
|---|---|---|---|
| 1 | Lit faces where the story acts; bodies fixed; phone a phone | **Partly** | <ul><li>**Met:** faces read at 390 px in KF01 and KF12. The phone is a phone (about 30x70 px, lit edge). Hands have fingers, the elbow bends.</li><li>**Not met:**<ul><li>KF01's "screen key" is invisible: a black laptop, no cool light on the face, hands or desk.</li><li>No cast shadows on the faces (the proof admits it).</li><li>KF12's hand is palm-out on the rail, the arm is long and the skirt is a blob.</li><li>The thread leaves from inside the mouth.</li></ul></li></ul> |
| 2 | Baked surface skin on near hero surfaces and rooms; KF12 wall not a flat plane over 45 % | **Partly** | <ul><li>**Met:**<ul><li>KF02's block (brick, stone, mansard) is the best surface in the set.</li><li>Wall grain measured (proof: fine 1.4-2.0 %, mid 3.0-4.3 %).</li></ul></li><li>**Not met:**<ul><li>The plaster reads as stains and orange speckle, not soft paint (`/tmp/rv/kf01_wall.png`).</li><li>KF12's wall still covers about 55 % of the frame: textured, but still a single plane with no design.</li><li>The rooms (KF01, KF12) are flat-colour boxes, though the condition named the rooms.</li></ul></li></ul> |
| 3 | One cloud: pouched base, motes fade before it, no underglow, fewer larger forms, locked size, KF20 ≥ 60 px | **Partly** | <ul><li>**Met:**<ul><li>No saucer.</li><li>A sky gap under the pouches.</li><li>No orange underglow.</li><li>One cached mesh.</li><li>KF20 129 px (6.7 % of width).</li></ul></li><li>**Not met in look:** the merged level set reads as dough, putty or a brain, with small warts on the crown and a hard rim. A general audience will not call it a cloud in KF02, the frame where it is introduced.</li></ul> |
| 4 | Rising flow reads as rising in a still; narrows into the base; sources in frame; her thread joins; no crossings | **Partly** | <ul><li>**Met:**<ul><li>Arcs rise and narrow into the base.</li><li>No crossings on KF02 or across the move (checked by eye at frames 1, 30, 60).</li><li>Tokens are world-anchored: their speck energy stays steady.</li></ul></li><li>**Not met:**<ul><li>The direction of travel can't be read in a still: beads on a continuous thread read as fairy lights.</li><li>The sources show as streams touching rooftops, not as lit windows.</li><li>Her stream is a different object (a white tube with a hook).</li><li>Nine strings misread line 2's immense volume.</li><li>KF20's dim maroon line crosses a white line.</li></ul></li></ul> |
| 5 | Framing: KF12 dead wall cut; KF20 flat horizon, sea ≤ 20 %, says "industrial"; KF02 designed facade, 3 tower types | **Partly** | <ul><li>**Met:**<ul><li>KF12's protagonist is out and the stubs are gone.</li><li>KF20 horizon flat, sea 16.5 %.</li><li>KF02 facade and towers.</li></ul></li><li>**Not met:**<ul><li>KF12's dead wall was not cut (about 55 %).</li><li>KF20 does not say industrial: tiny plumes, and the left station is clipped by the frame edge.</li><li>KF01 (the new face frame) has the same dead-wall fault.</li></ul></li></ul> |
| 6 | Moving test: 60 frames 1080p, blur, baked skin, lit-face figure, mean ≤ 25 s; no shimmer or flicker; lights ≥ 2 px | **Met, with a gap** | <ul><li>Verified 15.27 s mean, 18.0 s max. My shimmer and flicker figures are low (table above).</li><li>**Gaps:**<ul><li>The tested shot is a 2-second slide on KF02. The riskiest move, the KF20 depth move with 2.3 px lights and the "multiplied" wave, has not been rendered moving.</li><li>The lit-face figure is barely in frame in the KF02 test.</li></ul></li></ul> |
| 7 | Type ≥ 63 px em, title-safe, ≥ 4.5:1 on every frame, no halo; threads ≥ 8 px | **Met** | <ul><li>Section 2: em 72-94 px, contrast min 5.04:1 (mp4), halo 0.91-1.00, all title-safe. The threads are about 8 px.</li><li>Carry the p99 collisions into layout as a quiet-stage rule.</li></ul> |

**Summary:** one met, one met with a gap, five partly. The fresh-reviewer bar (≥ 6 each) is not met.

## 4. Frame scores (0-10)

| Frame | Score | Works | Misreads a normal viewer will have | Exact fixes |
|---|---|---|---|---|
| **P_KF01** | **5** | <ul><li>A likeable face.</li><li>The story is clear in one look.</li><li>A warm lamp.</li><li>The type reads at 390 px.</li></ul> | <ul><li>"A small window in a big dirty wall."</li><li>"Why is the laptop a black hole?"</li><li>The desk pokes through the wall.</li><li>An earmuff in her hair.</li></ul> | <ul><li>Reframe so the window and room fill at least 60 % of the width, with her head about 260-300 px. Or keep the lens and bring the building corner and the dusk sky in on the left, so no wall area exceeds 30 %.</li><li>Give the laptop a lit screen bezel and keyboard glow, with cool spill on her face, hands and desk.</li><li>Shorten the desk inside the reveal.</li><li>Remove the hair lump.</li><li>Warm the left jamb to match the room, or motivate the cool strip with visible sky.</li></ul> |
| **P_KF02** | **5.5** | <ul><li>The designed brick block.</li><li>The river lead-in.</li><li>Three tower types.</li><li>Rising arcs.</li><li>No saucer.</li><li>Air and depth.</li></ul> | <ul><li>"A lilac brain or dough over the city."</li><li>"Fairy lights strung from it."</li><li>"A small trickle", for 3.2 quadrillion.</li><li>"A white cable with a hook."</li><li>Caption over a busy roofline.</li></ul> | <ul><li>The cloud per G1.</li><li>Streams: about 30-50 thin streams from lit windows across the visible city, with the nine heroes brighter. Drop the continuous thread between beads, or take it to 15 % opacity, and give each token a tapered tail pointing back to its source.</li><li>Her line: the same gold-token language leaving the text's end, rising on the left side of the glyphs. No hook, and not across a tower.</li><li>Put the caption on the dark mansard mass. No lit window within 16 px of any glyph; mask the windows under the text box.</li><li>Trees get a lighter crown rim and a varied silhouette.</li><li>Push the sky a step bluer above the cloud to separate it.</li></ul> |
| **P_KF12** | **5.5** | <ul><li>The face, phone and voice-to-text idea are instant.</li><li>A warm room.</li><li>The staging errors of round 3 and A are solved.</li></ul> | <ul><li>"She is sucking a glowing straw."</li><li>"Waving at us."</li><li>"Sitting on a beanbag."</li><li>"Half the picture is a stained wall."</li><li>Caged by bars.</li></ul> | <ul><li>Start the thread 30-40 px in front of the lips as a tapered breath that thickens into the 8 px line.</li><li>Crop or choose a longer lens so the wall is at most 30 %. Or design the left wall: a neighbouring shuttered window, a plant, a string course, with the text above it.</li><li>Rail bars a mid value with a sky rim, about 20 % thinner.</li><li>Hand palm-down, gripping the rail.</li><li>Upper arm 15 % shorter.</li><li>Replace the pouf blob with legs and a stool, or crop it below the rail.</li><li>Room: a lamp, a framed picture, books with spines.</li></ul> |
| **P_KF20** | **4.5** | <ul><li>Flat horizon.</li><li>Little sea.</li><li>Soft lights.</li><li>The cloud reads as a cloud.</li></ul> | <ul><li>"A star map or noise on black."</li><li>"A network diagram."</li><li>"What is cut off on the left?"</li><li>"A cloud parked on the ground."</li><li>Nothing about industry.</li></ul> | <ul><li>Restore A's value and colour: land median about 40-45, the sea holding the sky colour.</li><li>Move the camera or aim so the left station sits at least 10 % inside the frame.</li><li>Make the plumes 3-4x larger, lit from below by the station: the "industrial" read.</li><li>Run the web along roads and corridors as gently curved, dimmer lines. Remove the parallel maroon line or keep it from crossing. No line through the cloud.</li><li>Put rural lights along roads and villages instead of uniform scatter (the 1 % randomness rule).</li><li>Raise the coast mask's resolution to remove the steps.</li><li>Lift the cloud with a visible gap and a faint moonlit shadow on the land.</li></ul> |

**Mean 5.1.** That is no better than direction A's 5.2: KF02 and KF12 gained and KF20 lost. None reaches 6, none 7.

## 5. Moving test

- **Motion:** continuous and even (constant per-frame steps), with no stop-start, and motion blur on the tokens looks natural. Two seconds is too short to judge the choreography; it proves only cost and stability.
- **Shimmer:** none visible. The measures agree with the proof: speck energy step 1.1 % mean, 4.3 % max; water 0.5 %; sky 0.02 levels.
- **Readability:** passes the rule on every frame (5.04:1 minimum on the decoded mp4). In frames 1-27 the "h" ascender and the "?" touch the bright horizon and the white thread. The text shrinks 22 % in 2 s while the city barely moves, so it reads as the caption backing away from us rather than sitting in the world. On the real move, keep the em change under about 10 % a second.
- **Untested:** the KF20 region move (the 2.3 px lights in depth and the wave on "multiplied"), and a shot where the lit-face figure is large in frame.

## 6. Against direction study A (same three frames)

| KF | A (last review) | Proof (this review) | Change |
|---|---|---|---|
| 02 | 5 | 5.5 | <ul><li>**Better:** rain becomes rising arcs, no saucer, designed facade, tower types.</li><li>**Worse:** the cloud went from popcorn to dough.</li></ul> |
| 12 | 5 | 5.5 | <ul><li>**Better:** a face, a phone, the warm room; no crop or stubs.</li><li>**Same:** the dead wall, now speckled.</li><li>**New faults:** the mouth straw and the hand.</li></ul> |
| 20 | 5.5 | 4.5 | <ul><li>**Better:** the horizon and the sea.</li><li>**Worse:** colder, near-black land, node-graph lines, a clipped station, a crossing line, still nothing industrial.</li></ul> |

Most of the gain is again staging. The new surface skin adds texture but not appeal: the stained plaster works against the soft look the client asked for.

## 7. Verdict and fixes

**FIX.** Rebuild nothing yet. Re-render P_KF01, P_KF02, P_KF12 and P_KF20 with the fixes below, then send them to a fresh reviewer again.

Global fixes (they carry into all 36 frames):
- **G1, the cloud.**
  - Rebuild the surface from 5-7 large cauliflower masses. Remove every crown lobe under about 8 % of the cloud's width.
  - Shade it with a soft wrap and a translucent fresnel edge, with no specular-looking rim. Keep a clear value step from the lit crown to the cool underside.
  - Gate: it must read as a cumulus to a cold viewer at 1080, 390 and 64 px. Show it side by side with KF20's version, which already reads.
- **G2, the walls.**
  - Remove the orange fleck layer and halve the fine-grain amplitude.
  - Carry the wall with large soft value shifts (window spill, corner AO, sky gradient) and designed elements (string courses, shutters, a drainpipe, a neighbour's window, a plant).
  - No single plain surface over 30 % of a frame.
- **G3, the rooms.** Each room gets three or four props with form and light (a lamp, a picture, book spines, a chair back), not flat boxes.
- **G4, the figures.**
  - Cast-shadow terms in the lamp shader (nose, hair on the forehead, hand on the cheek).
  - Motivated screen spill.
  - Gripping hands, arm lengths in proportion.
  - A voice or text thread never starts inside a mouth.
- **G5, the streams.**
  - The volume must match the number the line says (KF02: tens of streams, not nine).
  - Tokens are tapered streaks without a visible connecting thread.
  - Her words use the same token language as the rest.
  - The no-crossing check runs on every line in every frame, KF20's web included.
- **G6, the quiet stage behind text.** No lit window, dormer, horizon glow or thread within 16 px of any glyph on any frame. Add the p99 ring check (≥ 4.5:1) as a warning in the type gate.
- **G7, the colour script.** Break the all-lilac look: a bluer dusk outside the warm rooms, A's sky-coloured sea at night, and the warm end. Check value variety across the 36-frame strip before render.
- **G8, a second moving test** on the KF20 region move with the wave, 60 frames.

Frame fixes: as listed in section 4.

## 8. Estimate for the 36-frame set

| State | Our calibrated scale | Likely client score |
|---|---|---|
| 36 frames rebuilt in this proof's look as it stands | about 40-46/100 (frames 4.5-5.5) | about 30-40 |
| With G1-G8 and the frame fixes landed and confirmed on these four frames | about 50-55/100 (best frames 6-6.5: KF02, KF20, the face frames) | about 38-48 |
| Above that | Animator-level posing and faces, a designed city kit and paint-over keys before build (unchanged from the last review). Not reachable by this direction alone, and nowhere near SAND without seeing SAND. | |

Evidence crops: `/tmp/rv/kf01_desk.png`, `/tmp/rv/kf01_wall.png`, `/tmp/rv/kf01_fig.png`, `/tmp/rv/kf02_streams.png`, `/tmp/rv/kf02_ribbon.png`, `/tmp/rv/kf02_hb.png`, `/tmp/rv/kf02_me.png`, `/tmp/rv/kf12_face.png`, `/tmp/rv/kf12_rail.png`, `/tmp/rv/kf20_left.png`, `/tmp/rv/kf20_right.png`, `/tmp/rv/f19_text.png`, `/tmp/rv/token_track.png`, `/tmp/rv/skyline_strip.png`, `/tmp/rv/mt_sheet.jpg`.
