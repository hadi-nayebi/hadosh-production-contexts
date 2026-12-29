# Style bible round 2: art director's review (fresh reviewer)

Date: 2026-12-28. I did not make the bible and did not write review-bible-v1. I looked at every sheet, the hero frame and
the moving test cold (section 0) before reading style-bible.md and review-bible-v1.md. Machine load during my work: 0.0-0.8
(no other render was running); I did not re-render anything, only measured. Evidence: `/tmp/rv2b/` (crops, masks,
`tm2.py` text meter, `val.py` value and chroma meter, all 60 moving-test frames).

## Verdict: FIX. Overall 38/100 (round 1: 32)

Round 2 is a real engineering step: the bake is real, the budget is measured on a moving shot, the value key is lifted,
there is a skyline, the far bank is no longer a window grid, and the hero word passes. It is not yet a look. Judged as a
frame from a finished general-audience animated film, it still reads as a procedural game-engine render with sponge
textures, and round 2 added a new dominant misread: **the token "deck" fills the sky with stacked flat grey slabs**, in
the hero frame, the city sheet and the moving test. The client asked for a literal cloud over the city; what the frames
show is an overcast ceiling of pancakes. The paint-over keys that would define "finished" are deferred for the second
round in a row, so every shader change is still aimed at our own renders. Calibrated to a client who scored the current
visuals 10/100 for "no style, no skin, or texture": he would now see skin and texture, but not yet style or appeal.

| Item | Score /10 |
|---|---|
| render-rule-test.jpg | 6 |
| reference-board.jpg | 3 |
| cloud-model-sheet.jpg | 4 (cell 6, deck 2) |
| character-sheet.jpg | 4 |
| city-sheet.jpg | 4 |
| colour-script.jpg | 5 |
| Hero frame (hero_v2.png) | 4 |
| Moving test (moving_test.mp4) | 3 |

**Top problems, in order:** (1) the deck: flat grey slab bases with hard rims and an orange smear, oppressive, not one
cloud; (2) no paint-over keys, so no target; (3) the moving test breaks the text rule for its whole length (1.7-2.2:1,
em 19-62 px for its first half) and uses the old puppet; (4) in the hero frame the protagonist is the least salient
thing on screen (L* 38.8, chroma 13 against a frame mean of 48.4 / 16) and reads as a boy, not "her"; (5) the east
facade's sponge texture (fine 8 %, mid 15 %) and the orange rim lines read as grime and neon strips; (6) characters
are stiff peg dolls with helmet hair; (7) the city is hard-edged flats in a row with metronome trees.

---

## 0. Cold read (written before reading any document)

**Hero frame.** A one-point street canyon at dusk. Left: a red brick block, white sashes, warm lit windows, a slate roof:
the most finished surface in the film. Right: a tan/ochre block whose plaster reads as **sponge-painted, stained
concrete or cork** at full size. Thin **orange lines under every string course and sill read as LED/neon strips**.
The sky is **stacked horizontal grey slabs with lit, lumpy rims**: pancakes, flying saucers, felt cut-outs, a stage
ceiling. A **smeared orange blob** in the deck reads as a fire or a lens smudge. Vanishing point: a pale tower with a
green cone and pastel low blocks with yellow window squares behind a wall: a painted backdrop flat. Lumpy green trees,
two lamps. A small figure (about a quarter of frame height), green jumper, navy trousers, short brown hair, phone in
hand, looking up: **reads as a boy or young man**, stiff, mannequin-like. "is it open?" in cream serif, turned to run
along the brick window rows: **reads as lettering on the wall** (a sign or graffiti). A faint row of tiny dots arcs from
the word toward the figure; at 390 px the dots vanish. Overall: SketchUp / mid-2000s game render with procedural
textures, not a painted storybook.

**render-rule-test.jpg.** An honest technical sheet: three moving-test frames, a per-frame time chart (wall mean 19.2 s,
budget line 25 s), an ablation list, the bake description and three lightmaps of the ochre building (paint, shadow, AO).
In the frames the word starts tiny at her head and grows as the camera pushes in; she is a different figure from the
hero (a bob). The painted lightmap shows diagonal hatched streaks in the windows (glass glints).

**reference-board.jpg.** Eight outside references as text and links only: no images. "Our targets" are our own renders
(the hero frame, a single cumulus, six identical heads, the riverfront under the deck). An 18-colour palette on an L*
strip. The single cumulus is the most appealing image on the board; it is not what the hero frame shows.

**cloud-model-sheet.jpg.** Side-on cell (good: a cumulus, cream top, calm base), three-quarter from below (base reads as
dough, glow pools as orange stains), contre-jour (fine), top from above (**popcorn / cauliflower / brain**, too busy),
underside straight up (**a grey potato or cookie with three orange stains**), the seed (a small honey cumulus, nice).
Row three: the deck from the street and looking up at 48 deg (**stacked flat grey slabs, pancake stacks, layered
felt**), the deck's edge from 4 km (a distant strip, fine). A rejected volume test (brown).

**character-sheet.jpg.** Nine figures on a sand plain: Playmobil / Mii family. Bowl-helmet hair with a hard rim, dot
eyes, blush, tube limbs, a visible kink where each sleeve meets the torso (shoulder pads on the orange, cream and blue
figures), sweaters with a **fuzzy, fleecy edge**, trousers as sacks with hip pouches, the coral woman's **skirt a bell
and legs dowels** with no knee or calf. Expressions: six near-identical heads; only "surprised" and "talk" differ at a
glance. Poses: readable, rigid (the pointing arm is a stick). The window room: a lit brown box in a stone wall; she is
about 20 px.

**city-sheet.jpg.** Top: a riverfront of gabled and mansard houses under the slab deck. **It reads as a skyline**:
roofs against sky, few windows, a spire, a dome. But the houses are flat-fronted boxes with hard edges, one tree in
front of each house at metronome spacing, and the deck takes 60 % of the panel as a heavy grey ceiling. Bottom: her
block (**a grid of windows**), the dome and clock tower **on an empty brown plain** with a bridge stub (asset viewer),
the power station across an empty plain with **orange strings dropping from a cut-off grey corner** (puppet strings,
zip lines). The plant-cloud parallel does not read.

**colour-script.jpg.** Nine smoothed keys; the smoothing makes them softer and more appealing than the raw renders.
Timecodes are out of order and overlap (0:00-0:40, then 0:10-0:25; 1:01-1:07 before 0:54-1:00). Night keys read as a
star chart or node graph; the lit-window key is a grey void with a brown square; the plant key is an empty plain. Act 1
in this sheet has a few small clouds in an open sky; the hero frame's Act 1 has a solid deck.

**Moving test (2 s, 60 frames).** Camera pushes in and pans left over one smooth ease-in/ease-out; she walks toward
camera; the word appears at her head at about 19 px em, rises and drifts left, passing behind/through the lamp post and
then over the pale tower; she ends cropped at the knees. Cream text over light sky and tower all the way: hard to read.
Motion itself is clean.

---

## 1. Per-sheet scores, what works, misreads, exact changes

### 1.1 render-rule-test.jpg: 6/10
**Works.** The render rule is now built as described: Cycles SHADOW/AO/EMIT bakes to UV lightmaps, one image lookup per
baked asset, decals and a shadow probe for the moving figure, no per-frame re-bakes. The moving test is timed frame by
frame on the shown set, and the two faults found by ablation (words layer rendering the whole scene; Alpha Over black)
are real catches. This closes review-v1 §3 a-c in kind.

**Faults.**
- The three frames shown fail the bible's own type rule (section 3 below): the sheet advertises a non-compliant shot.
- The figure in the test is the round-1 puppet, so "the timed build is the shown build" is false for the character.
- Skin measures still fail on the shown build: cobbles fine grain 7.9 % (rule 4 %, my measure on the hero, region
  600-1000 x 950-1060); the east facade at 1300-1420 x 380-560 measures **fine 8.0 %, mid 15.4 %** (rule fine 1.5-4 %,
  mid 3-8 %). The bible's "12.0 % / 4.0 %" hero figure for that facade is already over the mid limit.
- The b2 paint map's hatched window glints read as stripes on the glass in the hero frame.

**Changes.** (1) Re-run the moving test with bpeople2 walking and the word path of section 3. (2) Add a second timed
test on the worst shot type (section 5). (3) Re-author the plaster: dab scale up 2x, amplitude down until mid relief is
3-8 % and fine 1.5-4 % on the shaded east wall; cobbles as stated in the bible (wider, softer joints). (4) Replace the
hatched glints with one soft gradient per pane.

### 1.2 reference-board.jpg: 3/10
**Works.** The written "one quality we take from each" is specific and right (Spring's value grouping, Oga's quiet
stage, Wild Robot's simplify-inside-the-shape). The palette is cut to a working set with L* on a true strip.

**Faults.** A reference board with no pictures cannot show a target. The only images are our own renders, the things
under review, so the board is circular. "Our target: her expressions" shows six heads that differ in a mouth line.

**Changes.** Make the board out of the paint-over keys (section 6, step 2): four to six hand-painted frames over our
renders that show the finished edges, dabs, light, the cloud and her. Keep the links and text as captions.

### 1.3 cloud-model-sheet.jpg: 4/10 (cell 6, deck 2). Not lockable
**Works.** The single cell is close: side-on, contre-jour and the seed read as a soft cumulus with cream tops, a lavender
mid and a calm base, no dough or chips, closed meshes (0 boundary edges is a good discipline). One material, no
specular, honey only in pools. This is the best design work in the bible.

**Misreads.**
- Deck from the street and at 48 deg: **stacked pancakes / flat felt slabs / flying saucers**. Each near cell shows its
  flat base as a large uniform grey disc with a hard edge; the lit cumulus is only a thin rim on top.
- Deck honey pool: an **orange smear** (fire, smudge).
- Underside straight up: **a grey cookie or potato with three orange stains**.
- Three-quarter from below: base as dough; glow pools as bruises.
- Top from above: **popcorn / cauliflower / brain coral**, too many crest heads at equal contrast.
- The deck as a whole: **overcast**, heavy and grey. Against the client's "soft" and "a literal cloud", it fails twice:
  it is not soft, and it is not one cloud.

**Changes.**
1. **Design decision first (for the production lead too, since the plan says "deck"):** in Acts 1-3 the token source is
   **one hero cloud**: a single cumulus mass over the city, made of the side-on cell design at city scale (one
   silhouette, one tower, 3-5 joined cells, about one-third of the sky), with open dusk sky around it. That is the
   client's "literal cloud in the sky", the clean parallel to one power station, and it puts the brightest warm pixels
   where the story needs them. The deck exists only as Act 4's grown state.
2. **Never show a flat base as a flat grey disc.** From the street, bases are seen edge-on or at a low angle: give the
   foot band the pouches and a lit rim along its whole outline, step the base value up toward the edges (rim L* at least
   +12 over the base centre), and keep any cell nearer than 1 km off the camera's upward view in street shots.
3. **Act 4 deck:** a continuous soft ceiling of big lobes (5-8 per frame width) with painted sky openings, the base value
   stepped by distance, built from the cell material; no rows of discs, no lanes.
4. **Glow pools:** round, soft, centred inside a pouch, at most three per frame; delete the smeared pool.
5. **Top view:** cut crest-head contrast by half and the crest count by about 40 % so the big masses read first.
6. Lock the cloud only when the hero cloud over the city, seen from her street and from the far quay, passes at full size
   and at 390 px with none of the misreads above.

### 1.4 character-sheet.jpg: 4/10
**Works.** Hands now exist (palm, fingers, thumb) and read per pose. Skin reads as skin. Faces have the friendly family
look; the talk and surprised mouths now differ. Key poses pass the silhouette test. The window room now has depth (side
wall, shelf, picture, lamp) and no mullion near her.

**Misreads.**
- Hair: **bowl helmets** with a hard rim and two side tabs (the bible's own doubt agrees).
- Her (green jumper): **reads as a boy** in the line-up and in the hero frame; the hero figure's short crop and the
  moving test's bob are two different designs for one character.
- Shoulders: a **kink or pad** where the sleeve meets the torso on most figures.
- Cloth: jumper edges still **fuzzy / fleecy** at sheet size.
- Trousers: **sacks** with hip pouches, no knee.
- The coral woman: **bell skirt, dowel legs**.
- Bodies overall: **peg dolls / mannequins**; the curve of action is not visible; the pointing arm is a stick.
- Expressions: neutral, curious and focused are the same face; brows exist only on surprised.

**Changes.**
1. Her design fixed once: the brown bob with a soft fringe and side volume reaching the jaw, a slimmer neck and a
   rounder face. The same mesh in hero, test and sheets.
2. Hair: break the helmet rim with 2-3 locks crossing it (fringe, side, nape); the silhouette must not be a bowl at 150 px.
3. Shoulders: one continuous deltoid curve from neck to elbow; no step in the silhouette at any arm angle.
4. Cloth: fine grain on cloth 2 % or less, measured; no fibres on the silhouette.
5. Trousers taper from hip to ankle with a knee hint; no hip pouches. Skirt A-line with two folds; legs with calf shape.
6. Brows on every expression; a head tilt or turn for curious and focused; a real "focused" (lowered lids, brows in).
7. Add a walk (contact, down, passing, up) for her and a 600 px turnaround of her head and body.

### 1.5 city-sheet.jpg: 4/10
**Works.** The skyline panel exists and reads as a skyline: roof shapes against the sky, few warm window clusters, the
spire and the dome, no sea of windows. Designed sequences, not noise. The dome is now copper with ribs and a lantern.

**Misreads.**
- Riverfront: **stage flats in one plane**, hard box edges, no depth between rows; the soft corners the bible specifies
  cannot be seen.
- Trees: **one per house at metronome spacing**: mechanical (the opposite of randomness, and just as visible).
- Her block: **a grid of windows**.
- Landmarks: **asset viewer** (models on an empty plain, a bridge stub).
- Parallel panel: **puppet strings / zip lines** from a cut-off grey corner; the plant is far across an empty plain;
  the parallel does not read.
- The deck: as in 1.3, 60 % of the panel as a heavy ceiling.

**Changes.**
1. Under the hero cloud (1.3 step 1), re-render the skyline with at least two rooflines stepping back, the second hazed
   15-20 % so the city has depth.
2. Soft edges that read at this distance: corner radius at least 1 m on far rows, a 2-4 % value lift on bevels and roof
   ridges, the rim on crests.
3. Trees by a design rule tied to the street pattern (in pairs or groups at street mouths, gaps at landings).
4. Her block: fewer, deeper bays grouped in pairs, value grouping per floor, top-floor casements as the one feature.
5. Landmarks and plant in context (on the riverbank, in a street), never on a plain.
6. Parallel panel recomposed: plant left with its full stream (plant, pylons, posts, lamps), the hero cloud right fully in
   frame with its threads, one block between lit by both, both sources about equal in size.

### 1.6 colour-script.jpg: 5/10
**Works.** The acts now differ (every pair ΔE above 10), there is a value strip, and the smoothed keys are the most
appealing images in the bible: the smoothing shows what the renders are missing (simplified shapes inside each mass).

**Faults.**
- Timecodes out of order and overlapping: k1 0:00-0:40 and k2 0:10-0:25; k3 1:01-1:07 placed before k4 0:54-1:00.
- **No focal contrast.** The sheet's own numbers put focal L* within 8 of the frame mean in every key, and below the
  mean in k2 (48 vs 52), k7 (45 vs 48) and k9 (52 vs 55). That repeats the client's Dec 19 figure-ground complaint.
- Act 4 "warm dusk" is warmer than Act 1 by b* +5.3 only: not a visible step for an ending.
- Night land k5/k6 reads as a node graph; the window key k7 is a grey void; the plant key k3 is an empty plain; k9
  reuses k2's camera.
- Act 1 here has scattered small clouds; the hero's Act 1 has a deck. One of them is wrong.

**Changes.** (1) Order and de-overlap the timecodes. (2) In every key, the focal element at least 15 L* from its local
surround and the most saturated warm pixel in frame. (3) Act 4 b* at least +12 over Act 1. (4) Rebuild k3, k5-k7 and k9
from the paint-over keys. (5) Show the same sky design as the hero frame.

---

## 2. Hero frame: 4/10

**Works (round-1 changes that landed).** Mean L* 48.4 (my measure, same as the bible); contact shadow present; the lamp
clears her head; the far bank is soft planes with a few warm clusters; the brick wall is still the most finished surface.
**Must-read text passes**: my meter (`/tmp/rv2b/tm2.py`, cream mask within box 255-600 x 585-705): core L 0.902, ring
95th percentile 0.099, **6.4:1**; ring median 0.087 vs band 0.088 (no halo or patch); ink x 276-577, y 597-684, inside
title-safe. Em: 66.6 px by the camera geometry; the word's turn toward the wall foreshortens it to about 57 px of
equivalent width, so do not turn it further.

**Misreads and faults.**
- The deck (1.3): about 45 % of the frame of grey slabs and an orange smear. It is the loudest thing in the picture.
- **She is the least salient element**: her region L* 38.8, chroma 13.2 against frame 48.4 / 16.0; the top 2 % of
  luminance and of chroma are all in windows, cloud rims and the east wall's orange lines, none on her. At 390 px she
  is 45 px tall and her face is gone.
- She **reads as a boy** (1.4).
- The word **reads as lettering on the wall**: its baseline runs with the window rows, on the wall plane. The nine-mote
  trail back to her phone is about 6 px a mote and vanishes at 390 px, so the source is lost again.
- East wall: **sponge / grime / cork** (fine 8.0 %, mid 15.4 %).
- Orange rim lines under bands and sills: **neon strips**.
- Vanishing point: a backdrop flat behind a wall; the composition is a symmetrical canyon with nothing at its centre.

**Changes.**
1. New sky: the hero cloud (1.3) seen over the far end of the street, its glow pools the warm accent; open sky around it.
2. Make her the focal point: at least one-third of frame height, a lit rim or a lit patch of ground behind her so her
   silhouette has at least 15 L* contrast, and the jumper's chroma above the walls'.
3. Detach the word from the wall plane: face it to camera (at most 15 deg turn), place it in the air over the street
   with the shaded wall behind it, and make the trail 5-7 motes of at least 12 px on one arc from her phone.
4. East plaster re-authored (1.1 step 3); rim lines on bands and sills cut to a soft lift no brighter than the lit plaster.
5. Close the vanishing point: the far bank continues to the street end (no wall cutting it), the tower partly behind the
   cloud's foot, so the eye travels from her to the word to the cloud.

## 3. Moving test: 3/10

**Works.** One continuous ease-in/ease-out move with no pops: frame-to-frame mean difference rises smoothly from 0.26 to
3.72 and back to 0.54, max/median 1.18. The baked set holds still in motion (no swimming). Motion blur is on. The timing
is per frame on the shown set.

**Faults (measured, `/tmp/rv2b/tm2.py` on frames 1, 15, 30, 45, 60).**

| Frame | Ink box | Em (width / 5.27, calibrated on the hero) | Ring contrast | Rule |
|---|---|---|---|---|
| 1 | x 1109-1209, y 764-789 | about 19 px | 1.72:1 | fail size and contrast |
| 15 | x 992-1229 | about 45 px | 1.77:1 | fail both |
| 30 | x 852-1179 | about 62 px | 2.01:1 | fail contrast, size borderline |
| 45 | x 702-1060 | about 68 px | 2.19:1 | fail contrast |
| 60 | x 608-995 | about 73 px | 2.18:1 | fail contrast |

- The word sits over the light dusk sky, the lit facade and the pale tower for the whole shot. The bible's own finding
  (appendix C) is that cream words need ground of L 0.16 or less and that the dusk sky is never a background; this shot
  breaks it, and the Lighten composite the bible chose is exact only on darker ground.
- The word starts on her head and crosses the lamp post and the tower: text crossing other elements.
- Readable-looking text below 63 px em for about the first second.
- The round-1 puppet, not bpeople2; she ends cropped at the knees while still walking.

**Changes.** Rebuild it as in 1.1 step 1: bpeople2 walking; the word's whole path over shaded wall (ring 4.5:1 or more on
every frame, measured per frame); the word either appears at em 63 px or more, or rises as motes that form the word at
full size (no small legible text); no crossing her, the lamp or the tower; end framing holds her whole figure or cuts
above the waist cleanly; paper grain composited; time it again.

---

## 4. Round-1 §5 changes: done, partly, not

| # | Round-1 change | Status | Evidence |
|---|---|---|---|
| 1 | Paint-over keys (8 frames + a figure close-up), reviewed cold, as the only target | **Not** | Deferred again (style-bible R2-1, doubt I.1). Second round without a target |
| 2 | Cloud TD pass (4.3 steps 1-10) | **Partly** | Done: closed meshes, one material, no crease occlusion, glow pools instead of honeycomb, seed in the same material, deck-from-street panel, hero reshot with it. Not: painted silhouettes first (heads by golden-angle rule, not from a painting), the film not rebuilt, seed honey weak. New misread: slab deck |
| 3 | Render rule made real + one moving test | **Done in kind, partly in quality** | UV bakes, decals, probe, no re-bakes, 19.2 s mean timed. But: old puppet, text fails, cobbles and east plaster fail the skin rule, plan revision only listed in appendix E |
| 4 | Characters (4.4 steps 1-8) | **Partly** | Done: hands, folds, taper, neck, skin, pushed expressions, window room depth. Partly: hair (locks, still a helmet), cloth fuzz, shoulders. Not: phone screen lit cream toward camera (the hero's phone is a dark slab), curve of action visible |
| 5 | City (4.5 steps 1-8) | **Partly** | Done: skyline panel first, her block one tone and one window type, dome, plant proportions and less fog, one thread per roof, one wide parallel frame. Not: other panels in context (landmarks, plant on plains), soft edges readable, a legible parallel; the bridge only half landed |
| 6 | Hero frame rebuilt (4.1 steps 1-7) | **Mostly** | Done: lamp, contact decal 24.5 %, far bank planes, soft shadow edge, frame mean 48.4, plaster saturation, one build. Partly: word placement (on the wall plane, trail invisible), shaded brick L* 35.8 (target 40-48) |
| 7 | Colour script from the keys with a value strip | **Partly** | Value strip and ΔE above 10 done; not from painted keys; timecode errors; no focal contrast |
| 8 | Fresh cold review | Done | This file |

**Against the client's direction, today:**

| Client point | Status |
|---|---|
| Soft look | **Partly.** Palette soft; deck heavy, edges hard, plaster grimy |
| General audience, appealing and finished | **Fail** (no paint-over target; peg-doll figures; game-render read) |
| City a skyline with soft edges, not a sea of windows | **Partly.** Skyline exists, few windows; edges hard; her block is a grid |
| Background a quiet stage | **Fail in the hero**: the deck, the east wall and its neon lines all outrank her |
| Token source a literal cloud over the city, parallel to the plant | **Fail as drawn**: an overcast deck, and the parallel panel does not read. The single cell design would pass |
| At most 1 % randomness | **Pass** (hashes and sequences); trees err toward mechanical |
| Must-read text em 63, title-safe, 4.5:1, no halo | **Hero pass** (6.4:1, 66.6 px); **moving test fail** (1.7-2.2:1, 19-62 px for the first half) |
| Every move continuous | **Pass** on the moving test (one ease, no pops, max/median diff 1.18) |

---

## 5. Coherence, render budget, cloud lock, character appeal

**One coherent, appealing, finished look?** Not yet. The pieces share a palette and a render rule, so they are coherent
in colour and light. They are not coherent in design (the colour script's open sky against the hero's deck; two designs
of her) and not appealing or finished. The smoothed colour-script keys show the missing ingredient: simplified value
shapes inside each mass. The renders carry noise-like texture instead of shapes; the paint-over keys must set those
shapes before more shader work.

**Is the 19.2 s/frame claim sound?** Sound for this shot, not yet for the film.
- The measure is honest: 60 frames, each timed on its own with the per-frame scene update, CPU 69.3 s a frame (17.3 s
  on 4 cores). The load of about 3.6 during the run is largely the render's own four threads, so the wall time is close
  to the quiet-machine number, not inflated. 4,362 x 19.2 s = 23.3 h. Bake (about 5 min per asset group set per act) and
  the deck build (89 s per shot) are one-time costs and do not change the per-frame figure.
- It covers one street shot with one figure and no tokens. The deck alone is about 11.5 s of it (60 %). Untested: the
  skyline wide with the full cloud and one thread per roof with falling beads, several walking figures, the night land,
  Act 4's grown deck and the film. Any of these can pass 25 s.
- The figure timed is the round-1 puppet; bpeople2 has more geometry (fingers, folds, locks).
- Condition to accept the budget: one more timed test, the skyline wide with the hero cloud, threads and beads on every
  roof, at 1080p with motion blur, under 25 s a frame. If the hero-cloud design (1.3 step 1) replaces the deck in Acts
  1-3, the cost drops, because one cloud is a fraction of the deck's 25,696 heads and 2.9 M vertices.

**Is the cloud lockable?** The **cell** design nearly is (side-on, contre-jour, seed). The **deck** is not, and it is
what every film frame shows. Lock after 1.3 steps 1-6.

**Are the characters appealing?** Inoffensive, not appealing. They read as a family of toys at 150 px, which is enough
for distant shots, but the hero frame and the window need a lead who reads as herself at a glance. The helmet hair,
shoulder kink, sack trousers and same-face expressions keep them at peg-doll level. 1.4 steps 1-7.

---

## 6. FIX: exact changes, in order

1. **Sky and cloud design decision** (1.3 step 1): one hero cloud over the city in Acts 1-3, the deck only in Act 4.
   Tell the production lead (it changes the plan's "deck" wording). Then 1.3 steps 2-5.
2. **Paint-over keys, now:** at least four, by hand over current renders: her street (the hero), the skyline under the
   hero cloud, the plant-and-cloud parallel, her close-up. They show shapes inside masses, edges, the cloud and her.
   Get them reviewed cold; they become the reference board (1.2) and the target for steps 3-7.
3. **Her** (1.4 step 1) and the other character fixes (1.4 steps 2-7), including a walk.
4. **Surfaces:** east plaster and cobbles to the skin rule, rim lines cut, window glints softened (1.1 steps 3-4).
5. **Hero frame** re-rendered to its paint-over (section 2, steps 1-5).
6. **Moving test** redone (section 3), plus the worst-case timing test (section 5).
7. **City** (1.5 steps 1-6) and the **colour script** (1.6 steps 1-5).
8. Fresh cold review. LOCK when: the hero cloud passes 1.3 step 6; her design reads as her at 150 px and in the hero;
   the hero and moving test pass every type check on every frame; skin measures pass on the shaded plaster, brick and
   cobbles; the worst-case shot is under 25 s.

### Evidence (all in `/tmp/rv2b/`)
- Text meter `tm2.py` (masks `*_mask.png`); value and chroma meter `val.py`.
- Moving-test frames `f_01.png`-`f_60.png`; figure strip `her_strip.png`.
- Hero crops: `h_sky.png` (deck), `h_wall.png` (east plaster), `h_her.png` (her), `h_far.png`; phone width `hero_390.png`.
- Character crops: `/tmp/rv2/cast.png`, `/tmp/rv2/expr.png`, `/tmp/rv2/hands.png`.
