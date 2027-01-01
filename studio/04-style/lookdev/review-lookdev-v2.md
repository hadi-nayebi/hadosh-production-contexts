# Look development review v2 (cold art director)

Reviewer: a fresh art director. I did not build these assets or write earlier reviews.
Date: 2027-01-01.

Material: the 8 concept paintings and `concepts.md`; characters `designs.jpg`, `lineup.jpg`, `faces.jpg`, `hands.jpg`, `poses.jpg`, `sizetest.jpg`, and the moving test `characters/frames/moving/f000-f060` (I viewed frames 0, 10, 15, 20, 25, 30, 40, 45, 55, 60 and measured the frame-to-frame difference of all 61). Environment: `finish.jpg`, `cloud-sheet.jpg`, `quay.jpg`, `quay-full.jpg`, `city-sheet.jpg`, plus the full-size renders `renders/city_kf16.png`, `city_kf31.png`, `region.png`. I made 1:1 crops of the faces, the lineup, the cloud crown, the quay and the typing hands. Each was judged at full size and at about 25 % (phone size).
I scored everything before opening `characters.md` and `environment.md`, and read them afterwards only to check render times.

Scale (same as v1): 10 = as appealing and finished as the paintings; 7 = good enough to dress final key frames from; 5 = clearly on the right road; 3 or less = wrong road, or far from the bar.
Calibration: the client scored the animatic 10/100 on camera and detail, and internal reviewers have given 90 where the client gave 10. I score low on purpose.

## Scores

| Asset | v1 | v2 | One line |
|---|---|---|---|
| Characters | 2 | **3 / 10** | Now a real rig with real hands, but the look is clean clay CG (a mobile-game or toy cast), not the paintings' soft painted people. |
| Cloud | 4 | **5 / 10** | Flat base, lit caps and crisp edges are in. The silhouette is still a lumpy toad shape, and it reads as a solid meringue pasted on the sky. |
| Near quay | 2 | **4 / 10** | A real facade kit now. It reads as an evenly gridded sea of windows under flat lilac light, not KF36's warm, glowing, inhabited quay. |
| Far city wides | 4 | **4 / 10** | Pitched roofs and value bands help, but a hard straight horizon strip, a flat peach sky and lollipop parks keep it a game-engine aerial. |
| Region view | - | **2 / 10** | Honeycomb paving tiles, a pale concrete-pipe river and dot-cloud towns in heavy fog. Far from KF20. |
| Painted finish | 2 | **4 / 10** | Strokes are in the materials now (right method), but they read as stains or camouflage at 1:1 and vanish at phone size, and the characters have none. |

**Do characters and sets sit in one style? No.** The characters are clean, smooth subsurface-clay CG with a fine knit normal and no strokes. The sets carry blotchy stroke texture and a Kuwahara and canvas finish. Put her into `quay-full.jpg` as she is and she will look like a 3D toy pasted onto an illustrated backdrop. The character lighting is also a different world: dark brown-red interiors against the lilac sets. Until the characters go through the same EnvPaint materials and the same lighting rules, no key frame will cohere.

If key frames were dressed from these assets now, I would expect the client to score about 25-30/100: better than v4's 24, but nowhere near broadcast quality.

---

## 1. Characters: 3 / 10

**What improved since v1.** The method is now right. There are quad meshes with subdivision and one armature per character, and poses come from bones with no remeshing. The moving test deforms cleanly: the frame-to-frame difference ramps smoothly (0.1 to 0.66 and back), with no popping, shimmer or topology crawl. The hands have five jointed fingers and read at 1:1 (the page hold and the dish pass are genuinely good). There are expressions on shape keys and face bones, big eyes with catchlights, nine distinct garment and palette sets, glasses that read as glasses, a child at 1:4.5, and a characters-only layer at 9.1 s. That is a real step up from the SDF mannequins.

**Faults, most important first**

1. **Design and appeal: still toys, not the paintings' people.** Beside KF01, KF12 and KF26:
   - The heads are small on long stalk necks. Her neck is about 0.45 head-heights of visible cylinder; in the paintings it is short and tapered.
   - The faces are flat, pale-grey ovals with a dot nose and a thin line mouth. There is no blush, no cheek volume, no nose tip and no lip shape.
   - The hair is a solid carved helmet. Her bob has a dark slot between the shell and her left cheek. The grandfather's hair is a flat grey patch that reads as a plaster. None of it has the paintings' soft clumped mass and flyaways.
   - Bodies are tubes on one silhouette, square to camera, with the same stance and stiff arms.
   - At phone size the cast reads as Roblox or Mii figures, which is the v1 verdict again.

   *Fix: design from drawings, not from parameters.*
   - For her, the neighbour and the writer, paint (or take from the concepts) a front and side orthographic face sheet. Load them as reference images in the front and side ortho views, and shape the head to them with shape keys and proportional edits until the overlay matches.
   - Head-to-body ratio: 1:5 for adults, 1:4.2 for the child.
   - Neck: 0.25 head-heights visible, 20 % wider, tapered into the trapezius.
   - Face: cheek volume +15 % below the eyes; a nose tip bump with a warm shadow under it; upper and lower lip shapes, with the mouth at 0.32 of face width when smiling.
   - Skin: a blush texture (#E79A8F at 35 % opacity, a soft oval 0.18 of face width at the outer eye corner).
   - Hair: rebuild as 10-15 curve-tube clumps with a bevel profile and taper, overlapping so that no scalp or slot shows, plus 3-5 flyaway strands. Give the grandfather a soft horseshoe of clumps, not a patch.
   - Poses: every idle has a line of action, 8-12° hip tilt and a 5-10° head tilt.

2. **Surface: plastic clay, no painted finish.** Skin is a smooth SSS gradient. The sweaters carry a fine 2-3 px rib normal that reads as corduroy and will moiré in motion. Shading facets show on the father's and mother's garments (low-poly normals on the cloth shells). The mother's trouser has a dark hole at the knee (lineup, 1:1). The writer's cuff stair-steps in the marker-grip tile. Nothing carries the paintings' strokes.

   *Fix:*
   - Put every character material through the environment's EnvPaint group (the same painted terminator, stroke atlas and jitter), with a baked `stroke_uv` following the garment UV v and, on skin, the head's surface flow.
   - Replace the all-over rib normal with broad cloth strokes. Keep ribs only at hems, cuffs and collars, at 6-8 mm and at least 4 px on screen.
   - Skin: a warm terminator band (#E58C7A) and a cool shadow (#8E7AA6), with hue jitter of ±3°.
   - Set cloth shells to shade smooth with Subdivision level 2 at render.
   - Fix the knee hole: raise the shrinkwrap offset to 4 mm and delete the body faces under the trousers with a mask modifier driven by a vertex group.
   - Add a cuff edge loop at the wrist so the sleeve does not stair-step.

3. **Staging, size in frame and acting.**
   - In the size test her head is 130 px, smaller than KF01's roughly 170 px and v1's 217 px.
   - Her face is not lit by the laptop or the lamp. It sits in a flat, dim fill, where in KF01 the warm screen light on her face is the whole point.
   - The hands sit below the lid line.
   - In the moving test the fingers do not type, and frames 36-43 are a dead hold (difference 0.00: no breath, no blink).
   - The phone pose is square and stiff. The writer's arm is a straight rod from the shoulder. The father reaches with both arms locked straight.

   *Fix:*
   - Re-stage the size test to KF01's camera: 3/4, about 30° off the window axis, her on the right third, head at least 170 px, lid low enough that face and hands read together.
   - Add a laptop-screen area light (0.3x0.2 m, 4500 K toward cool, 3 W) aimed at her face, plus a lamp key with a warm rim.
   - Add a typing cycle: per-finger curl offsets at 3-5 Hz, staggered and seeded. Add breathing: spine and chest bones rotating 0.6° at 0.25 Hz, always on. Add a blink every 3-5 s. No frame should be identical to the one before.
   - Give every pose a bent elbow (15-25°) and weight shifted onto one leg.

**Budget.** The characters' layer alone is 9.1 s at 1080p (32 spp + OIDN, load 3.8), and the builder's doc confirms it. That figure is for one character, with her head at 130 px. Bigger heads, several people (KF36 has 6-8) and hair clumps will raise it. The moving test is 9.3 s a frame at 960x540, about 4x that at 1080p. The beauty size test is 31.9 s. Time a 1080p frame with 3 characters and the real set before signing this off.

## 2. Cloud: 5 / 10

**What improved since v1.** The SDF is now a mesh with an emission shader: crisp, about 1-2 s of render, and one design in every view.
- The base is flat and darker, and the upward caps are cream-peach.
- The ramp is interpolated in Oklab, so the olive is gone.
- A cream rim sits on the key side.
- Reading it at phone size works.

These were the three v1 fixes, and all three landed.

**Faults, most important first**

1. **Silhouette and hierarchy: a toad or teddy shape, not a cumulus.** From eye level and in KF16 the top-left crown stands up as a separate ear or head, the body bulges sideways, and the front is a crowd of equal bumps. Warts (the 18-36 m scallops) pepper the top crown like cauliflower. KF07 is a wide, stepped dome: one top, about 40 % in from the left; crowns that overlap forward in rows, each row lower and wider; and scallops only as a soft frill on the outer rim.

   *Fix:* overlay the KF07 alpha at the KF07 framing and move the 5 crowns until the silhouettes match:
   - Drop the tallest crown 20 % and push it back and to the centre so it stops reading as a head.
   - Make the envelope a dome: width to height about 1.9:1, with the highest point at 0.4 of the width.
   - Cull any scallop whose normal has z > 0.5 (no warts on tops), and shrink the rest to 0.7x.
   - Check the silhouette from all six panel cameras, not only one.

2. **It reads as a solid object, not as vapour in air.** The edge is a cutout: a 2-4 px alpha rim with no soft wisps. The body does not take on the sky colour behind it. The base does not dissolve into haze. From below (KF31) and at night it reads as a purple or blue rock.

   *Fix:*
   - Widen the alpha falloff to 8-14 px at 1080p, ragged by the stroke atlas, and fade the bottom 60 m of the base to 55 % alpha.
   - Mix 20 % of the sky colour behind (a camera-facing sky sample, or a screen-space mix in the compositor with a cloud mask) into the shadow side.
   - Add 3-5 detached wisps, as small meshes with 30-60 % alpha, off the trailing edge.
   - Night version: lift the shadow side to #5E5A86 and add a cool moon rim, so it stops reading as stone.

3. **Strokes and shadows look carved.** At 1:1 the stroke arcs make concentric thumbprint swirls on the big lobes. The cavity shadows are saturated blue "bruises" with hard blotchy edges, where in KF07 the shadows are soft mauve-rose planes built of a few broad strokes.

   *Fix:*
   - Orient strokes along the lobe silhouette only in the outer 25 % band of each head. In the interior use broad diagonal dabs (up-left) at 2x the size (40-60 px) and half the count.
   - Clamp cavity darkening to one ramp step, and blur the cavity term (AO distance 40 m, not 10 m).
   - Move the shadow hue from blue (#6A5A8E) toward mauve-rose (#8E7BA6 to #A48AAE).

## 3. Near quay: 4 / 10

**What improved since v1.** The greybox is gone. This is a modelled kit:
- Framed windows with sills and cornices, lit-room cards, balconies with flowers, mansards with dormers and chimneys.
- Coursed stone on the quay wall, lamps, 4 tree designs with leaf clumps.
- A composited reflection, which also solved the 60 s mirror: the set is now 12.8 s cpu/4.

At phone size it reads as "a painted-ish quay".

**Faults, most important first**

1. **A sea of small, even windows under flat light.** The hero front is 14+ identical bays by 6 floors on a square elevation. The brick front repeats the grid. The windows are small dark-blue holes, and the lit ones are flat yellow rectangles with no spill. The client has already rejected a "sea of windows". KF36's hero front has about 9 bays by 5 floors, with taller windows, a piano nobile and visible curtains, lamps and people. The warm rooms glow onto the stone, and a low warm light rakes from the left while the right falls into lilac.

   *Fix:*
   - Hero front: 9 bays by 5 floors; window height 1.9x its width; ground floor 1.4x the upper floor height.
   - Use 3 window types per front, placed by rule, not by hash: pediments on floor 2, balconies on bays 3 and 7, a bigger central bay.
   - Lit windows: 40-50 % of them. Give each a warm area light (or an emission card with a compositor Glare, Fog Glow, threshold 0.8, size 7) so light spills 10-20 px onto the surround. Show curtains and the lamp card clearly.
   - Add a low warm key (sun 5°, #FFB58A) from camera-left, so the left half of the frame warms and the right cools.
   - Add a pink band in the bottom 20 % of the sky.

2. **The water is lifeless and has a bug.** The reflections are faint dashes in horizontal bands. There are no strong warm columns under the lamps and windows, the reflected trees are saturated green blobs, and a hard-edged dark rectangle sits at the bottom-left of the water (`quay-full.jpg`, x 0-130, y 830-940).

   *Fix:*
   - Stretch each highlight 10-14x vertically (directional blur), keep it at 70 % of the source value, and break it by the ripple bands.
   - Darken the reflected facades by 35 % and desaturate the reflected trees by 50 %.
   - Find the source of the rectangle (the mirror pass has a frame edge or an uncovered plane) and extend the mirror camera's overscan by 10 %.

3. **The trees are broccoli.** They are saturated green (#6E8F4A), built of equal-size round lumps, and their colour clashes with the palette. KF36's trees are sage-olive, with warm lit tops and lilac undersides.

   *Fix:* ramp the crowns as follows:
   - Top #B9A878, mid #7E8A63, underside #5E5F78.
   - Clump size ±35 %, a third fewer clumps, and a ragged stroke alpha on the silhouette.
   - One tree in three a different species silhouette (taller, or round).

Also: there are no people yet. KF36 needs at least 6 from the cast: at windows, and walking the promenade.

## 4. Far city wides: 4 / 10 (and region view: 2 / 10)

**What improved since v1 (wides).** Pitched roofs near the camera, parapets and tanks, 4 depth bands, warm-window clusters with fog glow, a 3x wider park path with a mottled lawn, no more rectangular skyline cards, and the linked cloud v2.

**Faults (wides), most important first**

1. **The horizon is a hard straight seam.** In KF16 and KF31 the sky stops dead at a flat lilac strip, the horizon card, and the card's top edge is a ruler line. The sky above is one flat peach wash with a few faint streaks. This is the first thing seen at phone size.

   *Fix:*
   - Give the horizon cards a 40-60 px alpha gradient at the top. Make the bottom 15 % of the sky a pink-peach band whose value matches the card top within 3 %.
   - Add 2 hill silhouette layers at different values.
   - Add painted cloud strata to the sky (3-5 long lilac and rose stroke bands, as in KF02 and KF20) using EnvPaintSky with stroke contrast raised to ±10 % value.

2. **Still a procedural city: beige boxes with few lights.** The near blocks are mid-value beige with sparse windows, and the lights are too few to read as clustered warmth. In KF31 the foreground roofs are untextured boxes cut by the frame edge: the v1 fault, not fixed.

   *Fix:*
   - Drop the near band one value step, and raise lit windows in the clusters to 35 %.
   - Add street-lamp chains along the quays and the main avenue (a point every 25 m, fog glow).
   - Reframe KF31 so no roof is cut at the bottom edge, or dress those 3 buildings with the quay hero kit.

3. **The parks are lollipops, and the cloud from below is a purple rock.** The park trees are dark broccoli balls on a flat saturated lawn. In KF31 the cloud fills the top third as a mottled purple mass.

   *Fix:*
   - Use the quay's tree kit with the palette above, and take the lawn to #7C8266 with a warm mottle.
   - Handle the cloud-from-below per the cloud fixes (sky-colour mix, base fade, no blue).

**Faults (region view), most important first**

1. **The fields read as hexagonal floor tiles.** Chebyshev-Voronoi cells with uniform grout lines make a honeycomb or paving. There are no woods, and the land has no value design.

   *Fix:*
   - Build the fields from Voronoi on coordinates stretched 3:1 and rotated per zone, with hedgerow tree rows (instanced cards) along the cell edges.
   - Woods: 25-30 % of the land, as dark violet masses.
   - Land value: deep violet #3E3556 to #5A4A6E, as in KF20, so the warm lines carry the frame.

2. **The river is a pale concrete pipe with beads along its banks.** It is lighter than the land and has a uniform width.

   *Fix:* make the river darker than the sky, with a sky reflection and warm town reflections; taper its width 0.6-1.4x along its length; replace the bead spheres with bank tree clusters.

3. **The towns are dot clouds, and fog kills the frame.** Each town is a scatter of light points with no buildings. The feeders are 1 px lines, the plant is tiny and the plume is grey. A heavy mist washes everything.

   *Fix:*
   - Build each town as 20-60 small house blocks with a spire, and add a warm halo (Glare, Fog Glow).
   - Feeders: 3-5 px glowing ribbons with small pylons. The station at 3x its present size. A peach-lit plume 2x larger.
   - Cut the mist density by 60 %.
   - This view is probably cheaper and better as a painted 2.5D matte: a camera-projected render plus overpainted strokes. See the verdict.

**Budget.** KF16 is 23.4 s and KF31 25.4 s cpu/4 (wall 47-51 s under load). "cpu/4" is CPU time divided by 4, an estimate, not a clean timed run, so the real figure is at or over the 25 s limit before any characters are added. Render everything beyond about 2 km once per camera and reuse it as a projected card.

## 5. Painted finish: 4 / 10

**What improved since v1.** The method is now right: a 432-dab atlas sampled in each surface's own stroke frame, screen-size-stable octaves, a painted terminator, and the canvas applied after the Kuwahara. The foliage rims break into dabs, and the roofs and water carry strokes.

**Faults, most important first**

1. **The strokes read as stains, not as paint.** On the walls the value jitter makes blotchy camouflage or marble patches (`finish.jpg` 1:1, hero front), not strokes running along the stone courses. The dabs are 20-30 px and regular, where KF36 and KF01 are 40-80 px, with visible ridges and colour shifts in the light areas. At phone size the finish disappears; only the blotches remain, as dirt. The sky strokes are faint, though the sky is the boldest texture in every painting.

   *Fix:*
   - Double the dab size (40-60 px on walls, 120-200 px along the wind in the sky) and halve the count.
   - Cut the value jitter in darks to ±4 %, and put hue and value shift mainly in the lights (±8 %, warm).
   - On walls, lock the stroke direction to the ashlar rows, and make the ridge (B channel) visible at 1:1.
   - Raise the sky stroke contrast to ±10 % value.

2. **The characters and the finish are not one system.** The characters have no strokes at all (see the style note above). This is the biggest gap in the whole set.

   *Fix:* apply EnvPaint to every character material (section 1, fault 2), using the same atlas, the same screen-size rule and the same terminator colours.

3. **The Kuwahara flattens and the cost doubled.** Kuwahara 5 smooths flat areas into clean vector illustration. The finish doubled the quay frame time (4.6 to 9.3 s cpu/4).

   *Fix:*
   - Kuwahara at size 3 on the environment, none on the sky or the characters.
   - Canvas tooth as multiply 0.15 in mids and lights only.
   - Bake the EnvPaint result (stroke texture times painted terminator) to image textures per static asset: quay facades, cloud, horizon cards. Only moving or relit surfaces should evaluate strokes at render.

## 6. Overall verdict

**Final key-frame dressing cannot start.** No asset reaches 7. The cloud (5) is the closest. Characters and sets do not share a style.

**Can start now, as layout only (not final look):**
- Camera and staging blocking with the rigged characters (the rig and hands are good enough to stage and time).
- The quay kit as set geometry.
- Cloud v2 placed for scale and composition.

This lets layout fix the camera and framing problems the client scored at 10/100 while the look improves underneath. Nothing rendered from it goes to the client as look.

**Must improve first, and how:**
- **Characters: method change in design, keep the rig.** Parameter tweaks will not reach the paintings. Design the heads from front and side orthographic drawings matched by overlay, rebuild the hair as clumps, and move every material to EnvPaint. The armature, the hands and the shape-key system stay. This has the longest lead, so do it first.
- **Painted finish: patch** (bigger strokes, calmer darks, bolder sky, baked textures). It must land on the characters at the same time, or nothing coheres.
- **Cloud: patch** (silhouette against the KF07 overlay, soft edges with sky mixed in, mauve shadows, no warts). About one day.
- **Near quay: patch** (9 bays by 5 floors, glowing windows, warm raking key, water columns and the rectangle bug, sage trees, people).
- **Far city wides: patch** (horizon blend, sky strata, lamp chains, the KF31 foreground) and move the far layers to projected cards for budget.
- **Region view: method change.** Replace the procedural terrain with a painted 2.5D matte: render a base, overpaint strokes, then camera-project. Or rebuild the field generator as described. The current build is not on the road.

**Gate before final dressing (unchanged):** each asset scores at least 7 from a fresh reviewer against the paintings, at 1:1 and at phone size. One 1080p test frame with 3 characters in the quay must fit 25 s measured on an idle 4-core machine, not as a cpu/4 estimate.
