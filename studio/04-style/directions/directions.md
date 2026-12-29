# Visual directions: three looks tested on the same three hard frames

## Progress log
- 07:20 Read review-keyframes-v3, review-bible-v2, the round-3 sheet, KF02/KF12/KF20 frames and cameras (keys3.py), script v8.
- 07:25 Searched for public material on SAND (HawaiiFeel/Aldizm, 2026). Web search found none: no write-up, stills or interviews. The look is reasoned from the description only (see the SAND note below).
- 07:30 Wrote the shared layout (dlayout.py: a city of district blocks, the one cloud, figures, the region) and the plumbing (dlib.py, dbuild.py). All three looks use this one layout.
- 07:40-08:00 Direction A (Afterglow). Built KF02, KF12 and KF20 and iterated them at half size. Four pipeline faults were found and fixed along the way:
  - Grid to Mesh leaves an empty material slot, so the cloud rendered in default grey.
  - Mesh to Points drops the material, so the points rendered grey.
  - The haze math node's clamp limited the distance to 1 m, so there was no haze. The KF02 renders before 07:55 had no haze.
  - SDF fillet opens holes in large clouds.
- 08:05-08:13 Direction B (Grains). Wrote b_wrap.py, which builds A's set and resamples every surface into screen-even grains.
  - Fixed: lattice moire (now hashed barycentrics).
  - Fixed: inward-wound meshes culled (trees, the KF12 wall).
  - Fixed: big ground quads too sparse (now subdivided by screen area).
  - Fixed: the water's material was mis-detected.
  - Fixed: the KF20 lights were buried under the land grains (now lifted).
- 08:15-08:21 Direction C (Miniature). Wrote c_wrap.py: the same set with physical materials, real lights, two bounces and tilt-shift. Fixes:
  - Type and tokens were casting shadows. They no longer cast shadows.
  - The KF02 sun was moved behind the set: lit facades put the line at 1.9:1. It now measures 9.3:1.
  - In KF20 the bulbs now sit on the exaggerated relief.
- 08:23 Re-saved the B .blend files without the grains: with grains they were 105-119 MB, which is over the 90 MB cap. The grains are made at render time from the recipe stored on the scene.
- 08:25 Made the sheet (directions-sheet.jpg), measured the type, judged every frame at full size and at 480 px, and wrote this document.

## What I could and could not learn about SAND
I could not play the film (the YouTube bot wall) and did not try to get around it. Web searches for the title, the makers and the chapter names returned nothing about it. What is known comes from its description:
- three.js
- 11,082 frames drawn in code
- MakeHuman base-mesh figures
- the Mona Sans typeface
- chapters that move from a grain of sand to silicon, a chessboard, proteins, "hands, faces, power" and a singularity

That points to a real-time WebGL look:
- simple, often unlit or lightly lit materials
- fog and depth
- bloom and particle fields
- a few strong lights
- figures read mostly by silhouette and pose, not by skin detail
- a slow camera

The appeal of such films comes from composition, light and restraint, not from modelled detail. That is the bar I judged against. I may be wrong about its specifics.

## The diagnosis this test answers
Every round scored lowest where a frame needs a lot of believable procedural detail: the city's windows, the region map, the rooms full of people. The strongest frames were the simple ones with strong light. So each direction is a way to need less modelled detail per frame while still looking finished.

All three directions render the **same layout, cameras, people and story staging**, so the comparison is about the look alone. The staging itself was also re-solved for all three. This applies to every direction, and it is where most of the gain over round 3 comes from:
- **KF02:**
  - The cloud stands 3.3 km up the river. Its base is just above the skyline and there is open sky round it, so it is no longer a lid.
  - There is one hero line. The words that used to float are gone; one thread of light runs from her window to the line.
  - The token flow rises only under the cloud, from lit windows there.
- **KF12:**
  - The neighbour stands in her own French window behind a party wall, at the rail, in profile. A phone glows at her ear.
  - Her voice leaves as one thread of light that becomes the words over the shaded wall.
  - Her (the protagonist's) window holds the right edge.
- **KF20:**
  - A night region instead of a node graph. It has a coast with a bay, rivers and a terrain relief.
  - Towns grow from street-grid cores with sprawl along the roads that leave them, and their edges are ragged.
  - Villages, road lights and farm lights fill the land.
  - Our city is warmer, and the cloud over it is a lantern lit from within.

Cameras: KF02 is (52, 10, 30) at bearing 297, pitch +7, 24 mm. That is 7 m off the key's camera, turned 8° left and tilted to frame the cloud. KF12 is 13.2 m off the facade, 21° east, at 76 mm. KF20 is the key's camera at 20 mm, with pitch -19 instead of -20.

## Direction A: Afterglow (light, silhouette and air)
**Why it can be finished with our tools.** Every surface is pre-lit emission. The light design is computed per vertex (value bands, sun rim, lamp falloff, the cloud's gold terminator and inner honey glow). A shader-side haze warms toward the afterglow. Only the river and sea take one glossy bounce, so lamps and windows mirror in them.
- Render cost: **8-20 s a frame** (KF12 8.3 s and KF02 14.0 s at 24 spp, KF20 19.7 s at 16 spp). That is under the 25 s budget with room to spare.
- People are silhouettes with a warm rim and a lit prop (a phone, a laptop). That sidesteps the peg-doll faces every review has punished. A silhouette needs only a good outline (profile, bun, elbow), and the SDF figure gives that.
- Detail is spent only where light lands: lit windows in clusters, the warm reveals and sill round an opening, the rail in silhouette, lamp reflections.

**How it serves the story and the notes.**
- The look is soft: dusk and air, no hard textures.
- The city reads as a skyline. Its layers fade into warm haze, the spire and dome are on the line, and few windows are lit.
- The cloud is the brightest form. Its silver lining faces the low sun and it glows from within at the base.
- Tokens and type are light, so figure-ground is built in: the subject is always the light.
- The palette can step through the colour script (dusk, night, the cooler 2017 morning, the warm end) without new assets.

**What it gives up.** Physical shadows (nothing casts on anything) and close-up texture. It will look stylised and graphic, not "rendered". Faces are never seen, so emotion comes from pose and staging only.

## Direction B: Grains (the world made of the tokens' grains)
**Why it can be finished.** It is A's set and light, resampled at render time into screen-even grains:
- about 0.3 grains per px² outdoors and 0.6-0.75 for close walls and land
- radius 1.0-1.7 px, brightness varied ±20% by a fixed hash
- the solid surfaces hidden

Type stays solid. Render is **7.6-10.3 s**, plus 3-13 s to make 2.7-5.0 M grains per frame (this would be cached per shot).

**How it serves the story.** It is the most SAND-like idea: the world is made of the same stuff as the words, so "a token is a piece of a word" and "the same words, passing through again and again" have a material meaning. At full size it reads as a pointillist painting. The cloud especially looks like a heap of light-sand, and the boxy city is softened by its grain.

**What it gives up.**
- At 480 px and on a phone the grain disappears and the frame is A with noise.
- Grains are see-through unless dense. That gives warm speckle leaks through walls (KF12) and gravel-like water unless it is special-cased (KF02 needed a separate reflection pass).
- Text sits on busy ground: B KF02 measures exactly 4.50:1, the limit.
- The delivery copy is a 720p H.264 encode. That will smear the grain into mush or make it crawl, and the grain's look depends on detail the encoder throws away.
- It also moves 3-5 M points per frame, and the .blend files only stay under the cap because the grains are made at render time.

## Direction C: Miniature (a lit model set, macro lens)
**Why it can be finished.** Physical materials (painted plaster, terracotta, slate, matte clay figures, cotton cloud, coated-resin water) under real lights:
- a low sun with true cast shadows
- the dusk sky
- the room lamp as a real bulb
- two diffuse bounces
- bevel-shader edges
- shallow depth of field that makes the set read as a model

People are coloured clay figures with a face, the best-reading people of the three (the neighbour's coral jumper, her face at the window). The miniature frame also makes boxes and ball trees read as intended charm, not as a game.

**How it serves the story.** It is warm and tangible for a general audience: real reflections of the cloud in the river, tree shadows on the quay. A toy world fits a film that explains a big abstraction.

**What it gives up.**
- Render cost is **37.5-50.3 s a frame at only 20 spp**, 1.5-2x the budget: about 54 h for 4,362 frames against about 30 h. Depth of field needs more samples, not fewer.
- Real light reveals the flatness of the procedural set more than A does: the plain wall in KF12 and the window grid on her block.
- The tilt-shift that sells "miniature" works on the city but not at KF20's scale. An aperture strong enough to show there makes the focus a band of a few km.
- The miniature idea changes the film's promise ("the world is a model"). That is a story decision as much as a look.

## Frame judgements (demanding art director, at 1920 px and 480 px; out of 10)
All nine pass the type rule as measured:

| Frame | Text | Em | Contrast | Halo ratio |
|---|---|---|---|---|
| KF02 | "hamburger near me?" | 70 px | A 4.73, B 4.50, C 9.28 | 0.99-1.15 (no halo or patch) |
| KF12 | "Running late." | 72 px | A 5.68, B 5.12, C 6.43 | 0.99-1.15 (no halo or patch) |

All text is title-safe.

| | KF02 (rise toward the cloud) | KF12 (a voice becomes text) | KF20 (industrial revolution) |
|---|---|---|---|
| **A** | **5.** Works: one clear read (river leads to cloud, line rises from her lit window), real air, lamp reflections, spire and dome on the line. Faults: the cloud's surface is uniform bubble-cauliflower ("popcorn", seen before); the motes pile up under the base into a glittering ring that reads as a lit disc or UFO underside; the near block is still a window grid; the towers are plain boxes. At 480 the read holds: cloud, river, line. | **6.5.** The best frame of the nine. A clean silhouette in a lit doorway, profile, phone glow at the ear, rail in silhouette, warm spill on the reveals, one thread to the words. Faults: the dark cupboard slab behind her; the downpipe splits the frame; the wall is flat, with no surface or ashlar; her own window glass is an opaque blue panel; the thread's start reads as a hook. At 480: excellent. | **6.** A believable night aerial: ragged towns grown along roads, villages and farms, a bay, rivers that hold the sky, the afterglow band. Faults: the cloud is about 90 px and reads as a glowing rock or meringue; the big near coastal town shows its street grid as hash marks; the land relief is invisible; the coast still shows faint polar-grid steps. At 480 it reads as "lights across a land". |
| **B** | **4.5.** At full size the grain cloud is lovely and the river reflections work. The near roofs are a speckle field; type at the 4.50 limit. At 480 it is A with noise. | **5.** Same staging as A. The grain adds texture but leaks warm speckle through the wall. The voice as drifting grains is the only distinct B idea here. At 480, A. | **5.** As A, with grainy land. The grains bury small lights unless the lights are lifted. |
| **C** | **5.** Real reflection of the cloud, tree shadows, a warm model look. The cotton cloud with its glowing base reads as a lamp; the depth of field is mild. Text 9.3:1. At 480 the warmest frame. | **5.5.** The person reads best (clay figure, coral jumper, her face at the window); the plaster wall is plain and large; the room lamp is real. 50 s. | **4.5.** Lights fine, but the "miniature" is not visible at this scale (a slate-grey relief with a thick coast cliff); depth of field too weak to sell it. |

Calibrated to the round-3 scale (round 3: 21/100; best frames KF04 and KF28 at 6): A about 55-60/100 on these three frames, C about 50, B about 48. Round 3's KF02, KF12 and KF20 scored 4, 3 and 3. These scores are mine. A fresh reviewer should score them cold before anyone relies on them.

## Recommendation: Direction A (Afterglow), with two borrowings
1. **Why A.**
   - It is the only direction that is under budget everywhere (8-20 s).
   - It makes its own appeal from light and composition, not from modelled detail, which is the exact weakness of the last rounds.
   - Its silhouette people turn the peg-doll problem into a strength: KF12 at 6.5 shows it.
   - It holds up at 480 px and will survive the 720p encode (smooth gradients, few fine textures).
   - It is the closest to what a code-drawn film like SAND can do well: few shapes, strong light, air.
2. **Borrow from B only for the tokens.** The cloud and the words can be made of grains at the moments the script is about tokens: line 3 "a token is a word, or a piece of one", and the cloud's growth in lines 5-11. The world stays solid. That keeps B's best idea without its encoding and legibility risks.
3. **Borrow from C only the colour figure for the two or three shots that need a face:** her close-up at KF01/KF35, and maybe the family at KF34. Light the figure inside A's pre-lit set with a numpy lamp falloff, as KF12's room already is. C itself should not be the film's look, on cost alone.

**Risks with A, and what they need before the film is built from it:**
- **Sameness over 2:25.** One dusk palette and silhouettes could flatten the film. The colour script must step clearly: dusk, deep night for the region, the cooler 2017 morning light in Act 3, and a warmer end. The silhouette needs at least two treatments (backlit at windows, rim-lit outdoors).
- **The near city still betrays its boxes** wherever the camera comes close (KF10 roofs, KF33, KF02's near block). The fix is design, not shader:
  - Keep the generic city in haze and silhouette.
  - Hand-design the four near hero buildings with real architectural shape (her block, its neighbours on the quay, the 2017 office, the station): cornices, window reveals, roof furniture. Only these are ever close.
- **The cloud is not yet good enough.**
  - Its surface needs fewer, larger forms (one generation of children over broad masses, with the small heads cut by about 60%).
  - The token flow must fade before the base so no lit ring forms.
  - Its size and distance must be fixed once so it reads the same in KF02, KF17 and KF20.
- **Text on mixed ground.** A_KF02 passes at 4.73:1, but the line sits over roof edges. Each shot's type placement must be planned over the shaded mass, and measured on every frame of the move, not only the key.
- **Bias in this test.** A got the most iteration time: it was built first, and B and C wrap its set. B and C were judged on fewer passes. A fair re-test would give C its own sun design and a stronger depth-of-field solution before ruling it out on look. The cost case against C does not depend on this.
- **SAND unseen.** If the client's reference turns out to be photoreal-lit or texture-rich, A's graphic restraint may read as too simple. Ask the reviewer who can see the film (or the client's own words) to confirm that "light, air, restraint" is the quality he means.

## Files
- `scripts/`
  - `dlayout.py`: layout (city, cloud, figures, region; fixed hash)
  - `dlib.py`, `dbuild.py`: plumbing and builders
  - `a_common.py`, `a_kf02.py`, `a_kf12.py`, `a_kf20.py`: direction A
  - `b_wrap.py`: direction B, A's set plus grains made at render time
  - `c_wrap.py`: direction C, A's set plus physical materials and lights
  - `dmeasure.py`: the type check, plus the 480 and 390 px copies
  - `sheet.py`
- Running the scripts:
  - `python3.13 a_kfNN.py [pct] [spp]`
  - `python3.13 b_wrap.py NN [pct] [spp]` (env `B_RHO`: 0.3 for KF02, 0.75 for KF12, 0.6 for KF20)
  - `python3.13 c_wrap.py NN [pct] [spp]`
  - always with `MESA_SHADER_CACHE_DISABLE=true`
- `renders/`: `{A,B,C}_KF{02,12,20}.png` at 1920x1080, with `_480` and `_390` copies, and `timings.json` (build, render, spp, grains).
- `{A,B,C}_KF{02,12,20}.blend`: 3.6-47 MB each, with no .blend1 files.
- `directions-sheet.jpg`: the 3x3 grid, labelled.

## Sources
- Web searches (Dec 29, 2026) for "SAND" short film three.js / HawaiiFeel / Aldizm and its chapter titles returned no page about the film. Results seen: https://higgsfield.ai/@chaseai/blogs/forget-blender-threejs-claude-is-the-new-ai-video-meta (about another film, not SAND), https://tympanus.net/codrops/2026/10/12/chasing-the-moment/ (unrelated three.js film).
