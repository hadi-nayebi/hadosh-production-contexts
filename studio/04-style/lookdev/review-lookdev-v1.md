# Look development review v1 (cold art director)

Reviewer: a fresh art director. I did not build these assets or write earlier reviews.
Material: the 8 concept paintings and `concepts.md`; `cloud-sheet.jpg`, `people-sheet.jpg`, `city-sheet.jpg`; full-size renders `cloud_street`, `cloud_kf36look_sky(_paint)`, `city_kf16_cloud`, `city_kf31_cloud`, `city_quay(_paint)`, `people_window(_paint_s4)`, `people_size`, `people_typing`, `people_board`, `people_dish`, `people_phone`, `people_faces`, `people_lineup`; 1:1 crop strips I made (render / painted / concept side by side) for the quay facade and the cloud crown. Each was judged at full size and at about 25 % (phone size).
Scored before reading `lookdev.md`. I read it afterwards only to check the render times and how the people are built.

Scale: 10 = as appealing and finished as the paintings; 7 = good enough to dress final key frames from; 5 = clearly on the right road; 3 or less = wrong road, or far from the bar.
Calibration: the client scored the animatic 10/100 ("no style, no skin or texture") and the v4 key frames got 24/100 cold. Internal reviewers have scored 90 where the client gave 10, so I score low on purpose.

## Scores

| Asset | Score | One line |
|---|---|---|
| Cloud | **4 / 10** | Right colours and one design, but the form is a lumpy potato, the light is muddy and the edges are soft fog. |
| People | **2 / 10** | They read as toy mannequins (Mii or Roblox), not as the paintings' characters. The way they are built also cannot animate. |
| Far city: wides | **4 / 10** | A believable procedural aerial, but it reads as a game-engine city with no value design, not as a painting. |
| Far city: near quay | **2 / 10** | Blank planes with punched holes, lollipop trees and a mirror river. It is a greybox beside KF36. |
| Painted finish (Kuwahara) | **2 / 10** | It smears the render a little. It does not paint it. |

If key frames were dressed from these assets now, I would expect the client to score about 20-25/100, level with v4.

---

## 1. Cloud: 4 / 10

**What works.** It is one cumulus with one design, seen from every view. The lilac, rose, peach and cream ramp is the right family. It reads as a cloud at phone size, and it is far better than v1's grey cauliflower and v4's glossy blob. At mid size in frame (KF16) it fits the budget.

**Faults, most important first**

1. **Form: no hierarchy and no base.** Every lobe is a round bump of about the same size, so the silhouette is a lumpy potato or popcorn ball. It has no flat, darker base; the underside bulges. Seen from below (KF31) it reads as a loaf of bread. In KF07 and KF36 the cloud has 3-5 big crowns stacked up and to one side, mid heads only on the upper and sunward surfaces, many small scallops along every rim, and a nearly flat, darker base.
   *Fix (lcloud.py):* clip the field below a base altitude with a smooth-max plane (soft skirt of about 30 m) so the base is flat, and let the ramp put it at the mauve end. Rebuild the heads as three generations: 3-5 crowns at 0.5-0.7 of the mass, stacked up and leaning toward the camera's left; 15-25 mid heads at 0.2-0.35, only where the surface normal has z > 0.2; 60-120 scallops at 0.06-0.12, only on the silhouette band (place them where the normal is near perpendicular to the main camera axes). Vary the size inside each generation by ±30 %, seeded and fixed. Check the silhouette against KF07 by overlaying the alpha at the same framing.

2. **Light and value: the tops are not lit, and the ramp goes muddy.** The value range is compressed: shadow sides sit at about 55 % luminance and the lit faces at about 75 %. The cream lands in blotches across the middle of the body, not on the tops. On the left flank the mix of cream and mauve passes through a sickly olive (visible at 1:1 in `cloud_kf36look_sky`). There is no bright rim on the scallops. In the paintings every upward-facing cap is cream-peach, the middles are rose, the underside is lilac, and each scallop has a thin bright edge.
   *Fix:* index the ramp by a painter's term per lobe, not by the blurred gradient: `t = 0.55*clamp(dot(n_lobe, sun)) + 0.35*clamp(n_lobe.z) + 0.10*(1 - AO)`. Push the ends apart (base about 0.40 luminance, caps about 0.90). Add a rose stop (#D99AA5) between peach and mauve, and interpolate the ramp in a perceptual space (Oklab) or with more stops, so no step passes through green. Add a rim term that peaks where the density gradient is perpendicular to the view ray, tinted cream and 2-4 px wide at 1080p.

3. **Edges are soft fog, and big framings go over budget.** The volume reads out of focus next to the paintings' crisp, scalloped, stroked rims. Framings where the cloud fills the frame take 29-41 s, over the 25 s budget.
   *Fix: keep the design and change how it is rendered.* The cloud does not deform (it only drifts and scales), so mesh the SDF once (marching cubes is fine for a static asset) and decimate it to about 200k tris. Shade it with an emission shader that reads the ramp above, add a thin outer volume shell (5-10 m) only for edge softness, and put brush strokes in the material (see section 4). Expected time: 2-6 s at 1080p in any framing, with crisp edges.

## 2. People: 2 / 10

**What works.** The faces are lit and readable. Her size in the window test is on target: head to sill is 38.6 % of frame height and her head is 217 px tall, more than the roughly 170 px head in concept KF01. The board staging now reads ("cup" sits in the blank, at her hand). The hands meet the dish. The cast spans ages and skin tones.

**Faults, most important first**

1. **Design and appeal: generic mannequins.** All nine share one body, one proportion (small head at about 1:7), tube limbs, cylinder necks, the same turtleneck and the same stance (`people_lineup`). Hair is a smooth helmet with no clumps or flyaways. The eyes are small, flat discs under heavy single-stroke brows; in the window test one brow is raised higher than the other, which reads as a smirk. Glasses read as tear streaks at 960 px (`people_dish`). Beside KF01, KF12, KF26 and KF36 (bigger heads at about 1:5.5, large eyes with a catchlight, rosy cheeks, a nose tip, clumped hair, chunky knit) they read as a toy or mobile-game cast. That is the client's "no skin, no texture" note again.
   *Fix: rebuild from a new approach (section 5).* Write a design sheet first, measured from the paintings: head-to-body ratio 1:5.5 for adults and 1:4.5 for the child; eye height 0.14 of the head and eye width 0.2 of the face, iris 70 % of the eye with a fixed catchlight; cheek blush at the eye's outer corner; hair built as 8-15 clumps with 3-5 flyaway strands; at least 3 body types and 4 garment silhouettes (knit jumper with a rolled hem, cardigan, shirt with rolled sleeves, dress).

2. **Surfaces: plastic-smooth skin and cloth.** Skin, jumper, trousers and hair are untextured gradients. Nothing carries the paintings' strokes, knit ribs or hair strands. The Kuwahara filter cannot invent these (section 4).
   *Fix:* UV-unwrap the new base meshes and give each material painted texture layers: skin with a warm/cool hue jitter of ±3°, blush and a terminator tint; knit with a rib normal and 1-2 stroke colours; hair with a clump-aligned stroke normal (anisotropic, along the clump's UV v) and a sheen band. Author them procedurally in Python as stroke atlases baked into images, one set per character.

3. **Hands and poses: mittens and stiff acting, and the build cannot animate.** The typing hands are hidden behind the laptop, though KF01's point is the face and the hands on the keys together. Hands at distance are mittens. The phone pose wraps the arm behind the head with the elbow pointing up, so it reads as scratching the neck. The lineup is symmetrical and rigid. Worse, `lbody.build()` re-meshes each pose with marching cubes (4 mm voxels, and the pre-light is 20-200 s per set by Python ray casts). Each frame of animation would be a new mesh with new topology (surface shimmer and crawling shading) and would need a new pre-light. That cannot reach 25 s/frame.
   *Fix:* a rigged base mesh (section 5). Stage KF01 at 3/4, camera about 30° off the window axis, her on the right third with face and hands both visible above the laptop lid. Pose every shot with a line of action, head tilt 5-15° and weight on one side; never square to camera.

**Pipeline and budget note.** Pose renders are 960x540 at 2-6 s, which means about 10-25 s at 1080p before the painted finish. The lineup is 12 s at half size (about 48 s at full). A posed, relit frame is over budget even before animation.

## 3. Far city: wides 4 / 10, near quay 2 / 10

**What works (wides).** The river as a leading line, block-height rhythm, gabled old town versus mid city, landmarks (spire, clock tower, dome), roof gardens and warmer windows. KF16 reads as a real city under one cloud. It is a big step from v1's carpet of boxes.

**Faults (wides), most important first**

1. **No value design.** Everything is mid-value beige-grey. The lit windows are evenly scattered pin dots. The haze is a uniform wash. Concept KF02 turns the far city into 3-4 hazy lilac value bands, and the light comes in clusters (quays, streets, a few blocks), not as confetti.
   *Fix:* use the mist pass in the compositor to map depth to 4 stepped bands (near: full colour; mid: 40 % toward #9C8FB5; far: 70 %; horizon: 90 %), with soft steps 30 px wide, not a linear fog. Cluster the window lights along streets and quays with a street-distance falloff, raise their emission 2x and add a Glare node (Fog Glow, threshold 1.0, size 6) so each cluster glows. Drop the near-ground roofs one value step.
2. **The new town is still a sea of boxes, with generic towers.** This is the client's own "sea of windows" note. Identical flat-roofed slabs fill the right half of KF16.
   *Fix:* cap flat roofs at 30 % within 800 m of camera. Add roof furniture (parapets, stair houses, water tanks) on the rest. Cut the grid with 2 diagonal avenues and 3 squares with trees. Give the 3 towers distinct tops (crown, setback, spire).
3. **The horizon band and the park read as bugs and planes.** The horizon has rectangular skyline-card blocks in a grey strip. In KF31 the park is one flat green with clone trees of one colour, and the path is a thin white line. The foreground roofs in KF31 are clean untextured boxes cut by the frame edge.
   *Fix:* replace the horizon with painted 2.5D cards: soft hill silhouettes plus far domes, with a gradient alpha and no hard rectangles. Give the park grass a large-scale mottle (two noise scales, ±8 % value), tree colour variation of ±10 % hue, and a gravel path 3x wider with a warm edge. Reframe KF31 so no untextured roof is cut at the bottom edge, or dress those roofs as hero buildings.

**Faults (near quay, against KF36), most important first**

1. **Facades are blank planes with punched holes.** There are no frames, sills, lintels, shutters, curtains, balconies, flower boxes, lit interiors or people in windows. The wall has no stone or render texture. Side by side at 1:1 with KF36 it is a greybox. The quay wall and kerb have no stonework and the lamps are 3 px dots.
   *Fix:* build a hero facade kit (modelled modules, not boolean holes): a window module with frame, sill, lintel and casement; 3 lit-room interior cards (curtain, lamp, plant) behind the glass; a shutter pair; a wrought-iron balcony; a flower box; a dormer. Wall materials: ashlar or render with painted strokes. Use it for the first 2-3 rows of buildings in any quay or street shot, and keep the procedural kit behind them. Add a quay wall of coursed stone, lamps with a 20 px glow, and 4-6 people from the new cast.
2. **The trees are lollipops.** Smooth olive blobs on stick trunks, dark, one design.
   *Fix:* build crowns from 40-80 leaf-clump cards (alpha-painted clump texture, 3 variants) on a branching trunk of 3-5 limbs. Light the clumps warm on top and lilac underneath. Use 4 tree designs and scale variation of ±20 %.
3. **The river is a perfect mirror, and the frame takes 60 s.** There are no ripples, the reflection is as bright as the subject, and there are no lamp streaks. KF36's water is darker, with horizontal ripple bands and long warm vertical streaks under every light.
   *Fix:* do not ray-trace the reflection. Render a flipped, half-resolution pass of the city, then in the compositor displace it with stretched noise (1:20 horizontal) and darken it 30 %. Add vertical streaks from each lamp and lit window (stretch each light 8x vertically with a directional blur). This also takes about 40 s off the quay frame.

**Budget.** KF16 30 s and KF31 31 s are over the 25 s budget. The cloud as a mesh (section 1) and the reflection as a composited pass bring both under it.

## 4. Painted finish (Kuwahara): 2 / 10

**What works.** It is cheap (2-3 s per frame). On the sky it gives a slight directional texture. Masking faces at a smaller size was the right instinct.

**Faults, most important first**

1. **It smears and does not paint.** At 1:1 (my crops) the filtered quay and cloud look like the render slightly out of focus. The facades stay flat, the trees stay smooth, and no stroke is visible at phone size. The paintings' look comes from strokes that follow each form, with colour jitter inside the strokes. A post filter cannot add information the render does not have.
   *Fix:* put the strokes in the materials. Generate a stroke atlas in Python: 64 elongated dab stamps with ragged alpha, each with ±4° hue and ±6 % value jitter. Bake stroke textures per asset class and orient them along the form. Facades: along the ashlar rows (UV u). Cloud: along the lobe silhouette, the tangent perpendicular to the lobe normal projected on the view plane. Sky: along the wind. Skin and cloth: along the UV flow of the base mesh. Then use Kuwahara only to unify (size 4-6).
2. **The horizontal underpainting fights the forms.** The underpainting's horizontal dabs run across the cloud's round lobes and the vertical facades, and read as horizontal scan smears on the cloud crop.
   *Fix:* remove the screen-space underpainting once the material strokes exist. If any remains, orient it with the structure tensor of the render (Kuwahara's anisotropic mode already computes it) so it follows edges.
3. **One setting cannot fit faces and environment, and the canvas does not show.** At size 10 faces smear. At size 4 the environment is untouched. The canvas at 0.08 cannot be seen.
   *Fix:* composite per layer with object-index masks: characters size 3, environment size 6, sky size 8. Raise the canvas tooth to 0.12 and multiply it only in the mid and light values (it should not grey the darks).

## 5. Overall verdict

**Key-frame dressing cannot start from these assets.** At phone size the cloud reads, the city wides read as a generic game-engine aerial, the quay reads as a greybox and the people read as toys. Dressing now would repeat v4 (24/100) with better colour.

**Rebuild, not patch:**

- **People: rebuild from a new approach, first, because it has the longest lead.** SDF plus marching cubes per pose is a dead end. It cannot animate (topology changes every frame), it cannot carry UV textures, it cannot be re-lit each frame in budget, and it produces the mannequin look. Replace it with a quad base mesh with subdivision and an armature:
  - Build the body in Python with Blender's Skin modifier on a vertex skeleton. It gives a clean quad cage plus an auto-armature. Apply it, add Subdivision Surface level 2, and shape it to the design sheet with shape keys and proportional moves.
  - Build a purpose-made quad head (a subdivided cube reshaped by a scripted vertex map), with eye sockets and separate eyeballs.
  - Build hands as a 5-finger quad cage with finger bones.
  - Cloth as separate shells with a Shrinkwrap modifier and hand-placed fold shape keys.
  - Light them with real Cycles lights on their own view layer (2 bounces, 32-64 spp, denoise only that layer), composited over the pre-lit environment.
  - Time a posed 1080p frame before building the cast; the target is 12 s or less for the character layer.
  - If the team's rules allow a download, the CC0 Human Base Meshes bundle from Blender's asset site would be a faster starting cage. Otherwise use the Skin-modifier route above.
- **Painted finish: change the approach (strokes in materials) in parallel,** because every asset depends on it.
- **Cloud: keep the design, patch the form and the light, and change how it renders** (meshed surface plus a thin shell). About 1-2 days.
- **City: keep the procedural kit for wides and patch it** (value bands, light clusters, painted 2.5D horizon cards). Add a new hero-facade and tree kit for every near shot, and a composited water reflection. Far layers beyond about 2 km can be painted 2.5D cards, rendered once and reused.

**Order:** people rebuild and the stroke-material system first, then cloud v3, then quay hero kit, then wides. The gate before dressing: each asset scores at least 7 from a fresh reviewer against the concept paintings, at 1:1 and at phone size, and fits 25 s/frame at 1080p.
