# Quadrillion: style guide (stage 3, style frames)

## Progress log, v3 (art director, Dec 28): working notes, kept so the work survives a cut

- Brief: fix SF6, SF2, SF3, SF4, SF7 per `review-style-v2.md` (SF1 and SF5 LOCKED, untouched); figure design sheet (`figures/`); coherent word declutter and a 30 fps 1080p moving test with G9; a 64 spp words layer test; all frames timed at the shot settings (16 spp, no denoiser) and motion blur measured on one frame.
- v2 frames, masks, moving test and sheet copied to `frames/v2/`.
- SF6 done (render 16.2 s warm, 16 spp + OIDN): face lit as cloud (sky key, dark mauve-grey foot to warm-white tops, cool creases, honey only low), relief p5..p95 -10 %/+9 %, cauliflower crest by 2D distance (crown y 68.6), strip feathered with wandering edges, headline "FAIR OPENS" (R83-3). FAIR OPENS em 72.0 px (mask / font ink), ring 7.11:1 (7.13:1 encoded).
- SF7 done (14.2 s warm): rings leave through the opening (inside its outline until 0.35 m out), rooms lit (lower opening 0.19-0.20, text zone 0.06, facade 0.07 with courses), answer 30 px right (8.83:1, 8.59:1 encoded, em 68.9). Figure sheet `figures/figure_design_sheet.jpg` from `scripts/sfpeople.py` (metaball people), used in SF7. `sflib.render_mask` now includes metaballs.
- SF2 done (21.3 s warm at 16 spp + OIDN): one cloud layer (`sfcloud.glow_shell3`) with near cumulus texture, thick in the lower third, thin over the land; three gaps as holes with wisped, glow-lit edges and warm-lit floors; deck stops at the bay; lights graded 1-3 px from each core, fading far; rivers hidden under thick cloud; separate near-head mesh dropped (cost down).
- SF3 done (16.1 s warm), moment 1:21.0: organic city from `sfregion.city_density3` (no rectangle: lights by density on jittered lattices, grid rows only in the core, arms along main roads), lit quays, 5 bridges, park paths (a lit ring read as a track: removed), river bends west of the city (`river_y3`, R83-4), cool near-black land.
- SF4 done (15.9 s warm): 81 clumps (`sfcloud.clump_mesh`/`mat_clump`, one mesh, shared flat bases, backlit dusk shading), rain only under clumps, roofs in families and darker walls (`mat_stage` roof_var/roof_family/wall_k), ragged city ground, suburbs in city tones, woodlots, region land with towns, woods, roads, lights. Doubt: the city's block footprint is still a rectangle from this angle (world).
- SF2 light fix (10:00): `lights_measure.py` found the lights through the far glow at 2.1:1 (plan line 23: 3:1); cover 0.30-0.50 and lights kept at 0.7+ of their strength at 2.0 x electric: 3.71:1 far, 5.18:1 at the gaps (R83-3). Re-rendered.
- Moving test at 30 fps 1080p (60 frames, base 16 spp, words layer 64 spp adaptive): G9 FAIL, 5 local jumps at 0:04.1-0:04.4: fast near words vanishing at the top edge (fade over one em < one frame's travel). Fix: fades over 0.3 s of the word's screen speed (`sfchar` v3b); words layer re-rendered over the same base layers.
- Timings at the shot settings (16 spp, no denoiser): warm mean 9.07 s, worst SF2 13.14 s; motion blur +13 %; re-sync +45 %; words layer 22.1 s; projection 17.0 s a frame average (20.6 h), 23.7 s worst. Plan rows R83-2 to R83-5 added. Look library (v3 materials appended from the frames), contact sheet and this guide rewritten for v3.

## Progress log, v2 (art director, Dec 28): working notes, kept so the work survives a cut

- Brief: fix SF1-SF4 per `review-style-v1.md`; add SF6 (wall face, strip, cliff base, 0:25) and SF7 (window-level facade, room answer, 0:45); a moving test; the underside's colour rule changes (production lead's decision, shot plan Revision 8.3).
- v1 frames and v1 contact sheet copied to `frames/v1/`.
- Done (08:15): SF1-SF4 fixed, SF6 and SF7 added, all seven rendered and measured; moving test (frames/move/); timings at the shot settings; look library, contact sheet, shot plan Revision 8.3 row and §2 colour rule. v1 guide text is superseded by the sections below (its evidence is in frames/v1/ and review-style-v1.md).

Dec 28, 2026, v3. The art director's look for the film, after the fresh review of v2 (`review-style-v2.md`: SF1 and SF5 LOCK; SF2, SF3, SF4, SF6, SF7 FIX) and the shot plan's Revision 8.3 (rows R83-1 to R83-5). Seven style frames are real Blender scenes, each rendered in Cycles at 1920x1080 from the film's own camera (`scripts/boards/campath.cam_at(t)`, the boards' 36 mm sensor across 1920 px) and built by the scripts in `04-style/scripts/`. Each is reproducible: `MESA_SHADER_CACHE_DISABLE=true python3.13 sfN_*.py`.

They follow the render rules of shot plan §5.0: no volumetrics, the deck as surface shells, a pre-lit (emission-only) stage, cards and sprites for far things, Cycles CPU, every value seeded or taken from the world functions. So the frames promise nothing the render can't deliver.

- Contact sheet: `style-frames-sheet.jpg` (all seven, the palette, times at the shot settings). The v2 frames, sheet and moving test are kept in `frames/v2/`, v1 in `frames/v1/`.
- Frames: `frames/sfN_*.png`, with 480x270 and 390 px copies beside each. Glyph masks: `frames/masks/`. Measures: `frames/sfN_*.json`, `frames/text_measures_v3.json`, `frames/sf2_0112_lights.json`, `frames/sf3_0120_lights.json`; times at the shot settings: `frames/shot_settings_times_v3.json`.
- Scene files (no `.blend1` backups, each under 90 MB): `sf1_0003.blend` 36.0 MB, `sf2_0112.blend` 63.4 MB, `sf3_0120.blend` 46.1 MB, `sf4_0205.blend` 48.5 MB, `sf5_0150.blend` 0.2 MB, `sf6_0025.blend` 25.4 MB, `sf7_0045.blend` 0.5 MB; `figures/figure_sheet.blend` 0.3 MB.
- The people: `figures/figure_design_sheet.jpg` (section 6.1).
- The shared look: `look_library.blend` (section 10).
- The moving test: `frames/move/` (section 9.2).

## 1. The seven frames: what changed in v3, and my cold read

My cold reads were made at full size, 480 px and 390 px before measuring. They are a check, not a verdict: twice now the reviewer has read misreads I did not (sand, craters, popcorn, a stadium in v1; a dust storm, cotton balls, a table in v2). A fresh reviewer must read these cold.

| # | Film time, camera | What changed in v3 (review-style-v2 item) | My cold read; the risk I still see |
|---|---|---|---|
| SF1 | 0:03.0, C1, 38 m up, 35 mm | LOCKED: unchanged (v2 render, v2 .blend) | As v2: "a cloudy dusk sky over a city and its river; a question in the sky" |
| SF6 | 0:25.0, C3, 1.13 km from the face, 1,000 m up, 24 mm | **Cloud lighting** (R83-2): the face lit by the sky from above, its tops brightest (warm white), its foot a darker mauve-grey with hanging lobes, creases cooler; honey only in the fine creases of the lower third and on the bellies just above the foot; a warm rim on the backlit crest. **Relief** at p5-p95 -10 % / +9 % (asked 8-12 %). **Crest**: cauliflower heads rolled by their 2D distance to the crest (no vertical pleats, no teeth), the crown at y 68.6 px (inside title-safe, 54 px). **Strip**: a band that lies on the face with feathered, wandering top and bottom edges (±6 m) and a slightly varying opacity, never a ticker bar; the base's lobes show below it. **Headline**: "FAIR OPENS" replaces "STORM HITS" (reason below) | "A great white cloud bank at dusk with a strip of writing along its foot." No storm, smoke or fire at full size or 390 px. Risks: the crown is a row of similar rounded heads of near-equal size and spacing (could read as a row of teeth or a hedge at 390 px); the strip, though feathered, is still a straight band across the whole frame |
| SF7 | 0:45.0, C5, 13.5 m out, 22 m up, 45 mm | **Rings leave through the opening**: each ring starts at the phone, moves out through the window opening (inside its outline until 0.35 m beyond the wall plane) in 0.4 s, then rises at 3.5 m/s, growing 0.5 → 1 and fading in over 0.3 s; at 0:45.0 the three rings are 0.55, 0.30 and 0.05 s old (0.47 m out, -0.06 m, -2.14 m from the wall plane). **Rooms lit**: warm, brighter than the facade (room lower opening 0.19-0.20 vs facade 0.07), with a lamp, desk, laptop, plant and chairs; the zone behind the answer held at 0.06. **Facade**: stone in courses (0.42 m) with joints and weathering. **Answer** moved 30 px right, clear of the casement leaf: 8.83:1 (8.59:1 encoded), em 68.9 px. **People** from the figure sheet (section 6.1): her typing at the desk, the woman on the phone in room 2, the man with the lease in room 3 beyond | "Two lit flats at dusk; in one the answer to a search, in the other a woman on the phone, her voice rising out of the window as arcs." Risks: at 390 px the arcs are small and could still read as eyebrows; the facade is a broad flat dark field (40 % of the frame) with only faint courses |
| SF2 | 1:12.5, C8, 3.3 km up, 20.5 mm | **One cloud layer** (`glow_shell3`): its own small cumulus near the camera (300/120 m cells, fading by 9 km), opaque in the lower third (no road light shows through it), thinning to the regional glow (cover 0.30-0.50, R83-3) over the land; **no separate near-head mesh**, so the near billows are quieter and smaller and there is no dark vertical bar; **three gaps** as holes with wisped edges sloping down 60 m, warm-lit rims and floors (lit streets, roads and villages); **the bay**: the deck stops at the water, its south shore lit; lights graded 1-3 px from each town's core, far fade beyond 60 km; rivers hidden under thick cloud. **Lights through the glow** at 3.7:1 (median) over the far land, 5.2:1 at the gaps' band | "Flying above a cloud layer at dusk; city lights through holes and thin cloud; the horizon glowing." Risks: the two near gaps are dark-floored and at 390 px can read as dark ponds in the cloud; the third gap is small and near the bay's dark water at the right, so "three gaps" is not obvious |
| SF3 | 1:21.0 (was 1:20.9), C10, 3.2 km up, 22.6 mm | **Organic city** (`city_density3`, `city_lights3`): lights by a density field on jittered lattices, a strict grid only in the core, seven radial main roads with lit arms, so the lit area has no straight side; **lit quays** both banks every 28 m; **five bridges** as single lines of lamps; park paths (the ring path that read as a track removed); **the river bends** west of the city (`river_y3`, R83-4) and stays straight through it (plan geography); **land** cool near-black (`#25262C`/`#2E2D33`, relief 0.75). Lights against the land: median 6.9:1. Kept: honey appearing among the city lights (`city_honey3`, strength 0.713 at 1:21.0) | "A big city at night from a plane, its river running through it, warm lights among the white." No table, rectangle or stadium at 480 or 390 px. Risks: the city's outline is a star of arms (radial roads) that could read as a splat or a spider; the straight lit river through the centre, with its quay lights, could read as a runway |
| SF5 | 1:50.6, C11, 5.5 m, 65 mm | LOCKED: unchanged | As v2: "a diagram of words paying attention to cup" |
| SF4 | 2:05.3, C13, 900 m up, 24 mm | **Clumps** (`clump_mesh`, `mat_clump`): 81 clumps on a 240 m lattice, each one mesh of 2-7 heads merged by a smooth maximum over a **shared flat base**, cauliflower lumps, scale 70-220 m, stretched along the wind; one light (backlit dusk: shaded sides mauve, tops pale, base darker, a gold rim on the sun side). **Rain** only under clumps (within 0.55 of a clump's radius), veils 12-26 px with drops and landing glows. **Near blocks** with facades: roofs in families and darker walls (`mat_stage` roof_var 0.16, roof_family 0.22, wall_k 0.58). **Region beyond**: relief to 110 km, towns with lights, woods (woodlots), roads, a ragged city ground | "Small clouds over a city at dusk, a few raining golden rain." Risks (I read these myself): **the clumps are still cartoon clouds** (clean rounded white heads, like an icon set) at 480 and 390 px; **the city is still a rectangle of blocks** on a darker plain from this angle (the world's block footprint), which the reviewer called a quilt or tray; the rain shafts read as thin golden threads more than rain |

**SF6's headline, and why.** The strip's eleven snippets are real public text of many kinds. At 0:25 the snippet nearest the centre is the most read, and the v2 headline "STORM HITS" put a weather-disaster word on a cloud bank, which a cold viewer reads as the cloud being a storm (the review's dust-storm read). "FAIR OPENS" (a news headline about a fair opening) is a public-text kind the strip needs (a headline), says nothing about weather, danger or the cloud, and has nearly the same width (363.4 m against 368.9 m), so the strip's layout is unchanged.

## 2. Rendering decisions (for every stage after this one)

| Decision | Value | Reason |
|---|---|---|
| Engine | Cycles CPU, Blackman-Harris 1.5 px, seed 0 (not animated). **Shots: the denoiser off, 16 spp.** **Words and motes in their own view layer at 64 spp with adaptive sampling (threshold 0.01, min 16)**, every other object a holdout, joined in linear light (alpha over). The frames here are 16 spp with OIDN (section 9) | Measured (section 9.2): at 16 spp a moving glyph's seed-to-seed flicker is 0.485 of its contrast; at 64 spp 0.198. OIDN does not reduce that flicker (v2) and costs 7-8 s a frame. Adaptive sampling halves the words layer's cost (41.5 → 21.2 s at 0:04.0) with no measurable change on the glyphs (p99.5 alpha difference 0.004) |
| Stage lighting | Emission only (0 diffuse or glossy bounces), every surface pre-lit in its shader | No noise, no bake to manage |
| View transform | Standard, look None, exposure 0 | Hex in = hex out |
| Haze | In the shader from the Camera Data view distance (`SF_Haze`) | No volumes |
| Static geometry | Every heightfield (underside, deck top, face, land) built once per shot from a fixed anchor, its pattern stored per vertex | Static in the world: no swimming |
| Text | Real glyphs, emissive, never graded, sized with `sflib.em_factor`; complex scripts through `sflib.shaped_text_obj` (HarfBuzz) | |
| **Rising words, declutter** | **Decided once per word over its whole life, never per frame** (`sfchar.word_slots`, `coherent_mult`): each slot has a fixed text and a fixed priority; on a fixed absolute time grid (0.05 s) a word yields to a higher-priority overlap, a repeat of its text in frame, or the frame edge, and every change of state is a fade of at least 0.3 s (smoothstep); motes fade in by their size (1.2-2.8 px) | The v2 test decided per frame, so words blinked in and out. Measured (section 9.2): the largest frame-to-frame alpha step of any in-frame word over 3.0-5.0 s is 0.17 (the smoothstep's peak over 0.3 s), never a one-frame pop |

## 3. Palette (hex, relative luminance)

One meaning per colour (shot plan §2.2). Characters are never graded. Changed in v3: the face (R83-2), the glow shell, Act 4's clumps, the night land, the window-level facade and rooms; the people (section 6.1).

| Role | Hex | L | Note |
|---|---|---|---|
| Hero and window text | `#FCF3E0` cream light | 0.902 | |
| Rising words, human text | `#F3E6C8` cream | 0.798 | |
| Tokens, the cloud's light | `#E8A94A` honey | 0.460 | |
| Token centre, glints | `#FFF4E0` warm white | | |
| Electricity | `#CFE0F2` electric | | Lights from altitude at 2.0 x this through the glow (R83-3) |
| Board words, "cup" | `#6A481B` ink honey | 0.070 | |
| Attention arcs | `#B9772A` | | |
| Ink | `#3A2E26` | 0.028 | |
| Underside (R83-1, SF1, unchanged) | core `#3E3239`-`#584852`, seam `#6A4818`-`#86591A`, belly `#7A5A3C`, far `#6E5560`, lit far edge `#D9A07C` | 0.03-0.12 | |
| **Face** (R83-2, `FACE_STOPS3`) | `#6E5C68` foot → `#86707A` → `#9C838C` → `#B89A9C` → `#D2BAB4` → `#E2D0CC` top | | Lobes `#5E4D58` (seams `#74584A`); belly honey `#A87850`; crest rim `#FFE2B4`; creases cool |
| **Glow shell** (`mat_glow_shell3`) | shadow `#5A5268`, lit `#A28E9C`, honey over towns `#C08A48`, rim `#D2AA84` | | Gap floors honey `#7E6046` |
| **Act 4 clumps** (`mat_clump`) | shade `#8C7686`, top `#D8C0C4`, base `#6A5058` | | Gold rim on the sun side |
| Night land (SF3) / river | `#25262C`-`#2E2D33` / `#2B2F3D`-`#353A4C` | | Cool near-black |
| **Stone at window level** (SF7) | `#544E49`, courses 0.42 m, joints 0.9 m | 0.07 | Weathering 3-4 % |
| **Rooms** (SF7) | lamp `#F4D8A8`, lamp pool `#E8B878`, back wall `#4E4038` | lower opening 0.19-0.20, behind text 0.06 | |
| Afterglow, sky, air | as v2 | | |
| Stage | as v2; Act 4 roofs in families (roof_var 0.16, roof_family 0.22), walls 0.58 | | |

## 4. The cloud (no volumes anywhere)

### The underside, seen from below (SF1; R83-1)

Unchanged from v2 (`sfstage.underside2`, `sflib.cloud_thickness`, `sfstage.mat_underside3`); hero ring p95 0.111, 5.93:1 (6.17:1 encoded).

### The wall's face and the cliff base (SF6; R83-2)

- **Geometry** (`sfcloud.face_wall3`): per column a grid from the foot to the crest; soft cells at four scales; the crest's heads as domes (q²); the roll over the top by a 2D distance transform to the crest, so no column streaks; behind the strip a band (592-684 m) held near the plane and ramped back into the bulge over 110-170 m, varying along the face, so no ledge.
- **Shading** (`sfcloud.mat_face3`): sky key light from above (0.50, -0.42, 0.76); colour by height (`FACE_STOPS3`); cool creases; honey only in the fine creases of the lower third and on down-facing low surfaces; a warm rim on the crest; foot lobes darker; alpha from facing and the crest's edge.
- **Strip**: opacity 0.6 x (0.92-1.08 noise), feathered over 11 m at top and bottom with edges wandering ±6 m (noise 1/150 m).
- **Measured**: relief p5-p95 -10.3 % / +8.7 % (std 0.057, `scripts/relief_measure.py`); top band 0.62, mid 0.34, above the strip 0.19, foot lobes 0.095 (luminance).

### The deck top from above (SF2; R83-3)

- **One layer** (`sfcloud.glow_shell3`, `mat_glow_shell3`): cover from the cloud's thickness at 2.5 km + 800 m (0.30-0.50); near the camera its own cumulus cells (300 m, 120 m) fading by 9 km and an opaque handover (0.88 to 2.9 km, regional by 5.4 km); rim colour per vertex; the shore cut by the coast's signed distance (the deck stops at the bay).
- **Gaps**: holes 800 m wide edges, wisps, the floor sloping 60 m down; floors lit warm (`gap_floor_glow`, honey `#7E6046`).
- **Lights**: graded 1-3 px by each town's core weight, 40-100 % kept by grade, min spacing 3 px, at least 0.7 of their strength under the glow, fading beyond 60 km; rivers hidden within 7 km under the deck.
- The v2 near-head mesh (550k vertices) is gone.

### Act 4's clumps (SF4)

`sfcloud.clump_mesh` (one mesh per clump: 2-7 heads by a smooth maximum, q^1.15 domes, cauliflower lumps by soft cells, a shared flat base, alpha at the base's rim) and `mat_clump` (one light, backlit dusk). Placement: a 240 m lattice, radius 70-220 m, height 0.36-0.48 of the radius, stretched north-east along the wind. Rain only under clumps. The v2 instanced puff prototypes are kept in the library for reference only.

## 5. The stage

### The city (`sfstage.city_mesh`, `mat_stage`)

As v2 (rhythm, piers, string courses, cornices, balconies, roof forms, landmarks, street trees), plus `mat_stage` parameters roof_var, roof_family and wall_k (defaults keep SF1's look; Act 4 uses 0.16 / 0.22 / 0.58 so roofs come in families and walls read darker than roofs from above).

### Window level (SF7, `sf7_window.py`)

Stone `#544E49` in 0.42 m courses with 0.9 m joints and 3-4 % weathering (`mat_stone`); reveals with a warm spill from the room (`mat_reveal`); sills; rooms pre-lit with a low warm gradient and a lamp (`mat_room`, lamp_k 1.6), furnished (desk, chairs, laptop, lamp with a cone shade, plant).

### The region at night (`sfregion.py`)

- As v2 for land, coast, settlements and roads.
- **v3**: `river_y3` (the river meanders west of x -1.5 km, R83-4); `city_density3` / `city_lights3` / `city_honey3` (the organic city: jittered lattices by density, the grid only in the core, 7 radial main roads, quays every 28 m, 5 bridges as single lines of lamps at x -1050, -560, -150, 420, 1150 m, 4 park paths, no ring path); `town_points(arms_out=True)` returns each light's arm mask; `mat_night_land(honey_col=...)`.
- SF4 uses the same region (relief to 110 km, towns, woodlots, road ribbons, road lamps beyond 4.5 km).

## 6. Characters and text (measured)

Measures (`scripts/measure.py ring ... --encoded`; `frames/text_measures_v3.json`): em from the glyph mask with the font's own outline heights (`measure.em_from_mask`); ring contrast is the WCAG ratio of the glyph core against the ring 2-6 px out at its worst 5 %, on the PNG and after a 1080 → 720p H.264 (CRF 23, yuv420p) → 1080 round trip.

| Text | em (px) | Ring, frame | Ring, encoded | Title-safe |
|---|---|---|---|---|
| SF1 hero line "hamburger near me?" (unchanged) | 86.7 | 5.93:1 | 6.17:1 | yes |
| SF6 strip "FAIR OPENS" | 72.0 | 7.11:1 | 7.13:1 | yes |
| SF6 the whole strip in frame | - | 7.11:1 | 7.18:1 | runs past both edges, as the coast does |
| SF7 her answer "Quay Diner" / "400 m" | 68.9 | **8.83:1** (ring p95 0.058) | **8.59:1** | yes; near/far 0.87 is the opening, not a patch |
| SF5 board "cup" (unchanged) | 74.5 | 6.83:1 | 6.84:1 | yes |

Worst case: the SF1 hero line at 5.93:1 (6.17:1 encoded), above 4.5:1. **Lights through the glow (SF2, plan line 23, 3:1)**: `scripts/lights_measure.py` (each light core, a local maximum standing out of a 7 px grey opening, against its 25 px median): far land y 230-420 median 3.71:1 (p25 2.63:1); the gaps' band y 420-560 median 5.18:1; y 560-700 (the opaque near cloud) has no lights by design (the detections there, 1.3:1, are cloud texture). SF3: lights against the land median 6.86:1 (p25 5.97:1).

### 6.1 The people (`figures/`, `scripts/sfpeople.py`)

`figure_design_sheet.jpg` (rendered `figure_sheet.png` and `figure_close.png`, from `figure_sheet.blend`): soft metaball figures, one family of proportions, faces as two eyes and a mouth placed on the head's surface, hair as shapes, no outlines, lit by the same pre-lit room light. The cast the plan needs (`sfpeople.CAST`): **her** at her laptop (lines 1-2 and 14), **the woman on the phone** in room 2 (line 15), **the man reading a lease** on a monitor in room 3 (line 16), **the older man** with a postcard and tablet in room 4 (line 17), and **the family at dinner** (line 38): **the mother**, **the father** and **the son**. **The 2017 researcher**: the plan has no person in the 2017 office (the board writes itself), so none is designed. Poses: typing, phone at the ear, reading, sitting, standing. SF7 uses her, the phone woman and the lease reader from the sheet.

## 7. Depth cues, per frame

| Frame | Cues |
|---|---|
| SF1 | As v2 |
| SF6 | Occlusion of heads over heads and of the crest over the sky; light falling from the tops to the darker foot; the strip in front of the face; the city under the base hazed |
| SF7 | Reveals and their shade; rooms behind the openings (lamp falloff, furniture overlapping); people overlapping furniture; the rings growing as they leave; the floor below at the frame foot |
| SF2 | Near cumulus cells over the thinner glow over the land (three layers); the gaps' sloping wisped edges; light size by distance; haze to the horizon; the earth's curvature |
| SF3 | Light size and density by distance; the river's convergence; relief |
| SF4 | Clump size by distance and overlaps; shared bases at one height; rain veils; near facades vs the region's towns; two-stage haze |
| SF5 | As v1 |

## 8. Review items (review-style-v2), resolved with evidence

| Item | Status | Evidence |
|---|---|---|
| SF4: clumps, shared flat bases, one light, varied scale and grouping | Framed; **at risk** (cartoon clouds) | 81 clumps, one mesh each; cold read in section 1 |
| SF4: near blocks with facades; region land beyond, never quilt or tray | Partly; **the city's block footprint still reads as a rectangle** | Facades, roof families, region towns, woods, roads |
| SF4: rain reading as rain | Framed; at risk (threads) | Veils 12-26 px under clumps only |
| SF6: cloud lighting, relief 8-12 %, strip feathered, base lobes, crown in title-safe, strip text | Done | Relief -10 %/+9 %; crown y 68.6; FAIR OPENS 7.11:1 |
| SF2: cloud over land, three gaps and bay, no lights through opaque cloud, no dark bar, quieter near billows | Done; gaps may read as ponds | Lights 3.71:1 / 5.18:1; one layer, no near-head mesh |
| SF3: organic city, lit quays and bridges, bending river, cool land, honey among lights | Done; star-shape risk | `city_density3`; R83-4 |
| SF7: rings leave through the opening; rooms warmer and brighter; answer clear of the leaf | Done | Ring log in `frames/sf7_0045.json`; 8.83:1 / 8.59:1 |
| Figure design sheet | Done | `figures/` |
| Rising words: one decision per word per life, fades ≥ 0.3 s; moving test at 30 fps; G9; words layer | Done | Section 9.2 |
| Timings at the shot settings; motion blur on one frame | Done | Section 9 |

## 9. Render times, the projection, and the moving test

### 9.1 Stills at the shot settings (measured, not estimated)

Every frame's own .blend rendered at the shot settings, 16 spp, denoiser off, Persistent Data on, on 4 CPU cores (`scripts/time_shot_settings.py` → `frames/shot_settings_times_v3.json`). Cold = scene sync + BVH + render; warm = the second render. The words layer is not in these (section 9.2); the frames' own words render in the same pass.

| Frame | Cold (s) | Warm (s) | As rendered (16 spp + OIDN), warm (s) |
|---|---|---|---|
| SF1 0:03 (locked) | 14.24 | 9.78 | 17.3 (v2) |
| SF6 0:25 | 11.92 | 9.94 | 16.2 |
| SF7 0:45 | 7.43 | 6.70 | 14.2 |
| SF2 1:12.5 | 19.64 | **13.14** (the worst) | 21.3 (before the light fix; 39.9 when re-rendered beside the moving test, so not a clean figure) |
| SF3 1:21.0 | 13.71 | 8.68 | 16.1 |
| SF5 1:50.6 (locked) | 7.65 | 7.16 | 15.7 (v2) |
| SF4 2:05.3 | 13.48 | 8.06 | 15.9 |
| **Mean** | 12.58 | **9.07** | |

### 9.2 The moving test (`scripts/moving_test.py`; output in `frames/move/`)

2.0 s of C1 at **30 fps, 1920x1080** (0:03.0-0:04.97, 60 frames) through SF1's camera move with the real materials: the underside and the stage built once for the shot, the camera, the hero line and the rising words updated every frame; the base at 16 spp without the denoiser, the words and motes in their own layer at 64 spp adaptive, composited in linear light. `move_c1_30fps.mp4`, frames `m000-m059.png`, layers in `raw/`, per-frame costs in `log_f30_000_060.txt` and `log_f30w_000_060.txt`.

- **The coherent declutter** (section 2): each word's overlaps and repeats are decided over its whole life; the numeric test over these 60 frames (`sfchar.rising_words_coherent` per frame, each word's alpha tracked by its slot) gives a largest frame-to-frame alpha step of 0.22 for any word (99 words), i.e. every change runs over several frames.
- **G9, first run** (`frames/move/prefix_edgefade/g9_c1_30fps.txt`): **FAIL, 5 local jumps at 0:04.1-0:04.4** (film time; 2-5 cells). I looked at each: near words ("pharmacy", "late again", "danke") crossing the screen at about 1,100-1,200 px/s vanished in one frame at the top edge, because their edge fade ran over one em (about 22 px), less than one frame's travel. The faint second "pharmacy" beside a bright one is a suppressed repeat at alpha 0.06 (its conflict holds it down), not a pop.
- **Fix**: every edge and clear-zone fade now runs over the distance the word covers in 0.3 s (its screen speed), never less than one em (`sfchar.rising_words_coherent`, v3b). The words layer was re-rendered over the unchanged base layers.
- **G9, after the fix**: **PASS, 0 local jumps, 0 whole-frame jumps** (`frames/move/g9_c1_30fps.txt`). Limits: G9 compares each step with 0.5 s either side, so on a 2.0 s clip it tests 0:03.53-0:04.43 only; the first and last 0.5 s are covered only by the numeric per-word alpha test above (largest step 0.22 a frame over all 60 frames), not by G9. By eye the near words now fade out over 3-5 frames well before the top edge, so they are dimmer in the frame's upper fifth; a suppressed repeat (a second "pharmacy") still shows as a ghost at about 6 % alpha for part of its life
- **Flicker and the words layer** (`log_layer.txt`, at 0:04.5, seeds 0 and 1 of the same frame, on the word pixels): words at 16 spp in the base flicker at **0.485** of their contrast (mean 0.0033, p95 0.030); in their own layer at 64 spp **0.198** (mean 0.0014, p95 0.010). Adaptive sampling on the layer (threshold 0.01, min 16) changes the glyphs by at most 0.004 of alpha (p99.5) and halves its cost (41.5 → 21.2 s at 0:04.0). Swimming surfaces: none (as v2: static geometry, per-vertex pattern).
- **Cost in the sequence** (60 frames): base 14.16 s a frame mean (the still is 9.78 s warm: re-syncing the per-frame words and hero costs **+45 %**), words layer **23.42 s** a frame mean in the first run, **22.1 s** (max 32.5 s) in the re-render after the fix; total about 37 s.
- **Motion blur** (`log_mblur.txt`, 0:04.0, SF1's scene, 16 spp, camera and hero line keyed over a 180° shutter): **13.79 s without, 15.65 s with (+1.9 s, +13 %)**, warm. The background smears with the camera; the hero line, keyed with it, stays sharp (`raw/mb_0.png`, `raw/mb_1.png`).

### 9.3 Projection for the film (4,362 frames)

| Basis | Per frame | Total |
|---|---|---|
| Shot settings, stills' warm mean | 9.07 s | 11.0 h |
| x 1.45 re-sync (measured in the sequence) x 1.13 motion blur (measured) | 14.9 s | 18.0 h |
| **+ the words layer on the two rising-word stretches** (C1 0:01.7-0:09.5 and C15 2:19.3-2:25.4, 417 frames, 22.1 s each, 2.6 h) | **17.0 s average** | **20.6 h** |
| The same with SF2's time (13.14 s, the worst) everywhere | 23.7 s average | 28.7 h |
| Budget (§5.0 rule 8) | 25 s | 30.3 h |

Every projection is under the budget; the worst-case margin is 5 %. Not in it: re-renders, the words layer on any other shot with small moving words (22 s a frame each), the compositing passes, and cold starts per shot (about +3.5 s once per shot, Persistent Data on). Levers if the test shot misses: a render border round the words (most of the layer's pixels are holdouts), 32 spp for the words layer, the light sprites beyond 60 km in SF2.

## 10. What the asset stage must build (and may take as is)

**Take as is.** `look_library.blend`: the node groups `SF_Haze` and `SF_Cloud`; the v2 `LK_` materials; and the **v3 looks appended from the v3 frames' own files** (`LK_*_v3`): `LK_deck_face_v3`, `LK_strip_band_v3`, `LK_strip_ink_v3` (SF6); `LK_deck_glow_v3`, `LK_night_land_v3`, `LK_rivers_v3`, `LK_electric_v3` (SF2); `LK_honey_v3`, `LK_town_glow_v3` (SF3); `LK_film_clump_v3`, `LK_film_haze_v3`, `LK_woodlots_v3`, `LK_rain_shaft_v3`, `LK_rain_bead_v3`, `LK_landing_glow_v3`, `LK_stage_city_v3`, `LK_stage_ground_v3`, `LK_roads_v3`, `LK_town_lights_v3` (SF4); `LK_stone_v3`, `LK_reveal_v3`, `LK_sill_v3`, `LK_low_0_v3`, `LK_wall_0_v3`, `LK_floor_0_v3`, `LK_lamp_shade_v3`, `LK_ring_v3`, `LK_answer_text_v3` and the people's skin, hair and clothes (SF7). Scripts: `sflib.py`, `sfstage.py`, `sfcloud.py` (`face_wall3`, `mat_face3`, `glow_shell3`, `mat_glow_shell3`, `clump_mesh`, `mat_clump`), `sfchar.py` (`word_slots`, `coherent_mult`, `rising_words_coherent`), `sfregion.py` (`river_y3`, `city_density3`, `city_lights3`, `city_honey3`), `sfpeople.py`, `measure.py`, `lights_measure.py`, `moving_test.py`.

**Build** (shot plan §5.1, with these looks):
1. `token_deck.blend`: the underside (v2); the face (`face_wall3` + `mat_face3`, R83-2); the deck top from above as one layer (`glow_shell3`, R83-3); the break's walls and the valley's puffs from SF4's clumps; the swell as the clump field rising.
2. `words_gn.blend`: the coherent declutter (fixed slots, one decision per life, fades ≥ 0.3 s); the words and motes in their own view layer at 64 spp adaptive.
3. `tokens_gn.blend`: rain as striated veils under clumps only.
4. `planet.blend`: `sfregion` v3 (the river's bend, R83-4; the organic city at region scale).
5. `city.blend`: the v2 blocks plus roof families for the aerial shots.
6. `her_block.blend`: SF7's stone in courses, reveals, sills, furnished lit rooms; the rings' exit path.
7. `people.blend`: from `figures/figure_sheet.blend` (`sfpeople.py`): rig the metaball figures (or remesh them) for the poses the plan needs.
8. `room2017.blend`: as v1 (SF5).
9. First test shot (rule 5.0.8): C3's wall at 0:24-0:27 with SF6's look at the shot settings, motion blur on.

## 11. Remaining doubts

1. **My cold reads are not the test.** Every frame needs a fresh cold reviewer, SF4 and SF2 first.
2. **SF4 still fails two of the review's asks in my own read**: the clumps look like cartoon clouds (clean rounded heads, an icon set) and the city is a rectangle of blocks on a plain (the world's block footprint seen from 900 m). The next steps are in the world (a ragged city edge in `city.blend`, R83-style) and in the clumps (wispier, flatter, darker bases with less white on top).
3. **SF2's gaps** have dark floors that can read as ponds at 390 px; the third gap sits by the bay's dark water.
4. **SF3's city** is star-shaped (radial roads); the straight lit river through it could read as a runway.
5. **SF6's crown** is a row of similar heads; the strip is still a band across the frame.
6. **SF7's arcs** are small at phone width; the facade is a large flat dark field.
7. **The words layer** costs 22.1 s a frame (64 spp adaptive; 2.6 h over the 417 frames of the two rising-word stretches) and the re-sync of per-frame words costs +45 % on the base on the frames where rising words are in view (C1 0:01.7-0:09.5 and C15 2:19.3-2:25.4); a render border round the words would cut it further.
8. **R83-4** changes C1's far river west of the city; SF1 is locked with the straight river, so layout must re-check C1's far view.
9. **The near rising words after the edge fix** fade out over 3-5 frames well before the top edge (fast words fade over 0.3 s of travel, up to about 350 px), so near words are dimmer in the frame's upper fifth; a suppressed repeat can show as a ghost at about 6 % alpha. G9 tested only 0:03.53-0:04.43 of the 2 s clip.
10. **SF2's own render time** in `frames/sf2_0112.json` (39.9 s warm) was measured while the moving test ran beside it; the clean figure is the shot-settings time (13.14 s warm).
