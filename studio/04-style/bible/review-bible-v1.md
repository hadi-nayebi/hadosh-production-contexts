# Quadrillion style bible v1: art director's review (fresh reviewer)

Dec 28, 2026. I did not make these sheets and did not write the bible or the earlier reviews.

## How I worked

1. **Cold look first.** I looked at the six sheets in `bible/` before reading anything: whole, then in full-size crops (faces, hands, the cloud, her block, the dome, the streams, the window, the hero frame's feet, lamp and far bank). Section 1 has those notes, as written before I read the documents.
2. **Then the documents.** I read `style-bible.md` (all appendices and the honest doubts), `review-style-v3.md` (verdict, §6-§8) and the shot plan (Revision 8.3, §1, §2.1-§2.3, §5.0).
3. **Then I measured.** I re-rendered the chosen rule on a quiet machine (load 0.1 at start), wrote outputs only to `/tmp/ad/rr/`, and measured texture and text with the bible's own scripts plus mine (`/tmp/ad/m.py`, `/tmp/ad/m2.py`).

No other file was changed.

**Calibration.** The client scored the visuals 10/100 ("no style, no skin, or texture"). Review v3 scored the style frames 28/100. 100 is a finished Blender Studio short or a feature-animation frame. A frame that looks like a lit, textured CG model is not a finished film look, and this review scores it that way.

---

## Verdict: FIX. Overall 32/100 (v3: 28)

The bible is a real step. For the first time the film has a written look, light with a direction, cast shadows, a palette and a measured skin. **But the pictures don't yet show a finished, appealing film.** A general viewer would see a lavender-graded architectural model with felt puppets and a lump of dough in the sky.

The main reason is a skipped step. Review v3 §8 said to paint over the keys before any shader work (§6.3). That wasn't done. The look was built in shaders with no painted target, so nothing defines "finished". The cloud, the film's main character, is the weakest thing on every sheet. The author agrees: don't lock it.

| Sheet | Score /10 | One line |
|---|---|---|
| render-rule-test.jpg | 5 | Sound test and a sound choice. The timing shown is for a picture that has lost its texture, and the hero frame has five composition faults |
| reference-board.jpg | 3 | A swatch book of our own renders, not a reference board. It defines no target |
| cloud-model-sheet.jpg | 2 | Seven panels, at least four different materials. Dough, clay, snow, lava ceiling and honeycomb. Not one design |
| character-sheet.jpg | 4 | Faces have some appeal. Bodies are felt sausages with paddle mittens, and every head of hair reads as a knitted cap |
| city-sheet.jpg | 3 | Separate model-railway buildings on an empty plain. No skyline view exists, and the far city is a sea of windows |
| colour-script.jpg | 3 | The arc is written but barely visible: three of four acts are the same lavender. Keys too small and too crude to judge |

**Is it one coherent film look?** The light and the palette are coherent. The surfaces are not: the cloud is clay, the people are felt, the buildings are procedural CG and the far city is a window grid. **A viewer would not call it finished.**

**Render rule:** a sound choice, with three conditions (section 3). **Cloud:** not lockable. **Characters:** readable, but only half appealing.

---

## 1. Cold read (written before reading any document)

### render-rule-test.jpg
- Eight small panels of one street corner, and a large "chosen" frame. In the small panels the cloud has little puff satellites; the large frame's cloud is a different mesh. So the frame the caption says was timed and the frame shown at size are not the same picture.
- **Large frame, overall.** A dusk street, very low-key: mean L* about 35, and nearly everything is in mauve shade. It reads as gloomy and heavy, not soft and inviting.
- **The cloud** reads as a floating lump of dough, putty or a chewed wad: a flat slab with gouged dark pits like bruises or burn marks, and small sharp light chips along the bottom (mesh holes). It is not a cumulus. It hangs over the far bank like a background object, not over the city.
- **"is it open?"** sits across the left brick wall between windows. It reads as graffiti or a painted sign, not a question rising from her phone. She is at the far right of the frame and the word is on the far left, across the street.
- **Her.** The lamp post runs straight up behind her head, so the lamp reads as growing out of her head. This is the worst tangent on the sheet. Her phone hand is a dark paddle, and her hair reads as a helmet or earmuffs. She has **no contact shadow**: her feet float on the pavement.
- **The right facade.** The upper-left part is lit orange. The edge of the cast shadow is mottled and grainy, so it reads as **grime, damp or mould** creeping down the wall, not as a shadow. The orange plaster is the most saturated warm area in the frame, warmer than the cloud.
- **Far bank.** Flat slabs covered edge to edge in tiny window grids: **a sea of windows**. The clock tower is a grey stick with a moon-like disc.
- **What works:** the brick wall with warm sashes is the most finished thing in the film so far. The light has a direction and the left building casts a shadow.

### reference-board.jpg
- **Not references.** Nine crops of our own renders and about 50 swatches. A reference board shows the target; this shows the current state, so it can't tell anyone what "finished" means.
- **The cloud top ("cauliflower heads")** reads as snow crust, styrofoam or a melting ice-cream scoop. **The cloud underside** reads as smoke with fire behind it (**lava/fire glow**) or a stained ceiling. **The cumulus** is the same dough lump as the hero frame.
- **The faces.** Orange skin, a knitted-beanie hair texture, a thin dowel neck and three green balloons for shoulders. The left face has no mouth; the right has a tiny pout.
- **The swatches are tidy** and the meanings are labelled. There are too many of them to be a palette: 50 swatches is an inventory.

### cloud-model-sheet.jpg
1. **Face side-on:** a mound of mashed potato or whipped cream with one small bump on top (a lump, or a tumour). Its smooth sides are plastic.
2. **Three-quarter from below:** wet clay or pumice. Shiny highlights on top, sand-speckle noise along the bottom.
3. **Underside:** a dark slab ceiling with orange glows. It reads as lava or fire behind smoke.
4. **Top from above:** a snow mound or marble, or a polar bear lying down (the bump reads as an ear or a mitten thumb).
5. **Seed:** the only one that reads as a cloud, but it is tan-brown, like a bread roll or a potato, with a burn mark. The motes are scattered below it, so they read as **dripping crumbs**, not rising in lanes.
6. **Film:** horizontal stripes, a layer cake or a fog band. Not a sheet seen from below.
7. **Rain threads:** the underside shows glowing hexagon cells: **honeycomb**, the very misread the bible says it removed. The threads are nearly invisible.
- The seven panels show **at least four materials**: matte plaster (1), shiny clay (2), snow (4) and matte bread (5). The sheet's title says "one design in every appearance", and the pictures contradict it.

### character-sheet.jpg
- **Line-up.** Nine wooden-peg-doll figures: tube torsos, sausage arms that bulge at the shoulder, thin neck dowels and big flat **paddle hands (mittens, oven gloves or cardboard cut-outs)**.
- **Cloth** is a noisy fuzz: **fleece, shag bath mat or mould**. There are no folds.
- **Every head of hair** has a ribbed texture, so all nine read as wearing **knitted caps or beanies**. The beards read as knitted balaclavas. The older man's grey side hair reads as an ear muff.
- **Faces** are the most appealing part: dot eyes with a catch-light, pink cheeks, a family look like a soft game character. All nine share one face template.
- **Expressions.** The six barely differ. The "smile" reads as a smirk; "talk" and "surprised" are the same small o.
- **Key poses** read in silhouette: typing, reading, pointing, eating. "Phone at the ear" reads as scratching the head.
- **Window distance.** A tiny figure behind a mullion that splits the window next to her. The room behind is a flat brown wall. The "lamp" is a cream box on a stick, like a sign or a parcel, and it lights nothing. There is no glass. She reads; the room does not.

### city-sheet.jpg
- Every panel shows buildings standing alone on a **flat brown-grey plain under a gradient sky**: a model railway, or a SketchUp or real-estate render. **No panel shows the city as a skyline.**
- **Districts.** A row of tidy boxes with window grids on every face. The "soft corners" and "hand-made lean" can't be seen; the edges read hard and ruler-straight.
- **Landmarks.** The clock tower is a plain stick. The dome reads as a **fuzzy green mushroom, a muffin or broccoli on a bucket**. The bridge floats with no banks.
- **Her block.** The two-tone stone reads as **patchwork, camouflage or cork**. Window sizes and offsets change along a floor with no visible reason, and the narrow slits on the side face look like mistakes.
- **The 2017 house** is the best panel: a red-brick front, warm windows and a green shopfront.
- **Power station.** Four very thin, very tall stacks over a tiny hall, all lost in fog. Ghostly and bleak.
- **Streams.** The electrons are pale **pills or eggs on a sagging clothes line**, and the wire runs in front of the buildings. The tokens are **beads on paired strings under a dark slab**, so the buildings hang like **marionettes** or are being lifted by a crane. The two streams are drawn at different scales on opposite sides of the frame. They read as two diagrams, not one parallel.

### colour-script.jpg
- Fifteen keys at about 360 px. Act 1, Act 2's opening and Act 4 are **the same lavender**. Only Act 3's navy night is a clear change.
- **0:00 "hamburger near me?"**: the chimney cuts through the middle of the text.
- **0:25 and 2:08 "the wall"** are the same dough cloud.
- **1:19 the planet**: white dots scattered on navy (a confetti or particle demo).
- **1:45 the board**: an empty beige box with a stick figure.
- **2:05 the film**: three flat stripes.
- The script has no value strip. As a colour script it says "everything is lavender".

---

## 2. Against review v3 §8 ("Must do, in order")

| v3 §8 step | Status | Evidence |
|---|---|---|
| 1. Style bible (§6.1) | **Met in writing** | `style-bible.md` answers idiom, surfaces, light per act, shape language and colour. Its reference board is our own renders, not references (§6.1 asked the art director to pick references; they are linked in appendix B but not shown) |
| 1. One cloud design (§6.2) | **Not met** | The sheet has at least four materials, and the hero frame uses yet another mesh. The author's own doubt F1 says don't lock |
| 2. Render-rule test, EEVEE vs Cycles real lights, **on SF1 and SF7, at shot settings**, decision in the plan | **Mostly met** | Eight rules tested, more than asked. But it was run on a new corner scene, not SF1 and SF7; on one still frame with Persistent Data; with no motion blur, no 64 spp words layer and no moving object. The plan was not revised (appendix E only lists changes) |
| 3. **Paint-over keys** (Grease Pencil) of the seven frames and a new figure sheet, reviewed cold | **Not done** | No paint-over exists anywhere in `bible/`. This was v3's central instruction (§6.3: "before any shader work"), and its absence is why the look still has no target |
| 4. Re-render the seven frames to the keys | Not done | The colour-script keys are new stand-ins, not the seven frames |
| 5. Re-run the moving test through C1 | Not done | - |
| 6. Fresh cold review | This review | - |

v3's measurable skin checks (§6.5), on the chosen frame:
- **Contact shadow on every grounded object: fail.** Pavement next to her shoes 0.0525 vs 0.0514 further off, so 0 % darkening, against a rule of 15-30 %.
- **Readable key direction: pass.**
- **Lit against shaded at 1.6x or more: pass** (5.6x).
- **Fine grain over 4 %: fail** on cobbles (7.3 %) and brick (9.6 %). The bible reports this itself.
- **Paper grain: not built** (F10).

---

## 3. The render rule: is it sound for 4,362 frames on a 4-core CPU at 25 s a frame?

**The decision is sound in kind.** The rule is painted light in the shader, plus key shadows and occlusion baked per asset and act. It is a standard non-photoreal approach, the same idea as baked lightmaps in games and the painted ramps of *Wing It!*, and it is noise-free at 16 spp. EEVEE on this software-OpenGL machine (63 s) and real-light Cycles (85-90 s) are fairly ruled out. I agree with rejecting Kuwahara.

**What I measured** (quiet machine, `rr_test.py`, the same build; my output is pixel-identical to the shipped `h_chosen_paint_baked.png`):

| Variant | Warm s/frame (wall) | CPU s / 4 | Shaded plaster mid relief | Cobbles mid relief |
|---|---|---|---|---|
| As authored (the frame on the sheet) | **24.5** | 24.3 | 3.46 % (has skin) | 5.99 % |
| Image-texture stand-in (the "21.1 s" of the bible) | **15.2** | 14.9 | **0.37 % (flat)** | **0.30 % (flat)** |

**Three problems the bible's headline hides.**
1. **The 21.1 s figure (15.2 s quiet) is for a picture with no skin.** In the stand-in, plaster and cobbles lose their dabs and relief and go flat (`/tmp/ad/cmp_tex.jpg`, side by side). That is the untextured look the client scored 10/100. The frame on the sheet costs **24.5 s**: 2 % headroom before motion blur (+13 % in v3), the words layer at 64 spp and per-frame re-sync. **Nothing yet shows that a UV bake keeps the dabs at under 25 s.**
2. **Moving objects.** The cloud churns and drifts at 3 m/s, people move, and beads fall. Baked per-vertex shadows don't follow them, and a Python re-bake costs 10-13 s per asset per frame (KEYVIS 13.3 s, AOVIS 9.7 s on my run). That is a hidden half of the budget on every shot with motion. The test frame already shows the gap: she has no contact shadow at all.
3. **Per-vertex shadows at about 1 m** give the grimy, mottled shadow edge on the east facade (the "mould" misread). They will crawl on coarse meshes as the camera moves.

**Conditions before the rule locks:**
- (a) **Bake shadows and occlusion with Cycles' own texture baking to UV lightmaps**, not per-vertex ray casting in Python. That gives texel-sharp, soft-edged shadows at zero render cost, and the albedo bake in the same pass.
- (b) **Moving things get no re-bakes.** Cloud self-shading is baked once in object space; churn is slow, and the shading moves with the displacement. Figures get the AO node (measured negligible on small figures) plus a soft contact-shadow decal under the feet, 20-25 % darkening, parented to each foot.
- (c) **One moving test shot before any asset build:** a camera move, the cloud churning, a figure walking, the words layer and motion blur on, with UV-baked textures. Check that the shaded plaster keeps mid relief of 3 % or more, and that the shot averages 25 s or less. Fallback order: fewer texture lookups, then normal-map dabs, then a 720p master.

At 25 s, one full render is 30.3 h on this machine. That is acceptable, but iteration must happen on 960x540 previews.

---

## 4. Per sheet: works, misreads, exact changes

### 4.1 render-rule-test.jpg: 5/10
**Works.** A clean, honest comparison; the decision and the costs are written down. The left brick wall with warm sashes is the film's most finished surface. The light has a direction.

**Misreads and faults.**
- The cloud reads as dough or putty with bruise pits and chip artifacts.
- The word reads as wall graffiti, and its source is lost.
- The lamp grows out of her head.
- She floats (no contact shadow).
- The shadow edge reads as grime or mould.
- The far bank is a sea of windows.
- The frame is too low-key for a soft general-audience film (mean L* 35; the shaded east facade at L 0.06, about L* 29).
- The orange plaster outshines the token colour, which breaks shot plan §2.2's figure-ground rule (the brightest, most saturated pixels belong to the character).
- The timed frame and the frame shown are different builds.

**Changes.**
1. **The word.** Place it rising from her phone, over the street and in front of the shaded west wall, within one em of a path that leads back to her hand.
2. **The lamp.** Move it about 1 m up the street so its post clears her head by at least one head width on screen, or move her.
3. **Contact shadow.** Add the foot decal (20-25 %).
4. **The far bank.** Below the windows' readable size (about 6 px), facades become soft lit/shade planes with a few warm window clusters (plan §2.1: about 45 % lit, grouped), with no grid.
5. **The shadow edge.** Make it a soft painted gradient over 0.3-0.6 m from the UV bake; no speckle.
6. **Value key.** Raise the shade colour so shaded walls sit at L* 40-48 and the frame mean at L* 45-50. Lower the orange plaster's saturation by about 25 %, so the honey of tokens stays the warmest accent.
7. **One build.** Show the build that was timed, and time the build that is shown.

### 4.2 reference-board.jpg: 3/10
**Works.** The swatches have names, hex values and meanings, and the material crops are honest.

**Faults.**
- It references only itself, so it can't set a target.
- The cloud crops read as snow, styrofoam and lava.
- The faces are orange, with knitted caps and balloon shoulders.

**Changes.**
1. **Rebuild it as a target board** from the paint-over keys (section 5, step 1). Six to eight painted frames by the art director show the finished look: edges, dabs, light and the cloud. Add a written description of each outside reference's specific quality, with links as now. Examples: *Spring*'s cloud value groups and soft alpha edges; *Wing It!*'s chroma-led surface patterns and limited shadow shapes.
2. **Cut the palette to a working set:** 12-16 film colours plus character colours, each with its value (L*), on a value strip.

### 4.3 cloud-model-sheet.jpg: 2/10. Not lockable (I agree with the author)
**Works.** The seed's silhouette (panel 5) is the right family: a flat base, three to five heads, wider than tall. The intent (value groups, a flat base, honey only from within) is right.

**Misreads.**
- Dough, mashed potato or whipped cream (1);
- wet clay or pumice (2);
- a lava or fire ceiling (3);
- a snow mound or polar bear (4);
- a bread roll, with dripping crumbs (5);
- a layer cake (6);
- **honeycomb** (7);
- a lump of putty with bruises (hero frame).

**Faults.**
- At least four materials.
- The dark pits and smudges are self-occlusion caught in crevices; the bright chips are mesh holes.
- The satellite bump on top reads as a growth.
- Panel 7 brings back the network pattern the bible bans.
- The seed's motes are scattered (randomness reads), not in five lanes.
- The test frame shows a small separate puff over the far bank, but the plan's token source is one continuous deck over the city with no visible end. The sheets never show the client's picture: the deck over the city seen from the street.

**Changes (a cloud TD pass, after the paint-over).**
1. **Paint the cloud first.** Paint three silhouettes in Grease Pencil, all from the camera's west-facing view: the deck face, the underside from the street and the seed. Give each its head layout at three stated sizes (large, mid, crest, at about 1 : 0.5 : 0.25), heads overlapping in clusters, never in an even row.
2. **Build the heads by hand,** placed from the painting as points, then points to volume to mesh with per-head displacement, as F1 suggests. No noise-only metaballs, and no lone bump on the crest.
3. **One material everywhere.** Three value groups:
   - lit tops warm cream #F2D3BE to #F6E6DA;
   - a mid lavender #C9A9B8 with a soft gradient (no speckle; no specular, which removes the clay shine of panel 2);
   - the base a calm darker mauve-grey #4E4058 to #5E4C62.
4. **Occlusion.** Turn off key-shadow and AO baking inside head creases; shade creases by the ramp only. This removes the pits and bruises.
5. **Edges.** A soft alpha falloff over 2-4 % of a head's radius, broken by the dab field. Close the mesh, so no chips.
6. **The underside.** Soft hanging lobes, with honey only as 3-6 round glow pools where words enter. Delete the hexagon pattern from panel 7.
7. **The seed.** Make it the same cream-lavender material with a honey glow from within (not tan). Its motes rise in five lanes leaning 35° (plan §2.1), evenly spaced in each lane.
8. **The film.** Show it in perspective from below, as a translucent sheet with a lobed front edge (plan rev 8), not as bands.
9. **Add a panel:** "the deck over the city from the street". Reshoot the hero frame with it.
10. **Judge every panel at 390 px and at full size,** with the misread list above checked off.

### 4.4 character-sheet.jpg: 4/10
**Works.**
- Faces have appeal: eyes with a catch-light, warm cheeks, a friendly family look.
- Every character has a distinct colour and accessory.
- The key poses pass the 150 px silhouette test (except the phone).
- The scale line-up is clear.

**Misreads.**
- Knitted caps (all hair) and knitted balaclavas (beards).
- Mittens, oven gloves or cardboard cut-outs (hands).
- Fleece, shag or mould (cloth).
- Wooden peg dolls (bodies).
- Balloons (shoulders).
- Dowels (necks).
- Head-scratching (phone pose).
- A parcel on a stick (the window lamp).

**Changes.**
1. **Hair.** Make it one smooth mass with 3-5 large sculpted locks and a soft specular sheen band; no ribbed texture at any distance. Beards get the same treatment.
2. **Hands.** Give them volume (a rounded palm, a thumb and a four-finger mitten with one shallow groove), the same tone as the face, and a soft-light wrist.
3. **Cloth.**
   - Remove the fuzz (fine grain under 2 % on cloth).
   - Add 2-3 sculpted folds at the elbow and waist, and a ribbed cuff or hem as the only knit cue.
   - Give the jumper a clear lit and shaded side.
4. **Body.**
   - Taper the torso (the shoulders 1.2x the waist);
   - make the shoulders continuous with the arms (no ball);
   - give the neck 0.45 of the head's width;
   - give each figure one curve of action (head and torso offset).
5. **Skin.**
   - Pull the warm key's effect on skin back about 30 % in saturation, so skin reads as skin, not orange.
   - Each skin tone keeps its value.
6. **Expressions.**
   - Push each one so it reads at 150 px: the smile curved up 3x the current curve; surprise with brows +40 % and eyes 1.2x.
   - Give "talk" an open mouth shape distinct from surprise.
7. **Phone pose.** Show the phone screen lit cream toward the camera (F4), with the hand turned out.
8. **The window panel.** Move the camera or the desk so no mullion runs within half a figure width of her. Give the room depth (a side wall, a shelf, a picture) and a real desk lamp shape. The lamp's light pools on the desk and her face at 1.4x the room's value (v3 SF7's "lamp lights nothing" is still open). Add faint glass reflection.

### 4.5 city-sheet.jpg: 3/10
**Works.**
- The 2017 house panel (colour, warm windows, shopfront).
- The district colour families.
- The power station's silhouette concept.
- The streams' rule (separate paths that never cross) is right in principle.

**Misreads.**
- A model railway or SketchUp render (every panel).
- A mushroom, muffin or broccoli on a bucket (dome).
- Patchwork, camouflage or cork (her block).
- A floating bridge.
- Ghost stacks.
- A clothes line of pills (electrons).
- Marionette strings or a crane (tokens).

**Faults.**
- **No skyline view**, though "a skyline with soft edges, never a sea of windows" is the client's direction (Dec 21).
- Buildings stand on a void, not in a city.
- Soft corners and lean can't be seen.
- Her block's window sizes and offsets vary along a floor without reason (more than 1 % arbitrariness).
- The far city in the test frame is all window grid.

**Changes.**
1. **Add the skyline panel first,** as it is seen in the film: the old town and mid city from the river at C1's distance, with the deck above.
   - Roof shapes against the sky: mansards, gables, chimneys, the spire and the dome.
   - Lit crests over a quiet shaded base.
   - Windows only as warm clusters on the nearest third.
   - The far third as soft planes hazed 30 %.
   - Edges softened by the rim and haze, not cut.
2. **Put every other panel in context** (a street or the river edge), never on a plain.
3. **Soft edges.** Raise corner radii so they read at 1.5 km (r 0.5 m at mid distance, 1 m at far), and add a 2-4 % value lift on bevels.
4. **Her block.**
   - One even stone tone with coursing at 25-35 %; no two-tone blocks.
   - One window type and pitch per floor, the top-floor casements as stated.
   - The slits removed.
5. **The dome.** Smooth copper with 8 rib lines and a lantern; no fuzz. The rotunda gets windows and a cornice.
6. **The bridge.** Give it banks and the river under it.
7. **Power station.**
   - Stacks 1.6x thicker and 0.7x as tall.
   - A hall 2x longer, with lit tall windows in line 22.
   - Less fog on the plant itself.
8. **Streams.**
   - Electron pulses become soft elongated glows along the wire (the 10-30 px pulses of plan §2.1), running above and beside the street, never in front of facades.
   - Tokens get one faint thread per roof (not pairs) under the cloud material of 4.3.
   - Draw both in **one** wide frame: plant left, cloud above right, the same block lit by both.

### 4.6 colour-script.jpg: 3/10
**Works.** The written arc (lavender dusk, then rose, then blue hour, then night, then a warmer dusk) is good, and honey and electric keep their meanings.

**Faults.**
- The pictures don't show the arc: Acts 1, 2 and 4 are one lavender.
- The keys are stand-ins too crude to judge (F8).
- The chimney cuts through "hamburger near me?".
- The planet is confetti.
- The board is an empty box.
- The film is stripes.
- There is no value strip.

**Changes.**
1. **Redo it after the paint-over keys,** at 960x540 per key, painted, not rendered stand-ins.
2. **Add a value strip** under each act (mean and focal L*), and make the acts differ.
   - Act 2's rose to at least ΔE 10 from Act 1.
   - The blue hour clearly cooler.
   - Act 4 warmer than Act 1 by a visible step.
3. **Fix the tangent.** Clear the chimney from the text by at least one em.
4. **Planet lights.** Follow land, coast and roads in clusters, not a scatter.

---

## 5. FIX: exact changes, in order

1. **Paint-over keys** (v3 §6.3, still owed).
   - Eight frames, in Grease Pencil over the current renders:
     - the street corner;
     - the deck over the city from the street;
     - her window;
     - the wall face;
     - the power station with the city skyline;
     - the 2017 room;
     - the seed;
     - the Act 4 film.
   - Plus one figure close-up.
   - Get them reviewed cold. They become the reference board (4.2) and the only target for every shader change below.
2. **Cloud TD pass** to the painted cloud (4.3, steps 1-10). Lock the cloud only when every misread in 4.3 is gone at full size and 390 px.
3. **Render rule, made real** (section 3: a-c). UV bake of albedo, shadow and AO with Cycles baking; foot decals; no per-frame re-bakes. Then **one moving test shot** proving 25 s or less with the skin intact (shaded plaster mid relief 3 % or more; cobbles' and brick's fine grain 4 % or less). Record the decision as a plan revision (§5.0).
4. **Characters** (4.4, steps 1-8). Re-render the line-up, the expressions, the poses and the window panel.
5. **City** (4.5, steps 1-8). The skyline panel first.
6. **Hero frame rebuilt** (4.1, steps 1-7) with the new cloud, figures and far bank, at a higher value key.
7. **Colour script** from the keys, with a value strip (4.6).
8. **Fresh cold review of all sheets,** then the seven style frames re-rendered to the keys (v3 §8.4) and the C1 moving test (v3 §8.5).

**Against the client's direction, today:**

| Client point | Status |
|---|---|
| Soft look | Half. The palette is soft; the edges read hard, and the key is gloomy |
| General audience, appealing and finished | **Fail** |
| City a skyline with soft edges, not a sea of windows | **Fail.** There is no skyline view, and the far bank is a window grid |
| Background a quiet stage | Mostly. The orange lit plaster competes in the hero frame |
| Token source a literal cloud over the city, parallel to the plant | **Fail as drawn.** The cloud is a dough lump over the far bank, and the streams panel is two diagrams |
| 1 % randomness | Fail in places: her block's windows and stone, the seed's motes, the planet's lights |
| Must-read text | **Pass.** "is it open?" measured by me at 11.5:1 (ring p95 0.033, ink rows 560-630, em 66.7 px per the camera geometry, title-safe, no halo: ring median 0.027 against band 0.026). The placement still breaks the word's source logic (4.1) |

### Evidence (all in `/tmp/ad/`)
- **Re-renders:** `rr/h_auth.png` (as authored, 24.5 s; pixel-identical to the shipped frame) and `rr/h_img.png` (image-texture stand-in, 15.2 s).
- **Texture comparison:** `cmp_tex.jpg`.
- **Crops:** the cloud (`rr_cloud.jpg`), feet (`feet2.png`), far bank (`far.png`), word (`txt.png`), faces and poses (`ch_*.jpg`), city (`city_*.jpg`), colour script (`cs_*.jpg`).
- **Measures:** `m.py`, `m2.py`.
