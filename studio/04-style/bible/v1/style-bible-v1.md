# Quadrillion: style bible (visual development, Dec 28)

## Progress log (kept so the work survives a cut)
- 12:00 Read review-style-v3 (whole), v1, v2, style guide v3, PLAN change of order, shot plan §1/§2/§5/§5.0, script v8. Research: Wing It! shading blog (EEVEE, paper texture in shader, Kuwahara), Project Gold cloud brushstrokes (EEVEE), Sprite Fright lighting (Cycles 200 spp + OIDN), Blender Kuwahara node, Brushed Shading (brushed normals, works in Cycles).
- Plan: render-rule test (scripts/rr_test.py) first, then cloud sheet, characters, city sheet, colour script, reference board, bible.
- 13:10 Built the kit: scripts/blib.py (painted material system, 5 render rules), bgeo.py (buildings with real openings, sash/casement windows, sills, lintels, bands, mansard/pitched/flat roofs, street, lamp, trees), bpeople.py (soft puppets, IK poses, faces, expressions), bcloud.py (one cloud design: metaball masses + displacement + pouches; painted cloud ramp). rr_test.py builds the corner scene; run_rr.sh renders every rule at 1080p cold+warm (renders/rr/, log.txt). Batch started 13:12.
- 14:05 Render-rule batch at 1080p (warm s/frame): emit 17.3, real 90.2 (OIDN 85.4: noisy without), paint 37.7, toon (Cycles Toon BSDF + real key) 109.4 (OIDN 151.6), paint + Kuwahara 57.2, EEVEE Shader-to-RGB 63.0 (cold 148.5). Real-light rules are 2.5-6x the 25 s budget. Paint is closest; it lacks cast shadows -> added bshadow.py (key shadows baked per act into a vertex attribute by ray casting, zero render cost) and AO samples 4; testing paint+keyvis and a flat-texture floor (what baked textures approach).

- 15:40 Look pass (brick at 28 % coursing, calmer grain, SW key 22 deg, sky wisps, lamp halos); cloud rebuilt as a bank of cumulus cells with honey glow pockets (not a seam network); people rebuilt with swept limbs (no joint bulges). Sheets composed by scripts/make_sheets.py.
- 16:30 All sheets rendered and composed; measurements in appendix C. Bible written.
- 16:50 Type placement finding (sky behind cream text fails at 3.0:1; moved against shaded brick: 11.5:1); brick coursing lowered to 28 %; subtitles wrapped; doubts written (appendix F). DONE.

---

# The look, on one page

**One sentence.** Quadrillion looks like a painted storybook made in 3D: soft, rounded, hand-made forms; painted light that always has a
direction, with cast and contact shadows in a warm mauve (never black); a painted dab on every large surface; no outlines; a quiet dusk
city as the stage, and one luminous character, the token cloud, whose honey light is the only warm accent outdoors.

**Render rule (decided by test, appendix A): "painted light, baked", in Cycles.** Every surface is shaded by the painted colour model in its
shader (emission output, so no light-sampling noise): an analytic key direction per act, a painted ramp from the shadow colour to the lit
colour, brushed normals that break the terminator into strokes, the sky fill from above, a rim on silhouettes, depth haze. The two things
an emission shader cannot see are baked once per asset and act: the key's **cast shadows** (`keyvis`, rays toward the key over its 10 deg
angular size) and **contact occlusion** (`aovis`, 1.4 m), both as vertex attributes (`scripts/bshadow.py`); the procedural albedo and
height are baked to image textures at the asset stage. Measured: **21.1 s a frame** at 1920x1080, 16 spp, worst case (box-projected
lookups); real lights cost 85-90 s (Cycles) and 63 s (EEVEE), so they are out. The look is the same as EEVEE's Shader-to-RGB look
(compare render-rule-test.jpg (c) and (g)), at a third of the cost and with no noise.

| Topic | Rule |
|---|---|
| **Shape** | Soft and hand-made. Buildings: rounded corners r 0.22-0.35 m, bands with soft profiles, roofs overhang 0.3 m, a fixed lean of at most 0.25 deg per building (from its id). Cloud: big masses, heads at three scales, flat base. People: rounded masses, 5 heads tall, large head and hands. Nothing sharp, nothing ruler-perfect, nothing random (every variation is a hash of an id). |
| **Edges** | No outlines anywhere. Form edges read by value (lit plane against shade plane), by the rim (warm on silhouettes against the key), by soft bevels catching light, and on the cloud by a painted, dab-broken alpha edge. |
| **Surface** | Every surface over 10 % of the frame carries painted dabs in object or world space (stable in motion) plus a fine material tooth: fine grain 1.5-4 %, mid relief 3-8 % (appendix C method). Brick shows its coursing at 28 % under the dabs, stone at 55 %; plaster is mottled and rain-washed; cobbles are stones with soft joints. One screen-space paper grain at 1.5 % (fixed seed) is added at the composite. |
| **Light** | Key per act (table in section 4), shadow colour warm mauve, contact occlusion tinted, rim from the key on silhouettes, the sky fill from above. Lit and shaded faces of one material differ by at least 1.6x in luminance. Cast shadows always (baked). |
| **Atmosphere** | Depth haze in the shader toward the act's haze colour: 30 % by the far side of every stage (about 250 m at street scale, 3 km at city scale, 60 km at region scale); far things lower in contrast and warmer-cooler toward the sky. No volumes. |
| **Colour** | Stage at about 0.4 of full saturation; the one meaning per colour of shot plan 2.2 kept (cream words, honey tokens, electric current, ink). Colour script: colour-script.jpg. |
| **Type** | Lora SemiBold, cream light #FCF3E0 (words) emissive, never graded, em >= 63 px, inside title-safe, ring contrast >= 4.5:1, no halo or patch; board in Nothing You Could Do. No on-screen text says the model "learns". |
| **The cloud** | One design (cloud-model-sheet.jpg). |
| **People** | Soft puppets with swept limbs (character-sheet.jpg). |
| **City** | Three districts, a landmark set, her block, the 2017 house, the power station (city-sheet.jpg). |

---

## 1. Render rule

See appendix A for the full test. Decision and reasons:

1. **Appeal.** The look needs light with a direction, cast and contact shadows and painted surfaces. The emission-only rule had none of
   them (render-rule-test.jpg (b)); the painted rule has all of them (g).
2. **Noise and flicker.** At 16 spp a real-light render is grainy without a denoiser (a), and OIDN on a moving shot smears and flickers
   (style guide v3 §9.2 measured this for glyphs). The painted rule samples no lights: its only noise is anti-aliasing, so the 16 spp
   frame is clean without a denoiser.
3. **Cost.** Measured floor (flat textures, 960x540 x 4): emit 9.0 s, painted 9.9 s, Cycles real lights 64.8 s, EEVEE 93.2 s. With the
   bible's textures as image lookups (box-projected, worst case) the painted rule measured **21.1 s**, under the 25 s budget. UV-mapped
   bakes take one lookup instead of three, so the asset stage should land nearer 13-15 s; the stage-5 test shot must confirm it with
   motion blur and re-sync before any shot is built.
4. **Control.** The key direction is an artistic choice per act (a painted cheat where the physical sun is below the horizon), the
   ramp is a palette, the shadow colour is a swatch: every value is named and seeded, so randomness stays under 1 %.
5. **Cost of the choice (honest).** Baking adds a step per asset and act: `keyvis` (about 15 s for 90k vertices in Python) and
   `aovis` (about 12 s for 33k). Moving objects (people, the cloud's churn) re-bake per frame or use the live AO node (people are small
   on screen; measured cost of the AO node at 4 samples: about 2.4 s a 960x540 frame over the whole frame, so on figures alone it is
   negligible). Kuwahara (f) is rejected: +20 s and it smears type and far windows.

## 2. Shape language and edges

- **Buildings**: soft solids. Corners are quarter-round columns (r 0.28 m; 0.5 m far), plinths, string courses and cornices are rounded
  prisms proud of the wall (0.05-0.30 m), roofs overhang 0.3 m and carry chimneys or plant boxes. Real window openings with 0.26 m
  reveals, frames and glazing bars, sills proud 0.09 m. The silhouette against the sky is a skyline of roof shapes (mansards, gables,
  set-backs), never a box edge.
- **The cloud**: masses wider than tall (ellipsoid heads 1.25:1:0.78), heads at three scales embedded in each other, one tower per bank,
  a flat base with soft pouches. Cauliflower relief on the tops only.
- **People**: round heads (head 1/5 of height), soft tapered torsos, limbs as one swept tube each, large mitten hands with a thumb,
  big rounded shoes. Every joint is inside a continuous sweep or an overlap.
- **Edges**: no line art. Grease Pencil is kept for the 2017 board's marker only (shot plan §5.1 #15).

## 3. Texture and surface rules (measurable)

| Surface | Recipe (scripts/blib.py) | Minimum |
|---|---|---|
| Brick (old town) | Brick texture 0.23 x 0.077 m at 28 % over the brick colour, painted dabs 0.3-1 m (+-11 %), mottling (+-8 %), height from courses and dabs | fine 1.5-4 %, mid 3-8 % on any wall > 10 % of frame |
| Plaster (mid city) | base colour, dabs 0.15-0.8 m (+-9 %), mottling (+-7 %), vertical rain-wash (+-6 %), fine tooth (+-2.8 %) | same |
| Stone (new town, her block) | coursing 0.9 x 0.42 m at 55 %, dabs (+-8 %), mottling, tooth | same |
| Roofs | slate or clay courses along the eaves, dabs (+-10 %), mottling (+-12 %) | same |
| Cobbles, paving | Voronoi stones with soft joints, dabs (+-10 %) | same |
| Cloth | 2-3 soft fold shapes (stretched noise, never stripes), fine weave (+-3 %), dabs | visible folds at 150 px |
| Hair | masses with soft strand grooves (+-7 %) | grooves read on close-ups only |
| Skin | smooth, faint dabs (+-4 %), cheeks warm | no texture noise on faces |
| Cloud | dabs scaled to distance (150 m at the deck), brushed normals 0.06, value groups from the ramp, cauliflower relief on up-facing parts | no fleece: fine grain under 4 % on the cloud |
| Water | the sky's colours by view angle, horizontal ripple dabs that break the reflection into strokes | never a flat fill |
| Screen | one fixed paper grain at 1.5 % in the composite | <= 2 % |

Every pattern lives in object or world space, so it stays on its surface in motion (no swimming); nothing is reseeded per frame.

## 4. Lighting design per act

The film's camera faces west, into the afterglow (shot plan §1). So in Act 1 and Act 4 most things are seen **against the key**: the faces
turned to the camera are in the warm mauve shade, the crests, roofs and silhouettes carry a warm rim, and the lit faces are the ones
turned south and west. That contre-jour structure is what makes the city read as a skyline (lit tops over a quiet shaded base) and keeps
the stage quiet behind the characters.

| Beat | Key (direction, colour x albedo) | Shadow colour | Fill (sky from above) | Rim | Haze |
|---|---|---|---|---|---|
| Act 1 dusk (0:00-0:38) | afterglow, west-south-west, painted at 20-25 deg up, #FFDCBC x 1.10 | #6B5A78 | #8E86B0 x 0.22 | #FFC79A | #A99CB4 |
| Act 2 rose dusk (0:39-0:58) | the same direction, #F6BFA0 x 1.0 | #5E4A6E | #8A76A8 | #FFB48C | #9C86AA |
| Act 2 blue hour, the power station (0:58-1:09) | #C8B8D8 x 0.85; electric #CFE0F2 on wires only | #47496E | #6670A0 | #C0C8F0 | #6E74A0 |
| Act 2 above the deck and from space (1:09-1:23) | the limb's band, raking, #F0B890 | #3E3E62 | #4E5888 | #FFC090 | #2E3456 (40 km) |
| Act 3 night outside (1:23-2:00) | moonlit sky, #8E9CC8 x 0.55 | #33354E | #465080 | #8EA4D0 | #3A3E5C |
| Act 3 the 2017 room | the brass lamp, front-left, #FFD49A x 1.1, contact occlusion 0.4 m | #5E4A52 | #6E6A8E x 0.18 | cool window rim #9FB2D6 | none |
| Act 4 return to dusk (2:00-2:25) | west, #FFD0AE x 1.05 (a touch warmer than Act 1) | #62527A | #8A80B4 | #FFC294 | #A294B6 |
| Rooms at dusk (lines 14-17, 38) | the room's lamp, #FFE0B8 x 1.05 | #6E5C74 | #8A92BC | cool window rim #C8D2F4 | none |

## 5. The token cloud: one design (cloud-model-sheet.jpg)

- **Form** (`bcloud.puffs_bank`, `puffs_cumulus`, `cumulus_mesh`): the deck's face is a bank of overlapping cumulus cells, each with base
  masses, mid heads and crest heads (three scales, unequal spacing), one cell towering. A flat base at 600 m with soft pouches (cells
  85 m, depth 24 m, size varying by a coarse hash). Metaball union, then displacement: one broad octave everywhere, two finer octaves
  on up-facing surfaces only (cauliflower tops, smooth sides).
- **Value groups** (`mat_cloud`): shadow #8E7C9E -> soft mid #C9A9B8 -> a crisp step to lit #F2D3BE -> top #F6E6DA; the sky lights the
  tops (so with the key behind, tops stay brightest: R83-2); the foot darkens toward #B8A4B4 x by height; the underside is dark
  mauve-grey #4E4058 with pouch bellies lit softly from the west (#5E4C62); a warm rim #FFE4C2 on crests and tops only.
- **Honey** only where light from within leaks through: **glow pockets** on the underside (soft round pools at about half of the
  points of a 380 m lattice, never a network: a network read as honeycomb), the newborn seed and the film (a uniform inner glow,
  glow 0.45-0.6). Never on lit tops.
- **Edges**: a painted silhouette (alpha from facing over 14 %, broken by the dab field).
- **Appearances**: face side-on (backlit), three-quarter below, underside from below, top from above, the seed (flat-based, wider than
  tall, motes rising in five lanes leaning 35 deg), the film (a thin translucent honey sheet with a continuous lobed roll at its
  front), the rain (one faint honey thread per roof, beads sliding down; never crossing, never over streets).

## 6. Characters (character-sheet.jpg)

- **Approach**: the shot plan's puppet approach is kept (procedural loops, exact poses), but the parts are no longer rigid: each limb is
  one tube swept through its IK chain every frame (`bpeople.sweep`), so no joint ever shows, and torsos are lathed clothing shapes. This
  replaces both the metaball sheet (v3) and plan §2.1's "rigid parts" (to be reconciled in the plan by the production lead).
- **Proportion**: adults 5 heads (the men 5.1-5.2), the son 4.2; head width 0.82 head; large mitten hands with a thumb; big shoes.
- **Faces**: dark oval eyes with a cream catch-light, curved brows, a soft nose, a mouth curve (or an open shape), warm cheeks;
  expressions by brow height and tilt, eye scale, mouth shape and gaze (neutral, smile, curious, talk, surprised, focused).
- **Cast** (colours on the reference board): her (green jumper, brown bob), the woman on the phone (coral blouse, plum skirt, bun), the
  lease reader (blue shirt, auburn quiff), the older man (camel cardigan, grey hair, beard, glasses), the father (rust shirt, beard),
  the son (yellow hoodie, curls), and the 2017 team: a woman with glasses and a ponytail (violet jumper), a man in a cream shirt, a man
  in a blue hoodie with glasses and beard. Each has one garment of mid-light value that separates from a darker room.
- **Read at window distance**: every key pose passes the silhouette test at 150 px (the sheet's strip).

## 7. City and buildings (city-sheet.jpg)

- **Old town**: brick #9A604E/#8E5848 (mortar #A88676), white sashes #E6DCC8 with glazing bars, stone lintels, slate mansards with dormers
  and chimney stacks. **Mid city**: plaster cream #D6C6A8, ochre #C4A682, sage #A9B298, rose #C8A39A, casements with shutters, clay
  tiles #A8604A, string courses. **New town**: pale stone #C8BCA8 coursed, dark slim frames, set-backs, flat roofs with plant boxes.
- **Landmarks**: the clock tower (stone, copper-green spire, cream clock face), the domed market hall (rotunda and copper dome), the
  three-arch stone bridge.
- **Her block**: pale stone #D7CDB9, six storeys, top-floor double casements 2.8 m on a 4.5 m pitch at 22 m, skylights.
- **The 2017 house**: narrow red brick #A0563E, a green timber ground floor #3F6A58 (a former shopfront), cream surrounds, two tall east
  casements on the second floor lit by the brass lamp: the one green-and-red house in a brown-and-cream old town.
- **Power station and grid**: a brick turbine hall with tall windows, four banded stacks, lattice pylons, catenary wires.
- **The two streams**: electrons are pale blue #CFE0F2 pulses along wires (plant -> pylon -> posts -> lamps), at a constant speed;
  tokens are honey #E8A94A beads down faint threads (cloud -> roof -> room). They share no path and never cross.

## 8. Type treatment

Kept from the style guide v3 (all measured there): Lora SemiBold cream light #FCF3E0 for words, emissive, never graded or hazed; em
>= 63 px at 1080p; title-safe; ring contrast >= 4.5:1 at the ring's 95th percentile; no halo or patch. The test frame's word "is it
open?" (em 67.5 px from the camera geometry): appendix C. The board's handwriting in Nothing You Could Do, marker ink with density
variation. No on-screen text says the model "learns" (the narration's "learn" stays in the voice only).

---

# Appendices

## A. The render-rule test (render-rule-test.jpg; scripts/rr_test.py, run_rr*.sh; renders/rr/log.txt)

Scene: an old-town street running north to the quay at dusk; brick and plaster blocks with real openings (91k vertices), cobbles,
lamps with halos, quay trees, the river, a far bank with a clock tower, one cumulus over it, her on the pavement, the word "is it
open?" rising from her phone. 1920x1080, 16 spp, 4 CPU cores, Persistent Data, the second (warm) render timed.

| Rule | Warm s/frame | Notes |
|---|---|---|
| (a) Cycles real lights (sun + sky dome, 2 bounces), no denoiser | 90.2 | grainy, dull |
| (a2) the same + OIDN | 85.4 | clean; 3.4x budget |
| (b) Cycles emission-only, pre-lit (v3 rule) | 17.3 | flat, no shadows |
| (c) EEVEE Diffuse -> Shader to RGB -> ramp, real shadows | 63.0 (cold 148.5) | software OpenGL on this CPU |
| (d) Cycles painted light, AO node 8 samples | 37.7 | no cast shadows |
| (d) + baked key shadows, AO node 4 | 42.8 (machine shared) | |
| (e) Cycles Toon BSDF + real key + painted shade | 109.4 | real cast shadows |
| (e2) the same + OIDN | 151.6 | |
| (f) (d) + anisotropic Kuwahara | 57.2 | smears type and far windows |
| (g) **painted, baked shadows + baked AO, procedural textures** | 29.0 (CPU time / 4) | the look as authored |
| (g) **painted, baked shadows + baked AO, image textures (timing stand-in)** | **21.1** (wall 21.4, load 3.7) | the chosen rule |

Floors (flat textures, no AO, 960x540, CPU time / 4, x4 for 1080p): emit 2.25 (9.0), painted 2.48 (9.9), real 16.2 (64.8), EEVEE 23.3 (93.2).
Profile of (d) at 960x540: procedural textures about 43 % of the frame cost, the AO node about 24 %, the cloud's transparency under 2 %.

**Caveat.** Another team's renders shared the CPU during part of the batch (load average up to 5.7). From run (d)+keyvis on, every
time is also logged as CPU time / 4 (the quiet-machine equivalent); runs (a)-(f) were wall time and may be inflated by up to about
a third. The ranking does not change: every real-light rule stays above twice the budget even at its flat-texture floor.

## B. References (links and what we take; no image copied)

- **Wing It! (Blender Studio, 2023)**, shading and rendering blog: https://studio.blender.org/blog/shading-and-rendering-of-wing-it/ .
  EEVEE for NPR control; a subtle paper texture applied in the shader so it stays on moving objects; uniform colours with a pattern that
  varies chroma more than value; shadows kept only for key shapes; a Kuwahara-like softening (native since Blender 4.0). We take: the
  paper grain anchored in object space, chroma-led patterns, simplified shadows; we reject the outline strips (our look has no lines).
- **Project Gold (Blender Studio)**, painting clouds with brushstrokes: https://studio.blender.org/blog/painting-clouds-with-brushstrokes .
  Painted clouds that sit in 3D, catch light and parallax; the underside sculpted to recede; strokes following the form only loosely.
  We take: depth-led cloud forms and form-loose painted breakup (our dab field and painted alpha edge), not the stroke geometry.
- **Sprite Fright (Blender Studio, 2021)**, lighting and rendering master class: https://studio.blender.org/blog/Sprite-Fright-Master-Class-Lighting-Rendering/ .
  Cycles at 200 spp with OIDN, procedural materials for every object, the environment lighting hidden from camera so the background
  stays stylised. We take: procedural material authoring and a stylised camera-only sky; their sample count is out of our budget.
- **Spring (Blender Studio, 2019)**: https://studio.blender.org/films/spring . Painted skies, clouds and mountain landscapes in 3D, a
  storybook palette. We take: the painted-sky ambition (our wisped dusk sky, cloud value groups); no design is borrowed.
- **Charge (Blender Studio, 2022)** production logs: https://studio.blender.org/films/charge/production-logs/ . A counter-example: a
  graded, near-photoreal Cycles look; we take only the discipline of production logs.
- **Blender manual, Kuwahara node**: https://docs.blender.org/manual/en/dev/compositing/types/creative/kuwahara.html (tested, rejected).
- **Brushed Shading (sharktacos)**: https://sharktacos.github.io/BrushedShading/index_blender.html . Brush maps perturbing shading normals
  to turn smooth shading into painted strokes, in Cycles and EEVEE. We take the idea of brushed normals (our `brush_field` -> Bump).
- **EEVEE toon shading with Shader to RGB** (community workflow): https://github.com/TehMerow/Tutorials/wiki/Toon-Shading-with-Eevee (tested as rule c).

## C. Measurements

(see the block below, written by scripts/measure_skin.py and scripts/measure_text.py on renders/rr/h_chosen_paint_baked.png)

Measured on the chosen-rule frame `renders/rr/h_chosen_paint_baked.png` (1920x1080), method of review v3 §2.2 / §6.5
(`scripts/measure_skin.py`: fine = std(L - blur 1.5 px)/mean; mid = std(blur 1.5 - blur 10)/mean; L = relative luminance).

| Region | Mean L | Fine grain | Mid relief | Against the rule (fine 1.5-4 %, mid 3-8 %) |
|---|---|---|---|---|
| East facade, ochre plaster in the cast shadow (about 30 % of frame) | 0.060 | 2.03 % | 3.36 % | pass |
| West facade, brick in shade, between windows | 0.026 | 5.56 % | 5.06 % | **fine grain over** (coursing too crisp at this distance) |
| Cobbled roadway (about 20 % of frame) | 0.031 | 7.41 % | 5.97 % | **fine grain over** (stone joints) |
| The cumulus | 0.405 | 1.53 % | 7.67 % | pass (no fleece) |
| Sky (wisped) | 0.302 | 0.58 % | 0.77 % | not a surface; quiet by design, but it reads as a gradient |

- **Lit against shaded, same material** (ochre plaster on the east facade above and below the cast-shadow line): 0.342 against 0.061
  median, **5.6x** (rule: 1.6x or more).
- **Must-read text** ("is it open?", Lora SemiBold #FCF3E0, em 66.7 px from the camera geometry: 0.50 m at 9.6 m depth, 24 mm; ink rows
  560-630, inside title-safe): ring 2-6 px at its 95th percentile L 0.033 against the core 0.902: **11.5:1**; ring median 0.027 against
  the 6-14 px band 0.026, so **no halo or patch** (`scripts/measure_text.py`).
- **Finding on type placement**: the first placement of the same word against the mid dusk sky (L 0.27) measured **3.0:1 and failed**.
  Cream words need a background of L 0.16 or less: the deck's underside, a shaded facade, the night. The dusk sky between 5 and 30 deg
  is never a background for must-read text.
- **Render time** of this frame as authored (procedural textures, baked shadows and occlusion): 26.2 s CPU time / 4 (wall 31-49 s with
  the machine shared); the image-texture stand-in measured 21.1 s (appendix A).

## D. Files and how to reproduce

All scripts in `bible/scripts/` (run with `MESA_SHADER_CACHE_DISABLE=true python3.13 ...`):
`blib.py` (painted material system and render rules), `bgeo.py` (city kit), `bpeople.py` (people), `bcloud.py` (the cloud),
`bshadow.py` (baked key shadows and contact occlusion), `rr_test.py` + `run_rr.sh`, `run_rr2.sh`, `run_rr3.sh` (render-rule test),
`cloud_sheet.py` + `run_cloud.sh`, `char_sheet.py`, `city_sheet.py`, `ckey.py` (colour keys), `run_sheets.sh`, `run_sheets2.sh`,
`make_sheets.py` + `compose.py` (sheets), `measure_skin.py`, `measure_text.py`. Renders in `bible/renders/`; sheets:
`render-rule-test.jpg`, `reference-board.jpg`, `cloud-model-sheet.jpg`, `character-sheet.jpg`, `city-sheet.jpg`, `colour-script.jpg`.
Scene files: `renders/rr/rr_paint.blend`, `renders/rr/rr_chosen.blend` (each under 90 MB, no .blend1).

## E. What changes for the plan (for the production lead; nothing outside bible/ was edited)

1. Shot plan §5.0 rule 3 and 4: the stage renders in the painted-light rule (Cycles, emission output, no denoiser, 16 spp), with baked
   key shadows and contact occlusion per asset and act, and procedural materials baked to UV image textures at the asset stage.
2. §2.1 People: "rigid-part puppets" becomes "puppets with swept limbs" (one tube per limb through its IK chain each frame).
3. §2.1 Token deck: the honey "seams" become glow pockets (soft pools, never a network); the face is a bank of cumulus cells.
4. §5.1 asset list: every asset ships `keyvis`/`aovis` per act and its baked albedo/height images.
5. The stage-5 test shot must re-measure the painted rule with UV-baked textures, motion blur and re-sync.

## F. Honest doubts

1. **The cloud's form is still the weakest thing on the sheets.** The underside (pouches with honey pockets) and the three-quarter view
   read as cloud; the face side-on reads as a soft lavender bank but has no crisp cauliflower silhouette, the top from above reads as a
   lump, and the hero frame's cumulus reads as a soft mass with dark holes. Metaball union plus noise smooths the heads away. A cloud
   TD pass is needed before `token_deck.blend`: hand-placed head layouts (three scales, stated sizes) or a Geometry Nodes points ->
   volume -> mesh build with per-head displacement, judged at 390 px. I would not lock the cloud from these sheets.
2. **The film (Act 4) and the seed** are designs on paper more than pictures: the film panel reads as a lobed edge over a flat honey
   ceiling; the seed reads as a small honey cumulus. Both need their real shots (key frames stage) to be judged.
3. **Fine grain is over the limit on brick and cobbles** (5.6 % and 7.4 %; rule 4 %). I lowered the brick coursing to 28 % and softened
   the joints; the hero frame was re-rendered after the brick change but the joints of near cobbles are still crisp. The asset stage
   must tune both against the meter.
4. **The characters are appealing in close-up but plain**: mitten hands, simple clothes, no cloth simulation, hair that can read as a
   knitted cap in close-up. At window distance they read (silhouette test), which is what the film needs; the phone pose reads in
   silhouette as a hand at the head, so the phone needs a lit screen edge facing the camera in its shot.
5. **Render times were partly measured on a shared CPU.** Runs (a)-(f) are wall times while another team's renders were running, so
   they may be inflated; the later runs are logged as CPU time / 4 as well. The chosen rule's 21.1 s uses box-projected image lookups
   as a stand-in for baked textures; the real UV bake, motion blur (+13 % measured in v3) and per-frame re-sync (+45 % in v3's words
   test) could push a busy shot past 25 s. The stage-5 test shot must measure it; the fallbacks are fewer lookups (normal maps) and
   the 720p master.
6. **Baked key shadows are per vertex** (about 1 m on facades, 1 m on the ground), so shadow edges are soft and can crawl if a mesh is
   coarse; moving objects need per-frame re-bakes. Fine for this soft look; wrong for a hard sunlit look.
7. **The key's elevation is a painted cheat** (20-25 deg where the shot plan has the sun 3-5 deg below the horizon). It is what gives
   the facades a lit side and the streets cast shadows; a reviewer may call it physically wrong. I judged the picture first.
8. **The colour-script keys are rough** (simple stand-in compositions at 480x270). They show the value and colour arc, not frames;
   several (the film, the planet, the seed) are weak as pictures.
9. **The sky is a quiet gradient with faint wisps** (fine grain 0.6 %): right for a quiet stage, but the v3 reviewer called a plain
   sky gradient "a flat fill". If the cold review agrees, the next step is painted cloud cards at the horizon.
10. **The screen-space paper grain (1.5 %, fixed seed) is specified but not built**: it belongs to the composite stage, and none of
   these renders carries it.
11. **No cold review has seen any of this.** Everything here is my own read at full size and reduced; review v3 found misreads I did
   not see three times in a row. A fresh art reviewer should score the sheets before key frames start.
