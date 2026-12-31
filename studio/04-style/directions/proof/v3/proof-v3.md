# Direction A hybrid: proof v3 (review-proof-v2 fixes)

## v3 progress log (newest last; read this first after a cut)
- 07:40 Read review-proof-v2 whole and proof.md. v2 renders, sheet, moving test and proof copied to `v2/`. Plan: every fix in a shared asset. Order: (1) figure builder `scripts/pfigure.py` (copy of bpeople3: head, hair shell, eyes, nose, hands, laptop) on a head test rig; (2) cloud floor in `pcloud.py`; (3) plaster band in `pfacade.py` + rebake; (4) KF20 kit (stations, towns, relief, rivers, rail, single strokes, cloud gap); (5) KF02 streams/her words/trees; (6) KF12 and KF01 framing faults; (7) moving test 3 on the real KF19->KF20 path; (8) type crops on every frame, sheet, this log.
- 08:05 Figure builder `scripts/pfigure.py` (copy of bpeople3) and a head test rig (`p_headtest.py`: her and the neighbour from the KF01 angle, front, profile). Bob and bun rebuilt as one hair shell over the skull with a rounded lip at every edge (clean hairline, follows the skull, falls to the jaw, no lobe); no ear under a bob; skull and jaw one surface (smooth max: no seam across the face); eyes and cheeks on the face's own frame; nose 30 % smaller and sunk; laptop 0.35 m wide; typing fingers open; upper arm 15 % shorter; phone hand open round the phone. pkit.person_lit: skin albedo 16 % warmer, hair sheen placed from the built hair.
- 08:20 Cloud floor (`pcloud.py`, cache `cloud_v4.npz`): three passes. A depth compression to a soft ceiling made a thicker plate; linear 0.25 scaling made stacked lenses with rim creases; the kept rule is a rounded turn-under (45 m radius, slope 1 at the level) plus 13 % of the skirts' own round depth and three stated pouches, the floor graded lighter toward the afterglow.
- 08:35 Plaster: a render-time value layer in `pfacade.baked_mat` (skin_layer: fine tooth 150/m, mid dabs 4/m, value only, darkening clipped, faded by view distance). The reviewer's measure reproduced (sRGB luma, Gaussian 3 / 20 px over the local mean: 0.42 / 0.70 on v2 KF01 against their 0.45 / 0.72) in `scripts/pwall.py`. First amplitudes overshot (KF12 pilaster 5.1 / 10.1 %, stain-like): lowered.
- 08:40 Shared set kit in pkit: `shutter_leaf` (boards, dark joints, ledges and brace), `picture` (a painted landscape canvas), `chair` (bent top rail); `mat_lamplit(grain=...)` for painted wood. KF01: her window's two shutters folded back fill both flanks; lid without the falloff spot; leaf painted cream; turned 10 deg and her head 16 deg toward us (equal eyes). KF12: 185 mm (head ~240 px), shutters from the kit, the open leaf (the "bracket") removed, lamp re-sited wholly inside the opening (smaller, peak under 240), books on the cupboard top, the breath leaves 14 px in front of her lips and runs 50 px horizontally before rising.
- 08:55 KF02: the token fade-in bug found (v2 left the envelope's settings inside a comment: every token faded in over its whole trip, so sources were invisible); fixed to 3 %. Mid-ground heroes (300-800 m, 8 of them) with a 110 m first lift and glow pulses keyed to their even token phases; her words on their own system (crowd streak shape, 1.4x brighter, 60 tokens); the slab tower re-sited from under the cloud to the frame's right; three tree crown shapes, +15 L, warm rim.
- 09:10 KF20 rebuilt on a new region kit (`scripts/pregion.py`): organic towns, stations as industrial forms with stacks and broken steam, single camera-facing strokes for power lines and rail, tributaries, shaded relief; far road lamps thinned to 6 px spacing and cut past 55 km; rivers cut past 85 km; cloud lifted 650 m with a moonlit rim; wave and far-town rises driven by per-light film times.
- 09:25 Moving test 3 started alone on the CPU: `pregion.layout_region_cams` rebuilds the layout's KF19->KF20->KF21 camera (keys3 + path3's Hermite path and PCHIP image-travel timing, recomputed on keys 17-23) and re-anchors it on the proof's KF20 framing; 60 frames film 75.40-77.37, 1080p, 180 deg blur, 16 spp, no denoiser; ~14.5 s a frame.
- 09:45 Moving test 3 first pass analysed (`scripts/panalyze3.py`): 12.8 s a frame; shimmer measured by carrying every light through the two cameras. Finals: KF01 32 spp, KF12 32, KF20 16, KF02 24. Type crops on all 60 frames of KF01, KF02, KF12.
- 10:05 A held-camera control pass (`p_kf20.py control`: the key camera, film time running) showed the far-town ramp started at 76.30 for every light beyond the web: the frame faded up at once. One front for every light now (inside the web with the lines, beyond it slowing outward to 77.40).
- 10:15 Plaster amplitudes re-tuned on clean patches (the first KF12 patch had the voice thread in it): fine 0.19, mid dabs 10/m at 0.40, darkening clipped at -13 % linear. KF12 pilaster 1.98 / 3.29 %, right wall 1.53 / 2.08 %.
- 10:20 KF12 words on two lines ("Running" / "late."), centred on the leaf, and the drift slowed to 0.08 m/s: the one-line box left title-safe on frames 1-27 of the move. Second type crops: all 60 frames pass.
- 10:30 Held-camera control 2: the lines' warm leading edge rose over 7 frames (10-90 %), 11 frames first to last: under the brief's 15-20. Front slowed to 0.95 s. KF20 cloud lift 650 -> 1000 -> 1400 m (the floor sat on the city glow, then on the far coast's edge). Control 3, moving test 3 (final) and the KF20 still re-rendered in that order, alone on the CPU.

- 10:55 Final: moving test 3 (final) 13.99 s mean; analysis, checks, colour, wall, proof sheet, this document.

## v3 result (review-proof-v2 fixes on the same four frames)
Every fix sits in a shared asset: `pfigure.py` (figures), `pcloud.py` (cloud, cache `bake/cloud_v4.npz`), `pfacade.skin_layer` (plaster),
`pkit.shutter_leaf / picture / chair / mat_lamplit(grain)` (set kit), `pregion.py` (region kit and the layout camera), the token envelope fix
in `pkit.gn_tokens_group`. v2 renders, sheet, proof and moving test are in `v2/`; v2's moving-test frames in `frames/kf20_v2/`.

| Fix | What was done | Measured |
|---|---|---|
| 1 Head and hands | bob and bun as one hair shell with a rounded lip (clean hairline, follows the skull to the jaw, no lobe, no ear under the bob); skull and jaw one surface; eyes and cheeks on the face's own frame; nose 30 % smaller, sunk; skin 16 % warmer, screen key near-white; typing fingers open; upper arm 15 % shorter; laptop 0.35 m (lid no wider than her shoulders); KF01 turned 10 deg, head 16 deg toward us | KF01 head 288 px; eyes 26 px tall each, centres 2 px apart in height, widths 17 / 21 px (3/4 foreshortening); lid 240 px vs shoulders ~250 px; KF12 head with bun 328 px |
| 2 Cloud floor | rounded turn-under (45 m radius, slope 1 at the level) + 13 % of the skirts' own depth + three stated pouches; floor graded lighter toward the afterglow | no flat disc from KF02 or below (sheet row 4); KF02 sky between floor and any roof under it 104 px (geometry, every 8 px column) |
| 3 Plaster | render-time value layer (fine 150/m, mid dabs 10/m, value only, darkening clipped at -13 % linear, faded by distance) | reviewer's method: KF12 pilaster 1.98 / 3.29 %, KF12 right wall 1.53 / 2.08 %, KF01 stone surrounds 1.52-2.08 / 2.49-4.40 %; flecks 0 on plaster (the stone surround's 84 / 10k is v2's too: its warm joints) |
| 3b No plain surface over 25 % | KF01 both flanks are her folded board shutters; KF12 kit shutters (5 boards, joints, ledges, brace) and a painting on the back wall | KF12 floating battens and the leaf "bracket" gone; KF01 jamb leaf painted cream (no cold strip) |
| 4 KF20 | stations as industrial forms (hall, boiler house, store, three stacks) with broken billowing steam; organic towns; shaded relief (14x), fields, two tributaries; rail lines (cool grey); one 2 px warm stroke per power line; far road lamps thinned to 6 px spacing and cut past 55 km; rivers cut past 85 km; cloud lifted 1400 m, moonlit rim | sea 13 %; cloud 113 px wide; its floor ~15 px above the far coast's edge and ~45 px above the first city light (by eye at 3x; the automated column measure is noisy: min 2, median 11 px) |
| 5 Streams | token fade-in bug fixed (v2 tokens faded in over their whole trip); 8 mid-ground heroes 305-773 m out with a 110 m first lift and keyed glow pulses; her words on their own system (crowd streak, 7.0 vs 5.0 strength, 60 tokens) | 27 streams, 0 crossings on the checked frames; slab tower re-sited off the cloud |
| 5b Trees | three crown shapes, +15 L, warm rim | still read as soft blobs (doubt) |
| 6 KF12 | 185 mm; lamp re-sited, smaller; books on the cupboard; breath from in front of the lips, 50 px horizontal first; words on two lines; drift 0.08 m/s | lamp 140 px clear of the jamb; shade peak 235/255 (KF01 232); breath starts 14 px from the lips |

**Type, every frame of each move** (60 crops each, the reviewers' ring method):

| Frame | Em | Ratio p95 | Ratio p99 | Halo | Near 16 px | Title-safe |
|---|---|---|---|---|---|---|
| KF01 | 67.6-72.7 px | 5.73-5.76 | 5.38 | 1.01-1.02 | 0 | all |
| KF02 (tilted) | 72.2-83.5 px | 8.21-8.24 | 7.81 | 1.02-1.03 | 0 | all |
| KF12 (two lines) | 65.9-66.1 px | 9.32-9.34 | 8.78 | 1.01 | 0 | all |

**Moving test 3** (`frames/kf20/`, `renders/moving_test_kf20.json`, `_720p.mp4`, `_1080p.mp4`; control in `frames/kf20_control/`):
- path: layout keys3 KF19->KF20->KF21 with path3's Hermite path and PCHIP image-travel timing (recomputed on keys 17-23), re-anchored on this KF20 framing (offsets in position rotated by the bearing difference, bearing, pitch, log lens); film 75.40-77.37 crosses the apex at 76.4 into the dive
- render 13.99 s mean, 18.1 s max a frame (1080p, 180 deg blur, 16 spp, no denoiser; budget 25 s)
- image motion: ground p95 316 px/s mean (max 450); the lights themselves, carried through the two cameras: 286 px/s median (max 510), p95 734 (max 1600). Higher than path3's 237-418 px/s for these legs, because the proof's 30 mm framing (layout 20 mm) scales image speed by 1.5
- shimmer: isolated 2.3 px lights' 15x15 flux frame to frame, less their block's change: median 2.0 %, p90 9.8 % (max 15.5 %); sky 0.35 levels a frame (the pitch moves the gradient)
- wave (held camera, same timings): the lines' warm leading edge rises from 76.03 to 76.43 s (12 frames, 10-90 %; 14 first to 98 %); ring half-rise round the inland station 76.07 -> 76.57 (15 frames outward); round our station compressed (76.33-76.43)
- far towns (held camera): rise 77.00-77.27 (10-90 %), largest single-frame step 10.2 %, done before "power," ends (77.84). In the moving frames the far-band measure is swamped by the camera's reframing (82 % "step" as the dive brings new land into the band): not a light step

**Self-scores (mine, full size / 480 / 390):** KF01 6.5, KF02 6, KF12 6.5, KF20 6 (mean 6.25). My v2 self-scores ran 0.4 over the fresh reviewer, so expect about 5.8-6 cold.

**Honest doubts:**
- The figures are still procedural puppets: clothes are smooth tubes, hands small, hair a smooth helmet without strands. Cleaner, not yet animator-grade.
- Her eyes match in height and size of design, but read 17 vs 21 px wide (the far eye foreshortened at 3/4).
- KF02's flow still reads partly as dotted arcs; the mid-ground sources sit just under the horizon from this high camera, so "windows send words up" reads only at full size. The trees still read as blobs.
- The cloud from the street (low angle) shows a second, lower belly behind the first: rounded now, but layered.
- KF20's lower 40 % is still dark land: relief, fields and one tributary read at full size, barely at 390 px. Steam reads as industrial; the stations themselves are small.
- The wave's visible travel is 12-15 frames, at or under the brief's 15-20; the front's last 0.3 s (to 76.80) is too faint to count.
- The cloud's KF20 lift (1400 m over a 420 m base) is a per-shot height: layout must keep the cloud's height continuous through the climb and dive.
- The KF02 slab tower was re-sited in the proof only: layout's G.TOWERS still has it under the cloud.
- Plaster patches in KF01 are few now (shutters cover the flanks); the band is met on KF12's plaster and KF01's stone, under 3 % mid on KF12's right wall (2.08 %).
- Measures are mine (shimmer, wave, gaps); the shimmer and wave methods are new and not compared with a reviewer's.

## v3 files
`scripts/pfigure.py`, `pregion.py`, `p_headtest.py`, `panalyze3.py`, `pchecks3.py`; changed: `pkit.py`, `pcloud.py`, `pfacade.py`, `ptowers.py`, `p_kf01/02/12/20.py`, `pwall.py`, `pcolour.py`, `psheet.py`. Renders: `renders/P_KF01/02/12/20.png` (+480, 390), `timings.json`, `wall_check.json`, `colour_check.json` (v2 vs v3), `checks_v3.json`, `moving_test_kf20.*`. Frames: `frames/kf20/`, `kf20_control/`, `kf01_type/`, `kf02_type/`, `kf12_type/`. Blends 1.4-39 MB, no .blend1.

# (v2 record) Direction A hybrid: proof of the seven lock conditions (v2)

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


## v2 progress log (review-proof-v1 fixes; newest last)
- 05:20 Read review-proof-v1 whole. v1 renders, sheet and proof.md copied to `v1/`. Plan: cloud v3 first (G1), then the facade bake (G2), KF02, KF01, KF12, KF20, type crops with a new 16 px quiet-stage measure, then moving test 2 (KF20) alone on the CPU.
- 05:30 Facade (G2): the orange flecks traced to the plaster sitting right at the painted terminator (south face, key 15 deg off its plane): the brushed bump and terminator jitter flipped single dabs into the warm key. Plaster now takes no jitter and a weak bump; fine grain halved (tooth 2.8 to 1.4 %, fine dabs 7 to 3.5 %); large soft value shifts added (a sky-fill gradient up the wall, 4-9 m washes). Rebaked (210 s).
- 05:45 Cloud v3 (G1, `pcloud.py`): 7 masses, each a cauliflower of heads 0.36-0.62 of its radius (none under 112 m = 13 % of the width), skirts so the sides come down into the base, a baked Cycles AO for the crevices, painted dusk light from a key swung to the afterglow's side of the frame (the true sun backlit it from the city: the v1 putty), soft translucent edge, no rim. Six test renders to get there (putty, bear ears, columns, popcorn, cauliflower).
- 06:00 KF02 (G5, G6): caption moved onto her block's mansard: no frame of the old camera fits a 74 px line on the slate, so a probe over 10 key positions chose (40, 25, 36), the line tilted -8 deg along the roof, the move slowed to 2.5 m/s. Dormers re-made zinc-clad (dark) with unlit attics, rebaked. Streams: sources = lit windows seen on the key and the last frame, 300 m or further, 3 per 18 px column; destinations by angle from a focal point over the base (non-crossing by construction), paths lift 45 m then run to the base; pairs still crossing on any 6th frame lose a stream. 30 streams + hers. Tokens: a per-token ease (warp) so the near part of each path carries its share of tokens; no threads. Her words: the same gold tokens from 40 px left of the "h" straight to the base.
- 06:20 KF01 (G2-G4): 180 mm (head 286 px), aimed on the opening and room; lamp moved onto a side table behind her (seen right of her head, out of her thread's way); props in the lamp shader (lamp, side table, chair, desk, a framed print on the side wall); laptop lid silver and lamp-lit with a cool bezel glow, a keyboard glow and a cool pool on the desk; screen key 2.1 to 2.9; ray-cast cast shadows per vertex in the lamp shader (`pkit.person_shadows`); bob's side curtains slimmed (`pkit.slim_bob`); desk narrowed to end inside the opening; warm spill on the left reveal.
- 06:30 KF12 (G2-G4): 135 mm framed on the French window with board shutters folded back each side (the words on the left one); the railing's top near the frame's bottom (skirt out of frame), balusters 20 % thinner and a mid value with a sky rim; a custom pose (near hand palm-down gripping the rail, elbow down); the breath starts 38 px off her lips and tapers in; phone light 0.9 to 2.4 and cooler; props lit (lamp, cupboard, books with spines, picture); rose-dusk tint on the facade.
- 06:40 KF20 (rewritten): camera 3 km west and 4 km back, 30 mm, bearing 356.5 (stations at x 299 and 1710); act-3 blue sky with a muted horizon remnant; land and sea one mesh with the coast drawn in the shader from a signed distance (smooth); land median 44/255; sea a sky-coloured mirror; plumes 3.4x (2.6 km, radius to 980 m) lit from below; power lines run 220 m beside the roads as shortest-path trees from each station (none crossing, none over the cloud on screen); the lattice villages and the uniform farm scatter replaced by villages and farms along the roads; the cloud's moon shadow on the land under it; the web's wave and the towns' rise driven in the shader by a keyed wave front (75.85 s start, last town at 76.4).
- 06:45 First full-size stills and type crops: KF01 3.59:1 (the side-table lamp lit the wall behind the words) and KF12 4.39:1 (the spill on the shutter) fail; fixes: the lamp's shade now sends 30 % of its light up the wall; KF12 spill 0.16 to 0.10 and the shutter darker. The cloud base still read as stacked plates from the street: v3.1 flattens every mass onto one floor.
- 07:00 Cloud v3.2: heads no longer hang below their mass's waist and the skirts fill the waist (0.97 r at 0.30 r over the base), so the base is one flat floor with a scalloped outline. Final stills re-rendered (KF02, KF20 on v3.2); KF01, KF12, KF02 type crops on all 60 frames pass. The 16 px measure on KF02's tilted line first flagged glyph pixels its axis box clipped; it now masks the line's rotated band (1.36 em tall, 10 px end allowance).
- 07:09 Moving test 2 (KF20, 60 frames, alone on the CPU): 11.98 s mean, 15.6 s max. Analysis, colour and wall checks, proof sheet, this document.

## v2 result (review-proof-v1 fixes on the same four frames)
Every fix the brief lists is landed and measured; the four frames, the 480 and 390 px views, the cloud at three sizes and
moving test 2 are on `proof-sheet.jpg`. v1's renders, sheet, moving test and proof are in `v1/`.

| Fix | What was done | Measured |
|---|---|---|
| 1 Cloud | `pcloud.py`: 7 masses, each a cauliflower of heads (none under r 112 m = 13 % of the 1.75 km width; the reviewer's floor is 8 %); skirts fill each mass's waist so the base is one flat floor; baked AO darkens crevices; painted key from the afterglow's side of the frame (24 deg up); soft translucent edge (30 % grazing band, slight lift, no sun-dependent rim). One cache, `bake/cloud_v3.npz`, used by KF02 and KF20 | KF02 600 px wide, KF20 112 px; reads as cumulus at 1080, 390 and 64 px on the sheet (my eye; see doubts) |
| 2 Walls, rooms | fleck cause removed (plaster no longer flips into the warm key at the terminator); fine grain halved; sky-fill gradient and broad washes; KF01 reframed at 180 mm; KF12 at 135 mm with board shutters; KF01 props: lamp on a side table, chair, desk, laptop, framed print; KF12: standard lamp, cupboard, books with spines, picture, all in the lamp shader | flecks 257 to 0 per 10k px (KF01) and 225 to 0 (KF12); fine 1.92 to 0.80 % and 2.57 to 1.10 %; largest plain wall: KF01 right wall about 25 % of the width, KF12 left wall about 18 % |
| 3 Figures | ray-cast cast shadows per vertex in the lamp shader (both lamps, soft discs); KF01 screen key 2.9 with a silver lid, cool bezel glow, keyboard glow and a cool pool on the desk; KF12 phone light 2.4; bob slimmed and ears tucked; desk 1.0 m (inside the opening); KF12 pose: near hand palm-down gripping the rail, elbow down; breath starts off the lips; the rail is cropped at its top, so no seat or skirt shows; no palm-out wave | KF01 head 286 px; KF12 breath starts 37.7 px off the lips |
| 4 Streams | KF02: 31 streams from lit windows (300 m+, seen on the key and the last frame) plus hers; destinations ordered by angle round a focal point over the base, each path lifts 45 m then runs straight to the base; any pair still crossing on any 6th frame or the key or the last loses its weaker stream; tapered streaks with the bright head up, no threads, a per-token ease; her words: the same gold tokens leave 64 px left of the "h"; no hook. KF20: power lines are shortest-path trees along the roads, none crossing | 32 streams, crossings 0 on the key (and on the checked frames); KF20 11 lines, 0 crossings in plan, 1 dropped because it passed over the cloud on screen |
| 5 Behind text | KF02's camera moved (40, 25, 36) after a 10-position probe so the line, tilted -8 deg along the roof, sits on the mansard on every frame (24 px inside the eave and ends); dormers zinc-clad, attics unlit; move 4 to 2.5 m/s. New measure in `pkit_measure`: no pixel over max(0.22, 2.5x the ring median) within 16 px of any glyph, plus the p99 ring ratio | near16 = 0 bright pixels on all 60 frames of KF01, KF02 and KF12 |
| 6 KF20 | land median 44/255 (was 33); sea a sky-coloured mirror; stations at x 299 (16 % in) and 1710 (11 % in); plumes 2.6 km tall, radius to 980 m (3.4x), lit warm from below; power lines 220 m beside the roads; villages every 2.6-4.6 km on the roads, farms every 380-600 m beside them, the uniform scatter gone; coast from a signed distance in the shader (smooth); cloud's moon shadow on the land; flares full from "industrial"; the wave starts on "multiplied" (75.85 s) and reaches the last town at the key | sea 12.7 %; cloud 112 px; 1704 farm lights; wave 58.8 km/s |
| 7 Colour, moving test 2 | KF01 warm room in a bluer wall (tint 0.84/0.88/1.04); KF02 bluer sky above the cloud; KF12 rose-dusk tint (act 2); KF20 act-3 blue night. Moving test: KF20 dolly in depth 420 m/s, 25 m/s down, film 75.40-77.37 s, 1080p, 180 deg blur, 16 spp, no denoiser | mean Lab b*: KF01 +0.5, KF02 -5.7, KF12 +1.9, KF20 -19.6 (v1 -2.3, -4.0, -1.1, -5.9); smallest pairwise Delta E 13.5 (v1 7.9). Moving test 11.98 s mean, 15.6 s max (25 s budget); sky 0.001 levels a frame; specks outside the wave 0.41 % mean, 1.87 % max step |

**Type, every frame of each move** (crops at 32/32/24 spp, the reviewers' ring method):

| Frame | Em | Ratio p95 | Ratio p99 | Halo min | Near 16 px | Title-safe |
|---|---|---|---|---|---|---|
| KF01 | 67.6-72.7 px | 5.73-5.76 | 5.38 | 1.01 | 0 | all |
| KF02 (tilted -8 deg) | 71.5-83.5 px | 8.29-8.37 | 7.83 | 1.02 | 0 | all |
| KF12 | 65.5-66.5 px | 5.08-5.10 | 4.77 | 0.90 | 0 | all |

Renders: KF01 22.5 s (32 spp), KF02 13.7 s (24), KF12 19.3 s (32), KF20 11.6 s (16).

**Moving test 2** (`frames/kf20/`, `renders/moving_test_kf20.json`, `renders/moving_test_kf20_720p.mp4` and `_1080p.mp4`):
- 60 frames, mean 11.98 s, max 15.6 s, min 10.88 s a frame
- the near-field speck energy rises smoothly from frame 21 to 27: that is the towns coming up behind the wave. Outside it the frame step is 0.41 % mean and 1.87 % max, so no shimmer
- the far inland band triples from frame 40 to 48 (76.7-77.0 s): the far towns, beyond the web, come up after the key. The rise is monotone, but steep (38 % in one step at frame 41)

**Self-scores (my own, not a review; full size, 480, 390):** KF01 6, KF02 6, KF12 6, KF20 5.5, a mean of 5.9. v1 had my 5.6 against the reviewer's 5.1, so expect the cold score to come in lower.

**Honest doubts:**
- **The cloud.** It now reads as a cauliflower cumulus to me. Two risks:
  - its heads are evenly rounded balls and may read as "popcorn", the fault A had;
  - from the street its flat base shows a scalloped outline that can still read as layered plates.

  Its key is swung to bearing 205: the true sun would backlight it from the city. That is a painted choice the bible allows ("the cloud re-lit per act"), but it is not the scene's sun.
- **Wall relief.** Halving the grain dropped mid relief to 1.0 % (KF01) and 1.6 % (KF12). That is under the bible's 3-8 % texture rule. The reviewer's G2 and the bible conflict; I followed the reviewer.
- **KF02.** The caption had to tilt -8 deg to fit the roof, and the camera moved 12 m. Story-wise the line now floats over her roof, not at her window. The flow is a fan of far streams: 32 reads as many, but not as a torrent. The sky is about 45 % of the frame (graded, not a wall).
- **KF01 and KF12.** The figures are still bpeople3 puppets.
  - The bob's left curtain is still a large dark lobe, and a small pale ear knob shows in KF01.
  - KF12's lamp is very bright and cut by the jamb. Her upper arm length is unchanged: bpeople3 fixes it, and I only re-posed the hand.
  - KF12 reads warm-brown more than rose.
- **KF20.**
  - The lower half is empty dark land. With the scatter gone, only the roads carry lights.
  - The plumes lit from below can read as torch beams.
  - The station cores render as white pucks.
  - Only 11 power lines survive (one dropped over the cloud).
  - The far towns' rise after the key is steep in the moving test.
- **Measures.** The 16 px measure is mine. Its first version miscounted on the tilted line until it masked the rotated band. Its threshold (L 0.22, or 2.5x the ring median) is a choice, not a rule from the bible.

## v1 (kept for the record; superseded by v2 above)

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
- `proof-sheet.jpg` (v2)
- v2 additions: `scripts/pcloud.py` (cloud v3), `scripts/panalyze20.py` (moving test 2), `scripts/pcolour.py`, `scripts/pwall.py`; `renders/colour_check.json`, `wall_check.json`, `cloud_box.json`, `moving_test_kf20*.{json,mp4}`; `frames/kf20/`; `bake/cloud_v3.npz`; `v1/` (v1 renders, sheet, moving test, proof)
