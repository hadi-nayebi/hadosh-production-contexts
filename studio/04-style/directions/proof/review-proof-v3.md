# Review: style proof v3 (fresh art director / cinematographer)

Reviewer: fresh art director / cinematographer; did not build the proof or write earlier reviews. Date: 2026-12-30.
**Verdict: FIX, narrow and bounded (KF20 plus five kit faults), then GO to the 36 without another full proof round.**
Scores: KF01 6, KF02 6.5, KF12 6, KF20 5.5 (mean 6.0; v2 5.5). Bar: 6 each. Three of four meet it; KF20 misses by half a point.
Moving test: passes (continuous, real path, on budget, wave outward); the wave is shorter than the brief and the shimmer numbers do not reproduce (no visible blinking).

## 1. Cold read (written from the PNGs, the 480/390 copies, the sheet and the decoded moving test, before opening proof.md or either review)

**Proof sheet.** Four frames that now look like one film: soft dusk violet and peach, warm lamp-lit rooms, clay-toy people, one puffy cloud. Next to the client's "no style, no skin, no texture" note this is a real look. It still reads as a clean procedural render, not a hand-finished frame: smooth tubes, box props, uniform plastic shading.

**P_KF01, her at her window (0:00.8).**
- Story in one look: a girl types at night; a glowing line rises from the laptop to "hamburger near me?". The type is big, calm and cream on the warm wall. Reads at 390 px.
- The face is now cute and clean: a smooth bob, equal eyes, small nose, blush. A toy, not yet a character with acting.
- **The laptop reads backwards.** We see the lid's back, but the screen's light pools on the desk on our side of the lid, and her face is lit warm by the lamp, not by the screen. The eye says "the screen faces us".
- Arms are stuffed tubes. Her far arm runs out left behind the lid with no hand; both hands seem to sit together at the right corner of the base.
- The painting has wavy horizontal ripple bands across the canvas at full size (`/tmp/rv3/k01_mid.png`): reads as a moire or render artefact.
- The two folded shutters fill about 45 % of the width. They are no longer empty plaster, but they are large, cool, low-detail planes (a Z-braced barn-door leaf on the right, mottled mauve stone on the left with two thin orange slits). The window and room are still the small part of the picture.
- Lamp shade has a dark cap on top that reads as a lid.

**P_KF02, the city, the cloud, "hamburger near me?" (0:05.6).**
- Still the most cinematic frame: river lead-in with lamp reflections, haze, dome and spire, three tower types, a soft violet-to-peach sky.
- The cloud is huge (about a third of the width) and reads instantly as "a cloud". But it is opaque and solid: a clay or meringue sculpture with a shiny skin and dark purple crevices, more brain/cauliflower than vapour. The underside is now rounded, no plate.
- **The left half of the flow reads as a firework or sparkler spray**: hundreds of short comet dashes arcing out of the cloud over the horizon, overlapping each other in the picture. Direction cannot be read in the still; the dashes look like they fly out and fall.
- One dotted chain runs from her roof beside the "h" up to the cloud: her words rising. It reads.
- The caption lies on the slate roof, tilted; clean and readable, but "text painted on a roof" more than her question.
- The near block is a realistic brick-and-slate photo texture (balcony, dormers, small windows) beside cartoon towers, a toy cloud and grey blob trees: two levels of realism in one frame.
- Street trees: blue-grey lumps, read as rocks or snow piles.
- Right half: towers and roofs read as a skyline; left half: roofs run flat to the horizon.

**P_KF12, the balcony, "Running late." (0:46.0).**
- Instant idea: a woman on the phone; a glowing line from her mouth to "Running late." on the shutter.
- Bigger figure now (head about 240 px). She is warm, friendly, a toy. Phone hand works.
- **The line reads as a laser or a wire from her mouth**: one hard, bright, constant-width stroke crossing the whole frame. Not breath, not voice.
- The wardrobe is a big dark-brown rectangle directly behind her head; the bun merges into it.
- The rail is a flat dark-blue bar across the bottom, cut at the left with a thin wedge end; it reads as an object stuck on the picture.
- The painting has the same ripple bands as KF01. Books are boxes with a band.
- Left 35 % is still shutter and pillar: now boards and a brace, so it is designed, but it is a large, dark, low-interest area carrying only the words.

**P_KF20, the region at night (1:16.4).**
- A night coast from high up: dark land, a lighter violet sea, two power stations with billowing warm steam, an orange line along the road between them, towns as white dot clusters. Soft sky. Calm.
- It now says "industry" (chimneys and steam). It does not say "multiplied" in a still.
- The electron line runs **station to station**: no clear source and destination.
- The little cloud (about 110 px) is a hard, opaque, lit puff floating over the sea next to the right station; it casts a dark blob shadow on the land. Reads as a sticker.
- The right plume's top ends in a hard straight edge (a volume domain cut) at full size (`/tmp/rv3/k20_right.png`).
- The lower 40 % is still mostly flat dark navy: a big dead area. A thick blue curve at the bottom reads as a stray stroke.
- Distant coast is jagged noise; near bay is smooth: two drawing styles.

**Moving test (60 frames, 2.0 s).**
- The camera now visibly moves: a lateral sweep and slight dive; the right station and cloud slide out of the right edge, the left station grows. Motion is smooth with no visible hitch.
- The electron line warms up along the road in the first half: it reads as the lines lighting up, roughly outward, but brief.
- No obvious shimmer or flicker to the eye at 1080p; light dots stay steady.
- The frame is very dark for most of its area; on a phone it would be a navy screen with dots.

## 2. Own measurements (scripts in /tmp/rv3/s/)

**Type** (`mtype.py`, `xh.py`, `allcrops.py`: cream-glyph mask, core median relative luminance vs the 95th/99th percentile of a ring 2-6 px out; halo = ring median / band 10-16 px; em = measured x-band x 2, Lora x-height 0.5 em, so it slightly over-reads by the anti-aliased rows):

| Shot | Em (mine) | Ratio p95 | Ratio p99 | Halo | Ink box | Title-safe (96-1824 x 54-1026) | Result |
|---|---|---|---|---|---|---|---|
| KF01 still | 72 px both lines | 5.73 | 5.38 | 1.02 | 678-1042 x 179-319 | inside | pass |
| KF01, 60 crops | 68-74 | 5.65-5.73 | >= 5.08 | 1.00-1.02 | | | pass |
| KF02 still (de-rotated 8 deg) | 76 px | 8.17 | 7.24 | 1.01 | 1061-1786 x 884-963 | inside (38 px from right edge) | pass |
| KF02, 60 crops | (tilt varies, em not re-measured) | 8.12-8.22 | >= 7.60 | 1.04-1.05 | builder: right edge 1808 on frame 1 | inside by 16 px | pass |
| KF12 still | 68 px both lines | 9.21 | 8.75 | 1.01 | 183-446 x 151-282 | inside | pass |
| KF12, 60 crops | 66-68 | 9.20-9.31 | >= 7.74 | 1.01-1.02 | | | pass (thinnest em margin: about 3 px) |

The builder's type figures reproduce. No halo or glow ring visible at 3x. Text to nearest thread: KF01 about 36 px; KF12 about 35 px; KF02 her bead chain passes about 60 px left of the "h".

**Moving test 3** (decoded mp4 into /tmp/rv3/mt; PNGs in frames/kf20 and kf20_control):

| Item | Measured (mine) | Builder | Verdict |
|---|---|---|---|
| Render time (frames/kf20/times.json, 60 entries) | mean 13.99 s, max 18.12, min 10.54 | same | verified, budget 25 s |
| Camera visibly moves | horizon row 248 -> 399 smoothly (1-6 px/frame, one 0 at the apex frame 30); feature-tracked median image speed 156-382 px/s, never below 156 | ground p95 316 px/s mean | verified: the move is real and continuous; the velocity curve is smooth (largest frame-to-frame change 45 px/s) |
| Path / film times | build.json: f1 t 75.40 ... per-frame camera, lens 32.4 -> 30 mm, key at 76.4 | layout keys3 KF19->KF21 | consistent; I did not re-derive the layout path itself |
| Speed at the end of the clip | p95 feature speed rises to 945-1540 px/s on frames 55-60 (30-50 px/frame); towns smear into dash streaks | p95 734 (max 1600) | verified. Flag for layout: the dive into KF21 whips the near field |
| Words | "multiplied" film 75.85-76.37, "power," 77.50-77.84 (take01 + 1.600 s offset, `scripts/plan_checks/v8_times.py`) | same | verified |
| Wave, warm lines (held camera, frames/kf20_control) | 10 % at 76.07, 90 % at 76.43 (11 frames), largest step 17.5 %; first-on time by distance from the stations: 0-150 px 76.03, 150-300 px 76.37 median, 300-800 px 76.27-76.30 | 76.03 -> 76.43, 12 frames | verified: it does run outward from the stations, starts 0.18 s after "multiplied" begins and is done just after it ends. Visible travel about 10-12 frames: still under the brief's 15-20 |
| Near band 700-1080 | light energy 10-90 % in 3 frames (76.33-76.43), largest step 30 % | not reported | the bottom-right road towns pop rather than ripple |
| Far towns | energy 10 % 76.90, 90 % 77.20 (9 frames), largest step 11.4 % | 77.00-77.27, step 10.2 % | verified within tolerance; done before "power," ends |
| Shimmer | by eye at 2x on frames 44-51 (`/tmp/rv3/flick_strip.png`): no blinking, lights stretch smoothly into blur streaks. Tracked-light measure (LK tracking, 11x11 flux, 2nd difference over time / mean): median 4.3-5.5 %, p90 15-20 %. Held-camera control frames are bit-identical (fixed seed), so they give no noise floor | median 2.0 %, p90 9.8 % | **not reproduced**: my numbers are about 2x the builder's (my tracker and blur leakage inflate them, so neither method is trustworthy). The eye check passes. Gate it on a 720p encode viewed at phone size, not on either number |

## 3. review-proof-v2 fixes: done / partly / not

| v2 fix | Status | Evidence in v3 |
|---|---|---|
| 1 Head: clean hairline, mirrored eyes, smaller nose, bob to the jaw, no earmuff lobe, ear hidden | **Done** | KF01 face is clean and cute (`/tmp/rv3/k01_mid.png`); no lobe, no ear knob, eyes match; the biggest single gain in the set |
| 1 Skin warm, screen as the visible key | **Partly** | skin warmer; but her face reads lamp-lit and the screen's spill pools on the desk on the camera side of the lid, so the laptop reads as facing us (`/tmp/rv3/k01_lap.png`) |
| 1 Hands: fingers on the keys, far forearm visible | **Not** | both hands are two pale bread-roll blobs at the right of the base; no fingers read; the far arm still vanishes behind the lid |
| 1 Same rules on the neighbour | **Done** | KF12 face clean, phone hand reads |
| 2 Cloud floor: no plate, pouches, translucent outline, graded | **Done (floor)** | no flat disc at any size; the outline is still hard and the whole cloud is an opaque, slightly glossy clay mass (new note, not a v2 item) |
| 2 >= 40 px sky between floor and any roof | **Done** | 104 px (builder); the tower is moved off the cloud |
| 3 Plaster back in band, no flecks | **Partly** | in band on KF12 by the builder's numbers; but in KF01 the flanks became shutters, so plaster barely shows; the left KF01 stone surround reads blotchy-mottled at full size (`/tmp/rv3/k01_left.png`), close to "stained" again |
| 3 No plain surface over 25 %; real boards on KF12 shutter; KF01 right flank designed | **Done, new misread** | boards, joints and Z-braces everywhere; but on KF01 the two folded leaves are pale, cool and washed (they read as fog or a ghost overlay) and the Z-brace barn-door look is rustic, not a city apartment |
| 4 KF20 station forms, broken steam | **Done, one artefact** | three stacks, halls, billowing steam lit from below; the right plume's top ends in a hard straight edge (volume domain clipped, `/tmp/rv3/k20_right.png`) |
| 4 KF20 organic towns | **Done** | no square lattices |
| 4 KF20 relief, rivers, rail in the lower 40 % | **Partly** | faint relief and a thin grey rail read at full size only; a thick blue curve at the bottom reads as a stray stroke; at 390 px the lower half is still a navy field |
| 4 KF20 single power strokes | **Done** | one warm stroke per line; but the main stroke runs station-to-station, so its source and destination are unclear |
| 4 KF20 cloud lifted with a gap, moonlit rim | **Done, new misread** | gap and rim present; the cloud now hangs over the sea as a hard, lit puff with a dark blob shadow: a sticker |
| 5 Sources visible, steep first rise | **Partly** | quay lamps at the left foot of the spray read as sources at full size; the mid-ground heroes are just under the horizon; the left spray still reads as a sparkler/firework fan |
| 5 Her words in the crowd's streak shape, off the tower | **Done** | dashed chain from her roof to the cloud, clear of the tower |
| 5b Trees +15 L, rim, varied | **Partly** | lighter, three shapes; still read as grey-blue rocks or snow piles |
| 6 KF12 floating bars and ghost bracket | **Done** | gone |
| 6 KF12 lamp and books clear of the jamb | **Done** | |
| 6 KF12 head >= 200 px | **Done** | about 240 px |
| 6 KF12 thread from in front of the lips | **Done, new misread** | it leaves the lips, but it is one hard, bright, constant-width stroke across the frame: a laser or wire, not voice |
| 6 KF12 upper arm shorter | **Done** (builder) | not obviously wrong now |
| 6 KF01 cold jamb | **Done** | jamb leaf painted cream |
| 6 KF01 lid width and spot | **Done** | lid 240 px vs shoulders 250 px; no spot |
| 6 KF01 blockout pictures and chair | **Done, new artefact** | a painted landscape replaces the grey rectangle, but its canvas weave aliases into wavy ripple bands at 1080 (KF01 and KF12, `/tmp/rv3/k01_paint.png`) |
| 6 KF02 boulder trees | **Partly** | see 5b |
| 7 Moving test on the layout's real path and speed | **Done** | real, continuous, visible motion (section 2) |
| 7 Wave travels outward 15-20 frames | **Partly** | outward, yes; 10-12 frames |
| 7 Far towns no step over 15 % | **Done** | 11.4 % mine, 10.2 % builder |

**Tally (28 items):** 19 done (5 of them with a new misread or artefact), 8 partly, 1 not (hands).

## 4. Lock review (review-directions-v1): seven conditions and client rules

| # | Condition | Status | Why |
|---|---|---|---|
| 1 | Lit faces where the story acts; bodies fixed; phone a phone | **Mostly** | Both faces now read and appeal at 1080, 480 and 390. Hands are still blobs (KF01) and bodies stuffed tubes; the laptop's light reads backwards |
| 2 | Surface skin on near hero surfaces and rooms; no plain plane over 45 % | **Met, with a tone fault** | boards, plaster, brick, slate, painted props. KF01's leaves are washed-out and cool; KF01's left stone is blotchy |
| 3 | One cloud; pouched base; motes fade before it; locked size; KF20 >= 60 px | **Met** | 113 px in KF20; no plate. Material is opaque clay with a hard outline: soft in shape, not in edge |
| 4 | Rising flow reads as rising in a still; sources in frame; no crossings | **Partly** | her chain reads as rising; the crowd's left fan reads as a spray either way; sources only at full size. 0 crossings by the builder's centreline test, but the left fan's arcs overlap in the picture so densely that no single stream can be followed |
| 5 | Framing: KF12 dead wall; KF20 flat horizon, sea <= 20 %, industrial; KF02 facade, towers | **Mostly** | KF12 fixed; KF20 sea 13 %, flat horizon, now industrial; KF02 met. KF20 lower 40 % is still dead at phone size |
| 6 | Moving test: 60 frames, blur, <= 25 s, no shimmer, lights >= 2 px | **Met** | 13.99 s mean; real motion; no visible blinking (numbers unreproduced) |
| 7 | Type | **Met** | section 2 |

Client rules: soft look (yes, except the hard cloud outline and the KF12 laser line); skyline, not a sea of windows (KF02 right half yes; left half roofs run flat to the horizon); quiet stage behind text (yes on all three); token source a literal cloud parallel to a power station and electron stream (yes in KF20: two stations and the cloud share the frame; the electron stroke's source/destination reads poorly); streams with sources and destinations, never crossing (partly, see 4); every move continuous (moving test yes); type rule (yes); 1 % randomness (the proof's streams, towns and stations are rule-driven per proof.md; the left KF02 fan reads random even if it is not, which is what the client judges).

Caution carried from his own notes: the client once called out a "hamburger" tokenizer note as a sticker. "hamburger near me?" here is her typed question, inside the scene, which is different; keep it diegetic in every frame (rising from her screen, never a label beside an object).

## 5. Scores, misreads and exact fixes

Calibration: the client gave the previous key frames about 21/100 and the animatic visuals 10/100. 6 = the lock bar; 7 = I would show it to him without apology. Full size, checked at 480 and 390.

### P_KF01: 6 (v2 5.5)
- **Works:** the story in one look; a cute, clean face, the best character read yet; warm lamp-lit room inside a cool wall; calm big type; reads at 390.
- **Misreads:** "the laptop screen faces us" (spill pool on our side of the lid, her face lamp-lit); "two bread rolls on the keyboard"; "the picture is wobbling" (weave ripple); "she is in a barn" (rustic Z-brace leaves); "fog over the sides" (pale, washed leaves); the lamp shade's dark top reads as a lid.
- **Fixes:**
  1. Laptop light: remove the cool pool on the camera side; put the screen spill on her face, chin, sweater front and hands (cool, about 1.5x the lamp on that side), and a faint cool glow on the desk on her side only.
  2. Hands: visible fingers (4 per hand, separated) on the keyboard, both hands at the keyboard's centre, far forearm visible above the base.
  3. Painting: drop the weave or make its period at least 4 px on screen and its amplitude under 1 %; the ripple must be gone at 1080.
  4. Shutters: city-apartment shutters (louvred or panelled, no Z-brace), painted a mid, slightly warm value that sits in the dusk (not pale cool grey); keep them below about 35 % of the width together.
  5. Left stone: lower the mid-dab contrast until it reads as painted stone, not blotches; eye check at 1080.
  6. Lamp shade: no dark cap; a soft opening at the top.

### P_KF02: 6.5 (v2 6)
- **Works:** the strongest, most cinematic frame: river lead-in, haze, dome and spire, towers in three types, soft dusk; the cloud reads instantly; no plate, no tangency; her words chain into the cloud; calm caption.
- **Misreads:** "a firework or sparkler spray" (left fan); "a clay or meringue sculpture" (opaque glossy cloud with dark purple crevices and a hard outline); "rocks on the quay" (trees); "a photo-textured building in a cartoon" (near block's brick and slate realism against toy towers and cloud); left-half roofs run to the horizon as a sea of roofs.
- **Fixes:**
  1. Left fan: fewer, longer streams (about half), each one a readable path from a visible source (quay lamps, lit windows) to the base, with even spacing between neighbouring arcs on screen (no arc closer than about 12 px to another along its length); streak heads pointing to the cloud.
  2. Cloud skin: a 10-20 px soft fade at the silhouette, no specular sheen, crevices a warm-violet, not dark purple (at most 25 % darker than the lit lobes).
  3. Near block: soften its texture contrast about 30 % and simplify the window detail so it sits in the same toy-painterly language as the towers.
  4. Trees: darker trunks visible, crowns as clustered soft forms with a warm top light; not pale blue-grey.
  5. Left half: one or two more silhouette landmarks or tower clusters on the far left horizon so the skyline continues.

### P_KF12: 6 (v2 5.5)
- **Works:** instant idea; a friendly, readable face at a good size; phone hand; lamp, books, cupboard; designed shutter; type at 9:1.
- **Misreads:** "a laser beam from her mouth"; "her head disappears into the wardrobe" (bun on the dark cupboard); "a blue bar stuck on the picture" (flat rail with a wedge end); "the picture is wobbling" (weave).
- **Fixes:**
  1. Voice line: taper (2-3 px at the lips widening to about 8 px), soft glow falloff, a gentle wave in its first 60-80 px (sound) that straightens into the rise; or break it into the same token beads as KF02 for one token language across the film.
  2. Separate head from cupboard: a warm rim on hair and bun from the lamp, or shift the cupboard so the head sits against the lighter wall.
  3. Rail: a round-section rail with a sky rim and at least two balusters visible below it, or crop the rail out; no wedge end.
  4. Painting: as KF01 fix 3.

### P_KF20: 5.5 (v2 5)
- **Works:** it now says industry: two stations with stacks and billowing warm steam; organic towns; one warm stroke per line; soft sky; flat horizon; sea 13 %.
- **Misreads:** "a sticker cloud" (hard, opaque, lit puff with a blob shadow); "a cut-off plume" (domain clip); "a stray blue stroke" (thick curve bottom centre-right); "a line between two power plants" (station-to-station stroke: where does the power go?); "a navy screen with dots" at 390 px; far coast jagged vs near coast smooth.
- **Fixes:**
  1. Plume: enlarge the smoke domain or fade density to zero before the domain edge; no straight edge anywhere.
  2. Electron streams: each line starts at a station and ends at towns (branching outward), never station to station; the wave visibly leaves each station.
  3. Lower 40 %: lift the near land two or three levels with a soft moonlit grade or a broad river catching the sky, so the lower half reads at 390 px; delete or thin the thick blue curve (if it is a river, give it a source and mouth and sky-reflection value).
  4. Cloud: the KF02 skin fix (soft edge, no sheen), cooler moonlit body at lower contrast so it sits in the night, shadow softened by 3x.
  5. Far coast: the same smooth signed-distance drawing as the near bay.
  6. Phone read: check at 390 px that the two plumes, the warm web and the cloud all read.

## 6. Moving test verdict: PASS (with two notes for layout)

- Real, visible, continuous motion on the layout's KF19 -> KF21 path; smooth velocity (no move-stop-move, image speed never under 156 px/s); horizon moves smoothly; render 13.99 s mean, verified.
- The wave runs outward from the stations, starting on "multiplied" (0.18 s after onset) and done just after it: correct in time and direction. It lasts 10-12 frames, so it still reads more as "the lines light up" than as light running out. Stretch the front to 15-20 frames in the rebuild; the near (bottom) road towns must not pop in 3 frames.
- Shimmer: no visible blinking by eye; the builder's numbers do not reproduce with my method (mine about 2x higher). Gate the 36's region shots on a 720p H.264 encode watched at phone size.
- Layout note: the last 0.2 s of the clip whips the near field to 1000-1500 px/s (p95); towns become dash streaks. Check the dive into KF21 for that peak.

## 7. Verdict

**FIX, narrow and bounded, then GO.** Three frames meet the lock bar (6, 6.5, 6) and KF20 misses at 5.5. The rule says all four at 6, and KF20's faults (a clipped plume, a stray stroke, a dead lower half at phone size, a sticker cloud) are each objectively wrong and would repeat in every region frame. They are small and live in shared kits, so a full proof round is not needed:
1. Re-render **KF20** with section 5 fixes 1-5 (plume domain, outward electron streams, lower-40 % lift, cloud skin, coast).
2. Land five kit fixes that would otherwise multiply across the 36 (no re-render of the other three frames needed, a crop check is enough): painting weave aliasing; laptop screen light direction; voice-line taper and wave; cloud skin (soft edge, no sheen); KF12 rail form.
3. Then **GO**: a quick fresh check of KF20 alone (score >= 6) and the five crops; if they pass, rebuild all 36 key frames in this look without another proof round.

**Carry into the 36 and the layout:**
- all section 5 fixes as kit rules (hands with fingers; screen and phone light on faces; one token language decided and used everywhere; streams with readable source, path and destination and on-screen spacing >= 12 px; trees; near-block texture in the toy-painterly language; shutters as apartment shutters in a mid value);
- type: em >= 63 (aim 68+, KF12-type two-line layouts have only 3 px of margin), title-safe, >= 4.5:1 at p95, p99 as a warning, no halo, 16 px quiet stage;
- the colour script as landed (warm room in a cool wall; blue dusk; rose dusk; blue night);
- the cloud's height continuous through climbs and dives (proof.md doubt), and the KF02 slab tower re-sited in layout's G.TOWERS too;
- every region move: a moving test at layout speed, wave front 15-20 frames, far-band steps <= 15 %, and a 720p phone-size watch for shimmer;
- every frame checked at 390 px: the story object must read there (KF20 is the risk case);
- the client's camera notes on the animatic (angles, attention to detail) are a layout matter and are not fixed by this look; do the shot-by-shot camera pass before layout lock.

**What the 36-frame set could score:**

| State | Our calibrated scale | Likely client score |
|---|---|---|
| 36 rebuilt in v3's look as it stands (frames about 5.5-6.5) | about 55/100 | about 35-45 |
| With the section 7 fixes landed and the layout camera pass done (frames about 6-7; best: KF02-type city, sea, board, face frames) | about 60-65/100 | about 45-55 |
| Higher | needs animator-grade figures and posing (hands, cloth, expressions; the figures are still procedural puppets), and paint-over keys before build | |

Honest ceiling: this is a soft, coherent, lit, legible toy-painterly look, a large step from an animatic he scored 10/100. It is not yet at the level of a hand-finished film, and SAND itself has not been seen by me or by the builders, so no one should promise "SAND quality".

Evidence crops: `/tmp/rv3/k01_mid.png`, `/tmp/rv3/k01_left.png`, `/tmp/rv3/k01_lap.png`, `/tmp/rv3/k01_paint.png`, `/tmp/rv3/k02_spray2.png`, `/tmp/rv3/k02_cloud.png`, `/tmp/rv3/k02_text.png`, `/tmp/rv3/k12_face.png`, `/tmp/rv3/k20_right.png`, `/tmp/rv3/k20_left.png`, `/tmp/rv3/mt_sheet.png`, `/tmp/rv3/flick_strip.png`, `/tmp/rv3/v2v3.png`.
