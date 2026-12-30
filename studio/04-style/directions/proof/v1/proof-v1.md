# Direction A hybrid: proof of the seven lock conditions

## Progress log (newest last; read this first after a cut)
- 08:50 Read review-directions-v1 (whole), directions.md, the A scripts (a_common, a_kf02/12/20, dlib, dbuild, dlayout), c_wrap, bpeople3, blib, bbake, bshadow, sflib NB, keys3 cameras, script v8 and the v8 word timings. Plan below.
- 09:00 pkit.py (scene, cloud, tokens, lamp-lit figure, checks), pfacade.py (her block designed, quay blocks), pbake.py. Bake run: her block core 4096 at 0.57 cm a texel, rest 4096 at 1.88 cm, quay 8192 at 6.4 cm (195 s with the bible's bbake). Bake look tuned once (shadow colour darker and bluer so the near facade sits under A's mid-city values).
- 09:15 Cloud: four passes. dlayout's foot (about 150 equal 250 m spheres) replaced by 9 stated pouches mostly under the condensation level, squashed C1 (no crease); heads on the flanks too, a third tier on the crown; the SDF's level set mean-filtered (width 1, 2 passes, after re-voxelizing with a wide band: the narrow band gave z-fighting shells) so lobes flow into each other instead of balls pressed together. Locked and cached (bake/cloud_v2.npz, 76.8k verts).
- 09:20 KF02 first pass at 50 %: the city, towers, baked block and quay read; the token flow failed (7 sources at the vanishing point, streams near-horizontal, 13 crossings). Redesign: sources on the visible mid-ground river fronts, a vertical rise first, then the turn to the cloud; ordered by screen x.
- 09:35 KF02 streams: sources are lit river-front windows the camera sees (ray-cast from three cameras of the move), one per 64 px screen bin; gentle rising arcs; destinations under the base's front half in screen order; every token and thread fades out by height before the base (gap of sky under the pouches); her stream leaves the line's end beside the "?" (never across the glyphs). Pouches made shallower (squash 0.12) so a gap shows. Text moved into open air in front of her block (it intersected the mansard). Quay blocks tinted 0.5 (they read as white boxes).
- 09:50 KF01 built: re-aimed at the opening on 120 mm (her head about 180 px), placed on the ray past the east jamb; screen key, desk-lamp rim, warm spill on the wall; text inside the room (7.7:1).
- 10:00 KF12 built: neighbour (bpeople3 'phone', bun) on her balcony, turned 14 deg toward us, sky fill + phone glow + warm room rim; 110 mm; protagonist's window out of frame; balcony side returns now panels (no bar ends). Text contrast only 3.5:1 (wall too light): to fix.
- 10:05 KF20 built: camera moved over the land (-9 km, -26 km, 7 km), bearing 355, 32 mm, the drop at 4 R (flat horizon); sea 16.5 %; three stations with plumes, webs (Euclidean MST per station cell, no crossings), towns up behind the wave; night cloud soft-lit from its big masses (no bubbles), 129 px wide.
- 10:10 Moving test started on KF02 (heaviest content with a figure): 60 frames, motion blur, 24 spp, no denoiser; 13-17 s a frame so far.
- 10:30 First moving test (crane up from her window, 15.8 s a frame) failed the type rule: the world-anchored line went onto the sky and the cloud (ratio 0.6-1.5:1 on frames 1-30, cut by the frame edge, her stream across the glyphs, em 62.5 px at frame 60). The move was redesigned (a steady pull back through the key, 4 m/s, 0.6 m/s up, 2 deg/s toward the cloud) and the key em raised to 74 px; quick check 5.1-5.9:1 on frames 1-60. Stream crossings repaired by swapping destinations until none cross on the key and both ends of the move.
- 10:40 KF12 type 3.5:1 (wall too light under the spill): spill halved, this shot's facade tinted 0.70 (the colour script's later dusk), 5.25:1 on every frame.
- 10:45 Wall texture measured under the rule (KF01 mid relief 2.1-2.4 %, below 3 %): a second, finer plaster dab layer (3-10 cm, +-7 %) added to the painted plaster, whole bake re-run (185 s). Now KF01 walls fine 1.4-1.5 %, mid 3.0-3.6 %; KF12 fine 1.4-2.0 %, mid 3.2-4.3 %.
- 10:50 Final stills, type crops on all 60 frames of KF01 and KF12, and the final 60-frame moving test (new bake, new move) rendered in one sequence.

- 11:00 Moving test passed (15.3 s mean, 18.0 s max a frame); analysis, sheet, this document.

## Plan (decided before building)
- Frames: KF02, KF12, KF20 and **KF01** as the face frame (her at her window, typing; the laptop screen is the motivated key on her face). KF01 serves the proof better than KF26: it is her (the fixed bob design), it is the frame the client sees first, and its facade is the same designed block as KF02's foreground and KF12's wall, so one bake proves the skin on three frames.
- One shared kit (`scripts/pkit.py`): the locked cloud (built once, cached as a mesh), the world-anchored token streaks, the figure with a pre-lit lamp shader (bpeople3 geometry and design, C's material values), her block as a designed facade baked with the bible's painted model (`scripts/pfacade.py`), the type and stream checks.
- Moving test on the heaviest shot measured from stills (KF02 or KF20), 60 frames, motion blur, no denoiser.

## Result in one paragraph
All seven conditions are implemented and measured on KF01 (face frame), KF02, KF12 and KF20 at 1920x1080 in Cycles with no denoiser. Each measured rule passes:
- text 4.96-11.0:1 on every frame of three moves
- em 67.6-90.2 px
- primary threads 8 px
- the moving test averages 15.3 s a frame
- sea 16.5 %
- lights 2.3 px with a soft core
- cloud 129 px wide in KF20
- near-wall fine grain 1.4-2.0 % and mid relief 3.0-4.3 %

Measured passes are not a finished look. My self-scores are **KF01 6, KF02 5.5, KF12 6, KF20 5**, a mean of 5.6 against A's 5.2 from the reviewer. The gain is real but small. A fresh reviewer has to score the set cold before anyone treats it as clearing the 6-each bar. I do not think KF02 or KF20 clears it yet.

## Per condition: what was done, what was measured
1. **Lit faces.**
   - Geometry: bpeople3 people, unchanged (her bob; the neighbour's bun). Hands have a palm, four fingers and a thumb, curled per pose. Sleeves bend at the elbow; the phone is the cast's prop.
   - Shading: `pkit.mat_lamplit`. C's material values (flat-dyed albedo through the bible's painterly skin/cloth/hair builders, cloth sheen 0.3) lit by motivated lamps evaluated in the shader. Each lamp is Lambert with wrap and inverse-square falloff, plus the set's ambient, a rim and contact AO. The output is emission, so there is no light-sampling noise.
   - KF01 key is the laptop screen (cool), with the desk lamp as warm rim and fill. The head is about 180 px tall; the face reads at 390 px.
   - KF12 key is the dusk sky from the street (cool fill), with the phone's glow on the cheek and the room lamp as warm rim. The phone is about 30x70 px, at the ear, with its lit edge.
2. **Surface skin.**
   - Her block is a designed facade (`pfacade.py`), baked with the bible's pipeline (`bbake`: lightmap UVs, a soft 10 deg key shadow, AO, then the painted shading).
   - Bake groups: block core 4096 px at 0.57 cm a texel, rest 4096 at 1.88 cm, quay blocks 8192 at 6.4 cm. The bake takes 185 s; files are in `bake/`.
   - A second, finer plaster dab layer was added because KF01 measured mid relief 2.1 % before it.
   - Measured (appendix-C method):
     - KF01 walls: fine 1.4/1.5 %, mid 3.0/3.6 %
     - KF12 walls: fine 2.0/1.4 %, mid 4.3/3.2 %
   - The generic city stays A's pre-lit haze and silhouette.
3. **One cloud.**
   - Body: dlayout's 14 stated masses, one tier of heads (including the flanks) and a sparse crown tier.
   - Foot: 9 stated pouches, mostly under the condensation level, squashed C1 (no crease) and lowered per pouch.
   - The level set is mean-filtered so lobes merge (width 1, 2 passes, after re-voxelizing with a wide band; the narrow band gave z-fighting shells).
   - No honey glow from below. The pouches get rims; the values are spread around the median luminance with the hue kept.
   - The same cached mesh is used in every shot (`bake/cloud_v2.npz`): place (-3150, 900), base 420 m, about 1.75 km across. In KF20 it is 128.7 px wide at 27 km, moonlit, with soft shading from its big masses.
4. **Token flow.**
   - Tokens are Geometry Nodes streaks with a bright head and fading tail, aligned to their path. Positions come from fixed world curves plus scene time; size is in px from the camera distance. They are realized, so Cycles gets true deformation blur.
   - KF02: 9 sources are lit river-front windows the camera sees (ray-cast from three cameras of the move). Paths are rising arcs that narrow into the base. Destinations are under the base's front half, swapped until no pair crosses.
   - Every token and thread fades out by height about 180 m under the base, so no ring forms.
   - Her line's stream leaves beside the "?" as the outermost stream.
   - Crossings: none on any of the 60 frames.
   - KF20 has no token streams; the script there is about industry.
5. **Framing.**
   - KF12:
     - the protagonist's window is out of frame
     - 110 mm, the neighbour right of centre, text over the left wall
     - balcony side returns are filled panels, so no bar ends stick out
   - KF20:
     - the camera is over the land (-9, -26, 7 km), bearing 355, 32 mm
     - the earth's drop is computed at 4 R, so the horizon is flat
     - sea measured at 16.5 % of the frame
     - three stations with plumes; webs built as an MST per station cell (no crossings)
     - staged on the words: the stations flare on "industrial"; on "multiplied" the web brightens outward at 52 km/s and the towns come up behind it, complete at 76.4 s
   - KF02:
     - her block is the designed foreground (12 axes, rusticated base, two oriels, surrounds, sill courses, a three-step cornice, a mansard with dormers)
     - towers come from 3 archetypes: setback deco, drum, slab with pitched crown
   - Kept: the cloud is the token source over the city; the city is a skyline; streams never cross; the look is soft.
6. **Moving test** (KF02, 60 frames at 1080p, 24 spp, 180 deg motion blur, baked skin, her lit-face figure, tokens, no denoiser):
   - render time: mean **15.27 s**, max 18.0 s, min 12.5 s a frame
   - sky change between frames: 0.03 8-bit levels mean
   - river high-pass level: spread 0.21, largest frame step 0.15, so no flicker
   - small-light energy in the skyline band: frame step 1.3 % mean, 4.0 % max, so no shimmer
   - lights: town lights 2.3 px; city and tower windows enlarged to at least 2.2 px
   - encodes: 720p CRF 23 at 901 kb/s, and a 1080p copy
   - KF20, the other heavy shot, is 15.1 s as a 16 spp still and was not timed as a move.
7. **Type** (every frame, crop renders measured with the reviewers' glyph-ring method):

   | Frame | Ratio | Halo (min) | Em |
   |---|---|---|---|
   | KF01 | 11.0:1 | 1.0 | 67.6-72.7 px |
   | KF12 | 5.20-5.25:1 | 0.98 | 71.5-72.5 px |
   | KF02 | 4.96-5.94:1 | 0.93 | 70.1-90.2 px |

   - All are title-safe on every frame.
   - Primary threads are 8 px by construction (tube diameter from the camera geometry); 7.8-10 px measured across.

## Self-scores (demanding art director; full size / 480 / 390)

| Frame | Score | Works | Faults |
|---|---|---|---|
| KF01 | 6 | <ul><li>A woman with a bob, lit by her screen, typing with fingers.</li><li>Her words rise off the screen.</li><li>Warm spill and textured stone round the opening.</li><li>Reads at 390 px.</li></ul> | <ul><li>The window sits centred with about 40 % plain wall on the right (dead area).</li><li>The room is dim and bare.</li><li>The figure is still a puppet: helmet hair, round nose, no cast shadows on the face.</li><li>Render 24.6 s at 32 spp.</li></ul> |
| KF02 | 5.5 | <ul><li>A clear read: river-front windows send rising streams into one cloud; her line joins as one.</li><li>A designed foreground block; three tower types.</li><li>No saucer, no ring, no underglow.</li></ul> | <ul><li>The cloud is a smooth lavender "marshmallow" that dominates the centre.</li><li>The streams read as strings of beads; their sources are tiny and near the left edge.</li><li>Quay blocks still read as boxes with window grids.</li><li>The palette is very purple.</li><li>Her thread's loop beside the "?" is awkward.</li></ul> |
| KF12 | 6 | <ul><li>Face, phone and talking mouth.</li><li>The voice becomes "Running late."</li><li>The protagonist is out.</li><li>Clean balcony; textured wall.</li></ul> | <ul><li>About 40 % of the frame is wall (it carries the text, but it is large).</li><li>The room is a flat mustard box.</li><li>The skirt is a blob behind the rail.</li><li>The plaster carries warm flecks that read as speckle at full size.</li></ul> |
| KF20 | 5 | <ul><li>Flat horizon; little sea.</li><li>Soft 2 px lights.</li><li>The stations and webs say electricity; the cloud reads as a cloud.</li></ul> | <ul><li>The webs are straight bright lines, a mild node-graph echo of round 3.</li><li>The plumes are too small to read as "industrial".</li><li>The land is grey-lavender and empty in the lower left.</li><li>Towns are cross-shaped grids.</li></ul> |

## Honest doubts
- The type passes with thin margins in two shots (KF02 4.96 at its last frames, KF12 5.2).
  - KF12 needed this shot's facade tinted 0.70 (justified as the colour script's later dusk, but it is a per-shot exposure).
  - The world-anchored line cannot ride the layout's crane from KF01 to KF02: the first moving test put it on the sky at 0.6:1. Layout must plan type and camera together. I changed the KF02 move to a pull-back.
- The cloud is still a sphere-union surface. The mean filter helps, but it reads as smooth and toylike, not painterly. A fresh reviewer may still call it a meringue.
- The lit-face shader has no cast shadows (nose, hair, hand on cheek). Faces are readable but flat.
- Composition still has dead wall in KF01 and KF12. The stated lenses (95-120 mm) could not bring the neighbouring window into frame.
- The bake look comes from a darker, bluer shadow colour than the bible's dusk. Next to A's mid-city it is consistent, but the whole set is mauve-purple: monotony risk over 2:25.
- KF20's staging on "multiplied" is computed per film time but was rendered only at the key. The wave has not been seen moving.
- Moving-test frames use the final bake; the earlier failed test is not kept.

## Files
- `scripts/`:
  - `pkit.py`: kit
  - `pkit_measure.py`: type measure, no bpy
  - `pfacade.py`, `pbake.py`: block, quay and bake
  - `ptowers.py`
  - `p_kf01.py`, `p_kf02.py`, `p_kf12.py`, `p_kf20.py`: `still`, `move` (KF02), `typecrop`
  - `ptype.py`, `panalyze.py`, `psheet.py`
  - Run with `MESA_SHADER_CACHE_DISABLE=true python3.13 <script>` from `scripts/`.
- `renders/`:
  - `P_KF01/02/12/20.png`, each with `_480` and `_390` copies
  - `timings.json`
  - `moving_test.json`, `moving_test_kf02_720p.mp4`, `moving_test_kf02_1080p.mp4`
- `frames/`:
  - `kf02/` (60 frames, `times.json`, `text_geo.json`)
  - `kf01_type/`, `kf12_type/` (crops and `type.json`)
- `bake/`: paint, shadow and AO maps, `blocks_baked.blend`, `cloud_v2.npz`, `bake_stats.json`
- `P_KF01/02/12/20.blend`: 1-37 MB, no .blend1
- `proof-sheet.jpg`
