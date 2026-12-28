# Quadrillion: style guide (stage 3, style frames)

## Progress log, v2 (art director, Dec 28): working notes, kept so the work survives a cut

- Brief: fix SF1-SF4 per `review-style-v1.md`; add SF6 (wall face, strip, cliff base, 0:25) and SF7 (window-level facade, room answer, 0:45); a moving test; the underside's colour rule changes (production lead's decision, shot plan Revision 8.3).
- v1 frames and v1 contact sheet copied to `frames/v1/`.
- Done (08:15): SF1-SF4 fixed, SF6 and SF7 added, all seven rendered and measured; moving test (frames/move/); timings at the shot settings; look library, contact sheet, shot plan Revision 8.3 row and §2 colour rule. v1 guide text is superseded by the sections below (its evidence is in frames/v1/ and review-style-v1.md).

Dec 28, 2026, v2. The art director's look for the film, after the fresh review of v1 (`review-style-v1.md`: FIX; SF5 LOCK) and the production lead's decision on the underside (shot plan Revision 8.3). Seven style frames are real Blender scenes, each rendered in Cycles at 1920x1080 from the film's own camera (`scripts/boards/campath.cam_at(t)`, the boards' 36 mm sensor across 1920 px) and built by the scripts in `04-style/scripts/`. Each is reproducible: `MESA_SHADER_CACHE_DISABLE=true python3.13 sfN_*.py`.

They follow the render rules of shot plan §5.0: no volumetrics, the deck as surface shells, a pre-lit (emission-only) stage, cards and sprites for far things, Cycles CPU, every value seeded or taken from the world functions. So the frames promise nothing the render can't deliver.

- Contact sheet: `style-frames-sheet.jpg` (all seven, and the palette). The v1 frames and sheet are kept in `frames/v1/`.
- Frames: `frames/sfN_*.png`, with 480x270 and 390 px copies beside each. Glyph masks: `frames/masks/`. Measures and timings: `frames/sfN_*.json`.
- Scene files (no `.blend1` backups, each under 90 MB): `sf1_0003.blend` 36.0 MB, `sf2_0112.blend` 74.1 MB, `sf3_0120.blend` 45.3 MB, `sf4_0205.blend` 31.7 MB, `sf5_0150.blend` 0.2 MB, `sf6_0025.blend` 19.0 MB, `sf7_0045.blend` 0.4 MB.
- The shared look: `look_library.blend` (section 10).
- The moving test: `frames/move/` (section 9.2).

## 1. The seven frames: what changed in v2, and my cold read

My own cold reads were made at full size, 480 px and 390 px before measuring. They are a check, not a verdict: the v1 reads I wrote here were too kind (the reviewer read sand, craters, popcorn and a stadium where I did not). A fresh reviewer must read these cold.

| # | Film time, camera | Locks | What changed from v1 (review item) | My cold read; the risk I still see |
|---|---|---|---|---|
| SF1 | 0:03.0, C1, 38 m up, 35 mm | The underside as a lit cloud base; the slit; the soft skyline; the river; the hero line; far rising words | Underside rebuilt to Revision 8.3 (fix 1): mauve-grey cloud, honey only in seams, glow pockets and lit bellies; the pattern is the cloud's thickness (soft warped cells, 340 m) per vertex, no Voronoi bands; far off it eases to a smooth gradient. Near facades (fix 2): each building its own window rhythm and groups with solid piers, dark windows at 0.87 of the facade (about 1.15:1), string courses, shop band, a thin cornice, balconies on the new town; no bright roof line. Skyline (fix 3): pitched roofs and chimneys on the old town, attics and roof huts in the mid city, set-back top floors and plant rooms on the new town, four landmark towers (a church spire). River (fix 4): darker and cooler than the street, the slit's reflection as a warm streak broken by ripples up the far river, lit quay lines on both banks. Words (fix 5): no overlaps, none cut by the frame, no word twice | "A cloudy dusk sky over a city and its river; a question in the sky." At 390 px: still a cloudy evening sky, never a brown lid. Risk: the honey seams are strongest near the frame top and could read as fire-glow at sunset; the near facade still carries a regular grid of small windows on its far part |
| SF6 (new) | 0:25.0, C3, 1.13 km from the face, 1,000 m up, 24 mm | The wall's face as a cloud bank; the strip; the cliff base | New. The face is a heightfield standing on the face plane, its bulge built of soft merged heads at four scales (520/210/90/35 m) in columns; the plan's FACE_STOPS gradient (honey glowing from within at the base, lavender at the top); creases darker and cooler; the billowed top backlit; the foot's hanging lobes carry the underside to the edge. The strip: cream paper-light at 60 % opacity, feathered top, one row of the eleven snippets in dark ink, every script shaped by HarfBuzz (Arabic joined, Devanagari conjuncts) through `sflib.shaped_text_obj` | "A huge cloud bank, glowing gold at its foot, with a strip of writing along it." No curtain, domes, lampshades or jellyfish. Risk: faint vertical shading streaks in the flat band just above the strip (where the face is held flat for the strip); the top silhouette is smooth, more ridge than cauliflower |
| SF7 (new) | 0:45.0, C5, 13.5 m out, 22 m up, 45 mm | The near city at its closest; her answer in the window; room 2's voice | New. The east face in dusk shade (#625C56, luminance 0.11); window openings with rounded stone surrounds, deep reveals, sills that catch the sky, the floor below's openings at the frame foot; casements open inward; rooms dim and warm (back wall #4E4038, a lamp pool); her answer "Quay Diner" / "400 m" in light cream at em 68 px; room 2's three speech arcs (about 100 deg each) rising out of the window | "An answer appearing in a lit window at dusk; next door someone on the phone." Risk: the people are crude rigid-part puppets (the asset stage owes proper figures); the arcs are small (53 px, the plan's size) and could read as eyebrows in a still |
| SF2 | 1:12.5, C8, 3.3 km up, 20.5 mm | The deck top from above at "at this scale" | Rebuilt to plan line 23 (fixes 1-5): billowed cloud only near the camera (heads at four scales gathered into towers and cloud streets along the wind, smooth merged cells, never hemispheres; honey in the creases; the towns' light pattern through them), fading over 3.6-6.8 km into a translucent glow shell (cover 0.35-0.5) over real land: relief, rivers, roads as strings of light, organic towns, the coast, the bay's dark water with its lit south shore; the three gaps where the cloud thins out over 1.3 km in wisps (no walls, no streaks); the deck's west edge with lit land beyond to a hazy horizon; no box silhouettes on the horizon. Lights read through the glow at 3:1 (section 6) | "Flying over clouds at dusk above a lit landscape; town lights through a thin layer of cloud." Risks: the gaps are dark over the uninhabited hills and can read as dark lakes; the lower right (the break's rim at the frame foot, where the cloud thins) reads as mist; the roads' strings of light are regular |
| SF3 | 1:20.9 (was 1:20.5), C10, 3.2 km up, 22.6 mm | "Cognitive": the land at night, the lights on, honey growing among them | Moved inside the reviewer's window (fix 8) so the city fills more of the frame. Coast (fix 1) feathered over 2.5 px by a signed distance; no light on the sea (fix 2); towns as settlements (fix 3): each on its own street grid, a dense bright core thinning outward, arms along its roads; the city from its own street grid, densest and brightest in the old town, its outline ragged, its park with lit paths; light sizes fall with distance, the halo at most 2.8 x the core (fix 4); honey at its own positions inside the clusters (fix 5); relief baked as hill shading at 6-10 % (fix 6); continuous rivers from their sources to the sea (fix 7) | "A city at night seen from a plane, white and warm lights mixed, a park and a river through it." Never fog, dawn or lights out. Risks: the city's block grid still gives the lit area straight sides with the dark park as a notch (a "stadium" read is weaker but possible); the upper half is mostly dark hills (the world's uninhabited crest) |
| SF4 | 2:05.3, C13, 900 m up, 24 mm | Act 4's layer of small clouds and the first rain | Puffs (fix 1) placed by cloud streets along the wind: strong scale contrast (a few large heads with two to four smaller heads merging into them, many small), base heights varied, softer edges, honey bellies stronger. Rain (fix 2) as soft striated veils about 16 px wide fading in toward the roofs, drops drawn with their 1.8 x smear, a landing glow on each roof, and only shafts whose roof is in frame. City (fix 3): roof forms, landmark towers, street trees and the park's trees. Sky (fix 4) kept: the swell's face enters it about 1.1 s later (its top at the cliff line crosses y 590 px at about 2:06.4) | "Little clouds raining golden rain on a city at dusk." Risks: at 390 px the small puffs can still read as cotton balls; the city at the frame foot still reads as a block grid (quiet, but gridded) |
| SF5 | 1:50.6, C11, 5.5 m, 65 mm | The 2017 board | Unchanged (LOCK). The reviewer's notes are for the shot team: a warm-white glint on "cup" as it lands, the left stack cropped through a gap, secondary life partly in the blank lower third | As v1: "a diagram of words paying attention to cup" |

## 2. Rendering decisions (for every stage after this one)

| Decision | Value | Reason |
|---|---|---|
| Engine | Cycles CPU, Blackman-Harris 1.5 px, seed 0 (not animated). **Shots: the denoiser off; 16 spp, and 32 spp where small moving words or motes are in frame (C1 0:01.7-0:09.5, C15 2:19.3-2:25.4)** (the frames here are 16 spp with OIDN; section 9.2) | The moving test showed that on this emission-only stage OIDN does not reduce the flicker of moving glyphs (16 spp with and without it: 40 % and 39 % of their contrast) and changes the still image by at most 0.009-0.029 of luminance (p99.9, SF2 and SF4), while it costs 7-8 s of every frame (SF2 25.7 → 17.4 s, SF4 17.9 → 10.4 s). 32 spp without it cuts glyph flicker to 23 %. |
| Stage lighting | Emission only (0 diffuse or glossy bounces), every surface pre-lit in its shader | No noise, no bake to manage; its cost is camera rays plus transparency. |
| View transform | Standard, look None, exposure 0 | Hex in = hex out: the palette and every contrast figure hold. |
| Haze | In the shader from the Camera Data view distance (`SF_Haze`) | No volumes; correct behind transparent cloud edges. |
| Static geometry | Every heightfield (underside, deck top, face, land) is built once per shot from a fixed anchor, and its pattern (thickness, bellies, shade) is stored per vertex | Static in the world, so a moving camera sees fixed geometry: no swimming (section 9.2). |
| Text | Real glyphs, emissive, never graded, sized with `sflib.em_factor`; scripts that need shaping (the strip's Arabic and Devanagari, its Chinese from a .ttc) through `sflib.shaped_text_obj` (HarfBuzz) | Blender does not shape complex scripts: its own text would write Arabic unjoined and Devanagari without conjuncts. |

## 3. Palette (hex, relative luminance)

One meaning per colour (shot plan §2.2). Characters are never graded. Changed in v2: the underside (Revision 8.3).

| Role | Hex | L | Note |
|---|---|---|---|
| Hero and window text | `#FCF3E0` cream light | 0.902 | |
| Rising words, human text | `#F3E6C8` cream | 0.798 | |
| Tokens, the cloud's light | `#E8A94A` honey | 0.460 | |
| Token centre, glints | `#FFF4E0` warm white | | |
| Electricity | `#CFE0F2` electric | | Lights from altitude are drawn at 1.6 x this where they must read through the glow (SF2) |
| Board words, "cup" | `#6A481B` ink honey | 0.070 | |
| Attention arcs | `#B9772A` | | |
| Ink | `#3A2E26` | 0.028 | |
| **Underside, pouch core** | `#3E3239` to `#584852` | 0.03-0.07 | Revision 8.3: mauve-grey cloud |
| **Underside, seam** (thin cloud, light from within) | `#6A4818` to `#86591A` | 0.07-0.12 | The brightest the underside gets behind text |
| **Underside, lit belly** (the side the afterglow lights) | `#7A5A3C` | 0.11 | |
| Underside, gap patch | `#4F4350` | | |
| Underside, far (haze) | `#6E5560` | 0.107 | |
| Underside, lit far edge | `#D9A07C` | 0.413 | Only under 2.5 deg of elevation |
| Deck top near, lit cap / shadow / crease | `#F2C793` / `#8A7896` / `#DC984C` | | Cool shadows: the anti-sand cue |
| Deck glow shell, lit / thin / honey over towns | `#6E5E66` / `#4C4250` / `#B47C3A` | | Dim, so the land reads through at 3:1 |
| Face gradient (world.FACE_STOPS) | `#E2AC5E` → `#E3B36C` → `#DDB48A` → `#D3B7A8` → `#CDBBC0` | | Base to top; creases x `#B7A3B8`; foot `#7A5A44` |
| Puff lit / shadow / belly | `#F5D2A4` / `#B89088` / `#F0A646` | | |
| Night land / its light / sea / river | `#37322E` / `#4D4640` / `#1F2433` / `#262A36` | | Rivers a step darker and cooler than the land |
| Afterglow, sky, air | as v1: `#E9C3A2`; sky `#B5AAC0` / `#958FB3` / `#6F6B92`; air under the deck `#6F6274`; open dusk `#8E7E90`; horizon `#C9A99E` | | |
| Stage | stone `#9C958D` (in dusk shade `#625C56`), brick `#7E5749`, plaster `#A89C84` `#A08A66` `#8C9581`, street `#4E4B4E`, water near `#2C3044` with the slit `#E9C3A2`/`#F1D2B0`, quay `#8A8178`, trees `#4E5A48` | | |
| Rooms | back wall `#4E4038` (0.06), floor `#3E332D`, lamp pool `#E8B878` | | |

## 4. The cloud (no volumes anywhere)

### The underside, seen from below (SF1; Revision 8.3)

- **Geometry** (`sfstage.underside2`): a polar heightfield built once per shot from a fixed anchor: pouches on a 320 m world grid hanging 25-55 m, on 1.1 km billows, flattened with distance.
- **Pattern** (`sflib.cloud_thickness`, per vertex): soft cells about 340 m across (a smooth minimum of the distances to jittered points), domain-warped so no two match, broken by an fbm so their edges are fuzzy, clumped by a 1.4 km field. The lit belly is where the cloud is thinner 40 m to the west (the side the afterglow lights from below).
- **Shading** (`sfstage.mat_underside3`): thick → mauve-grey core; thin → honey seam; west edge → honey-amber belly; glow pockets where words enter; 5-14 km out the contrast eases to a smooth gradient and hazes to `#6E5560`; the rose-amber under-lighting under 2.5 deg.
- **Tried and rejected in v2**: pouch geometry shaded by its normals (read as an underwater surface or silk), a thin-dominant pattern (honey with dark lumps), the thickness in the shader (two Voronoi evaluations: 25.6 s a frame, over budget). The per-vertex thickness costs nothing per sample: SF1 renders in 17.3 s warm.
- **Measured** (section 6): hero ring p95 0.111, 5.93:1 (6.18:1 encoded), no patch (near/far 1.03).

### The deck top near the camera, and the glow beyond (SF2)

- **Near** (`sfcloud.deck_top_near`): heads as merged soft cells at 1.3 km, 430 m and 150 m (never hemispheres, which read as bubble wrap, or fbm detail, which read as crumpled paper), on cloud streets along the wind (the wind blows to the north-east): towers on the streets, thin cloud between. Opaque near the camera; alpha falls over 3.6-6.8 km. Shading as v1 (`mat_cloud_top`), warmer caps.
- **Beyond** (`sfcloud.glow_shell`, `mat_glow_shell`): a translucent shell at 1,400 m over the deck region, cover 0.35-0.5 from the cloud's thickness at 2.5 km cells; dim lavender lit by the dusk; honey pooling over the towns beneath; thinning over 1.8 km toward every outer edge and over 1.3 km round each gap in wisps; starting with no edge under the near heads.
- **The gaps**: holes in both layers whose edges thin out in wisps; the ground, its relief and its lights seen through the thinning edge.

### The wall's face and the cliff base (SF6)

- **Geometry** (`sfcloud.face_wall`): a heightfield on the face plane, bulging toward the sea by up to about 160 m in soft merged heads at four scales, cells stretched 1.25 x upward (cumulus columns; at 1.6 x they read as vertical streaks); the top edge billowed (heads 85-120 m on 260 m and 95 m cells) and rolled over; the foot's hanging lobes 20-70 m below the base. The band of the strip (600-680 m) is held flat so the strip lies on the face, easing into the bulge over 120 m (over 45 m it left a ledge line).
- **Shading** (`sfcloud.mat_face`): FACE_STOPS by height, a soft sky light, darker cooler creases, a backlit rim on the top billows, the foot in lit-belly honey.

### Act 4's puffs (SF4)

As v1 (`sfcloud.puff_proto`, `mat_puff`), placed by cloud streets (`streets_field`, 700 m cells stretched 2.6 x along the wind) on the plan's 110 m grid: 5-17 % large heads (1.9-2.6 x) on the streets, each with two to four smaller heads merging into it; the rest small (0.45-1.1 x, skewed small); base heights varied by 22 m; softer silhouettes (edge 0.85), belly glow 1.25.

## 5. The stage

### The city (`sfstage.city_mesh`, `mat_stage`)

- **Soft blocks** with chamfered corners and roof edge, as v1.
- **Facade rhythm per building** (`bparams`, face attributes): floor height by kind, window pitch 1.0-1.45 x its kind's, half width 0.15-0.23, windows in groups of 3-5 with a solid pier between groups, a shop band on the ground floor of 60 % of buildings.
- **Dark windows** at 0.87 of the facade (about 1.15:1); lit windows in clusters at 45 %, dimmer than any character; windows dissolve into the facade tone beyond 1.2-2.2 km.
- **Relief that reads**: a string course at every floor line (+9 % with a shade line under it), the shop band 16 % darker, faces that look down shaded; within 900 m a thin cornice under every flat roof and stacked balconies on some new-town columns.
- **Roof forms** within 4-5 km: gable roofs (3-6 m) and chimneys on the old town, attics (half) or roof huts on the mid city, set-back top floors (55 %) and plant rooms on the new town. Roofs vary 0.62-1.24 in tone.
- **Landmarks** (`sfstage.LANDMARKS`, a proposal for layout and the asset stage): the old town's church tower with a spire (30 m + 16 m), a mid-city tower (44 m), two new-town towers (52 and 46 m), standing in for the blocks they overlap. Layout must place them clear of every camera path.
- **Street trees** along the mid-city and new-town streets and tree clumps on the meadows (`street_trees`), for the aerial shots.

### The river and the quay (SF1)

`sfstage.mat_water2`: near water reflects the shaded underside (dark mauve) and is darker and cooler than the street; the far water reflects the slit (the view ray dipping 0-1.3 deg), brightest toward due west, broken into flecks by ripples stretched across the line of sight. `quay_lines`: a pale stone kerb along both banks.

### The region at night (`sfregion.py`, SF2 and SF3)

- **Land**: the western hills, a regional relief inland (0-320 m), river valleys carved in; hill shading baked per vertex from a 3 x exaggerated relief, lit low from the west-north-west (6-10 % luminance); field tone varying at 3-7 km.
- **Coast**: `world.shore_x` as a table; a signed distance to the coast (by the coastline's local slope) feathers land into sea over 2.5 px on screen at every distance.
- **Rivers**: the city's river from its source 70 km inland through the hills and the city to the sea, and four regional rivers from their sources to their mouths; ribbons at least 2.2 px wide.
- **Settlements**: the world's town list (`scenes.TOWNS`, unchanged) plus villages on a jittered 2 km grid within 16 km and 3 km beyond, likelier near rivers and the coast, rarer on high ground except in valleys, none in the hill-crest gaps but the one lit village. Each is its own street grid (90-160 m blocks, turned), kept with a probability falling from its core, with arms along 3-5 roads.
- **The city** from its own street grid and blocks by a density field (`city_density`): densest at the old town's core, a second soft peak over the mid city, a ragged edge (fbm, 1.1 km), the park ragged with three lit paths.
- **Roads**: curved routes between neighbouring settlements as strings of small dim lights about 2.5-5 px apart.
- **Lights**: sized in pixels, falling with distance (cores 1.1-3.2 px; honey 1.8-3.4 px), the quad 2.8 x the core, thinned so no two are closer than 2.6 px; far towns get one faint shared glow.
- **Honey** (SF3): at its own positions on the half-block lattice between the white points, densest at the cores; in the city by the density field (the old town first).

## 6. Characters and text (measured)

Measures: em from the glyph mask with the font's own outline heights (`measure.em_from_mask`); ring contrast is the WCAG ratio of the glyph core against the ring 2-6 px out at its worst 5 % (95th percentile behind light text, 5th behind dark text), on the PNG and after a 1080 → 720p H.264 (CRF 23, yuv420p) → 1080 round trip.

| Text | em (px) | Ring, frame | Ring, encoded | Title-safe | Patch |
|---|---|---|---|---|---|
| SF1 hero line "hamburger near me?" (light cream on the underside) | 86.7 | 5.93:1 (ring p95 0.111) | 6.18:1 | yes | none: near/far 1.03 |
| SF6 strip "STORM HITS" (ink on the strip; recognition text) | 72.0 (cap height) | 6.62:1 | 6.70:1 | yes | n/a |
| SF6 the whole strip in frame (eleven kinds, all scripts) | - | 7.44:1 | 7.59:1 | the strip runs past both edges, as the coast does | n/a |
| SF7 her answer "Quay Diner" / "400 m" (light cream; the room behind) | 68.9 | 9.14:1 (ring p95 0.054) | 8.57:1 | yes | the room is darker than the facade 2-7 em away (0.71): that is the opening, not a halo; nothing is shaped round the text |
| SF5 board (unchanged) | 74.5 | 6.83:1 | 7.2:1 | yes | - |

**Lights reading through the glow (SF2, plan line 23: 3:1 or more).** Each light core against its local median (25 px), over the land under the glow (y 230-420): WCAG median 3.2:1 (luminance ratio 3.9); over the nearer land under the glow (y 420-700) 3.3:1 (luminance 4.5). The quartile below the median is 2.7:1 and 2.1:1: the dimmest road lights and village edges. SF3's lights against the night land: WCAG median 4.4:1 (luminance 7.0).

Rising words (SF1): 20 real words and 276 motes; no overlaps, none cut by the frame, no word twice (`sfchar.declutter`); 24 short queries (was 13).

## 7. Depth cues, per frame

| Frame | Cues |
|---|---|
| SF1 | Occlusion (buildings, trees, hills over the slit); relative scale of cells and blocks; aerial haze; perspective compression of the cells; the slit's reflection on the far water; the river's converging banks |
| SF6 | Occlusion of heads over heads; the face's gradient with height; the top silhouette against the sky; the strip in front of the face; the city under the base hazed to a silhouette |
| SF7 | The reveals' depth and their shade; the rooms behind the openings (back wall 4.5 m in, lamp falloff); the casements' angle; the sills and surrounds catching the sky; the floor below at the frame foot |
| SF2 | Head scale by distance; the near heads over the glow shell over the land (three layers, the land through the glow); haze to the horizon; the earth's curvature; light size by distance |
| SF3 | Light size and density by distance; relief shading; the coast's curve; the rivers' convergence |
| SF4 | Puff size by distance and their overlaps in clumps; rain veils converging; the field patchwork and street trees receding; two-stage haze |
| SF5 | As v1 |

## 8. Style-frame items, resolved with evidence (v2)

| Item | Status | Evidence |
|---|---|---|
| 1. Underside a lit cloud base, never smog, mud, sand or sea | Framed (SF1), to re-test cold | Revision 8.3 colours; thickness-driven cells; no stripes |
| 2. The wall's face a cloud bank, never a curtain, domes, lampshades or jellyfish | **Framed (SF6)**, to re-test cold | Merged heads in columns, FACE_STOPS, backlit billowed top |
| 3. Line 19's rings as speech arcs | **Framed (SF7)**: about 100 deg arcs, three rising, 53 px | Never nested quarter circles |
| 4. Flat fills get form | Framed where visible | The face, the glow shell (thickness), the land (relief), the meadows (trees) |
| 5. Cliff base as cloud; sky a smooth gradient | **Framed (SF6)** | Hanging lobes at the foot, never a ruled line (a 45 m flattening ramp left one: fixed with 120 m) |
| 6. Region deck top as weather over lit land; halos never bubbles | Framed (SF2, SF3) | Glow shell over land at 3:1; halo at most 2.8 x the core |
| 8. Facade column at window level dark and soft | **Framed (SF7)** | Stone in dusk shade, rounded surrounds |
| 10, 14. Deck top as cumulus; openings as gaps, never pools or craters | Framed (SF2), to re-test cold | Wispy thinning edges, no walls; doubt 2 |
| 11, 17. Act 4's layer of small clouds | Framed (SF4), to re-test cold | Streets, clumps, scale contrast; doubt 4 |
| 12, 13. "Cognitive" | Framed (SF3) at 1:20.9 | Night land kept dark; honey inside the clusters |
| 18. A few real words near the camera | Framed (SF1) | 20 real words |
| 7, 9, 15, 16; story §6.6-6.7; V7-05 | Not framed | Approaches as v1 (section 10); the valley's puffs and the funnel walls should take SF4's clumped puffs and SF2's wispy gap edges |

## 9. Render times, the projection, and the moving test

### 9.1 Stills

4 CPU cores, 1920x1080, 16 spp + OIDN (the frames as rendered). Cold = scene sync + BVH + render; warm = the second render with Persistent Data.

| Frame | Cold (s) | Warm (s) | Build (s) | Main cost |
|---|---|---|---|---|
| SF1 0:03 | 21.7 | 17.3 | 9.5 | Underside (per-vertex thickness), 2,000 blocks with roof forms and balconies, words |
| SF6 0:25 | 17.8 | 14.9 | 7.6 | Face heightfield, the strip's shaped glyphs |
| SF7 0:45 | 14.2 | 14.6 | 3.1 | Light |
| SF2 1:12.5 | 34.1 | 25.7 | 28.1 | Near heads (550k vertices), the glow shell and the land over 230 km (alpha layers), 20,000 light sprites |
| SF3 1:20.9 | 23.8 | 17.8 | 10.7 | Land and 7,800 light sprites |
| SF5 1:50.6 | 17.6 | 15.7 | 3.8 | Board strokes |
| SF4 2:05.3 | 22.1 | 17.9 | 7.5 | 600 puff instances, 2,800 blocks with roof forms, street trees, rain veils |
| **Mean** | | **17.7** | | |

### 9.2 The moving test (`scripts/moving_test.py`; output in `frames/move/`)

2.0 s of C1 at 10 fps (0:03.0-0:04.9, 20 frames) through SF1's camera move with the real materials: the underside and the stage built once for the shot from a fixed anchor, the camera, the hero line and the rising words updated per frame. `move_c1_10fps.mp4` and `strip.png`.

- **Swimming surfaces: none.** The geometry is static in the world and its pattern stored per vertex; the underside's pattern holds its place frame to frame (the strip of every second frame), and its seed-to-seed difference is nil (mean 0.0001, p95 0.001 of luminance): an emission-only surface has no sampling noise. The frame-to-frame change over the underside band is smooth (steps 0.015-0.027, largest change between steps 0.006).
- **Glyph and mote flicker.** A moving element samples a fresh noise pattern every frame, so the difference between seeds 0 and 1 of the same frame is the flicker it will show. On the small words and motes at 0:04.5 (contrast 0.019): 16 spp + OIDN 40 % of their contrast (p95 0.044); 16 spp without OIDN the same (39 %); **32 spp without OIDN 23 % (p95 0.024)**; 64 spp 13 % (p95 0.016). The hero line flickers 1.2 % of its contrast (edge antialiasing only). Against a 64 spp reference (p99.9 of the whole frame): 16 spp + OIDN 0.039, 16 spp alone 0.048, 32 spp alone 0.028: OIDN smooths the still slightly but not the flicker.
- **Cost.** At 0:04.5 (SF1's scene): 16 spp + OIDN 16.0 s, 16 spp alone 8.3 s, 32 spp alone 16.1 s, 64 spp alone 32 s. The stills re-rendered from their .blend files at 32 spp without OIDN (`frames/shot_settings_times.json`, warm): SF1 19.4, SF6 15.1, SF7 12.3, SF2 38.1, SF3 20.2, SF5 14.0, SF4 20.4 s; at 16 spp without OIDN (`frames/move/nodn16_times.json`): SF2 17.4, SF4 10.4 s, and the image differs from the 16 spp + OIDN frame by p99.9 0.009 (SF2) and 0.029 (SF4), not visible side by side. Per-frame cost in the sequence (camera, hero and words updated, their objects re-synced): median 21.1 s against the still's 17.3 s warm, **+22 %**.
- **Thin threads.** SF4's rain veils (about 16 px wide, striated) at 16 spp + OIDN differ between seeds by 10 % of their contrast (p95 0.007): no crawl. A 2 px thread would crawl; the plan's thread minimum stays 2 px but the rain is drawn as veils of several striations, never single 2 px lines.
- **Render settings the shots must use**: Cycles, denoiser off, 16 spp (32 spp in the two rising-word stretches, 0:01.7-0:09.5 and 2:19.3-2:25.4, 465 frames, and in any shot whose review sees small text twinkle), seed 0 (not animated), Blackman-Harris 1.5 px, Persistent Data on, every heightfield built once per shot from a fixed anchor with its pattern per vertex, rain as veils of several striations (never single 2 px lines).

### 9.3 Projection for the film (4,362 frames)

| Basis | Per frame | Total |
|---|---|---|
| As the frames were rendered: 16 spp + OIDN, stills' warm mean | 17.7 s | 21.4 h |
| Same, + 22 % per-frame re-sync (measured) | 21.6 s | 26.2 h |
| Same, the worst still (SF2, 25.7 s) everywhere + 22 % | 31.4 s | 38.0 h (over) |
| **The shot settings: denoiser off, 16 spp** (measured SF2 17.4, SF4 10.4; the others their warm time less the 7.5 s OIDN costs), mean | 10.1 s | 12.2 h |
| Shot settings + 22 % re-sync, + 465 frames at 32 spp (+9.6 s each) | 12.3 s + | 16.1 h |
| Shot settings, the worst still (SF2) everywhere + 22 % | 21.2 s | 25.7 h |
| Budget (§5.0 rule 8) | 25 s | 30.3 h |

At the frames' own settings SF2 is over the 25 s budget (25.7 s warm, 34.1 s cold); at the shot settings every frame is under it, with a 47 % margin on the mean. Motion blur on the moving layers is still not in these figures (rule 5.0.6 keeps the rain's smear drawn), and needs the stage-5 test shot. SF2's further levers: thin the 20,000 light sprites beyond 60 km (2.6 → 3.5 px spacing); ending the land at 150 km and transparent bounces 12 → 6 did not change its time (tried: 25.5 → 25.7 s).

## 10. What the asset stage must build (and may take as is)

**Take as is.** `look_library.blend`: the node groups `SF_Haze` and `SF_Cloud`; the materials prefixed `LK_` with their approved values: `LK_deck_underside` (Revision 8.3; reads the per-vertex `th` and `belly` that `sfstage.underside2` writes; `LK_deck_underside_v1` kept for reference only), `LK_deck_top_near`, `LK_deck_glow_shell`, `LK_deck_face`, `LK_film_puff`, `LK_night_land`, `LK_water_underdeck_slit`, the city (under the deck and in open dusk), grounds, trees, lights (electric, honey, rain bead, landing glow, town glow), words and text, ink, ink honey, arc, the night river, the quay line, the stone in dusk shade and the room wall; 8 puff prototypes; the palette. Scripts: `sflib.py` (now with `cloud_thickness`, `soft_cells`, `fbm`, `shaped_text_obj`, `mat_prelit`), `sfstage.py`, `sfcloud.py`, `sfchar.py` (with `declutter`), `sfregion.py`, `measure.py`, `moving_test.py`.

**Build** (shot plan §5.1, with these looks):
1. `token_deck.blend`: the underside (`underside2` + `mat_underside3`); the near deck top and the glow shell (`deck_top_near`, `glow_shell`); the gaps as wispy thinning edges; **the face and the cliff base** (`face_wall`, `mat_face`); the break's walls and the valley's puffs from SF4's clumped puffs; the swell as the puff field rising.
2. `words_gn.blend`: real glyphs from em 8 px, motes below, `declutter` rules (no overlaps, no repeats in a frame); the strip's snippets through HarfBuzz.
3. `tokens_gn.blend`: rain as striated veils with smeared drops and a landing glow; curtain cards beyond 2.5 km.
4. `planet.blend`: `sfregion`'s land, coast, rivers, settlements, roads and honey at region scale; the night palette until 1:21.0 (layout's `alt_k` fix, v1 doubt 5).
5. `city.blend`: the v2 blocks (rhythm, piers, string courses, cornices, balconies, roof forms), the landmark towers once layout has placed them, street and park trees.
6. `her_block.blend` (new, from SF7): the stone face with rounded surrounds and reveals, sills, the floor below, the rooms (`mat_prelit`), and proper figures (the puppets here are placeholders).
7. `room2017.blend`: as v1 (SF5).
8. First test shot (rule 5.0.8): C3's wall at 0:24-0:27, now with SF6's look, at 32 spp without the denoiser, measuring motion blur and per-frame cost.

## 11. Remaining doubts

1. **My cold reads are not the test.** v1 showed that I under-read misreads. Every frame here needs a fresh cold reviewer, SF2, SF3 and SF4 first.
2. **SF2's gaps** are dark over the uninhabited hills and can still read as dark lakes or pools at 480 px; the lower right, where the cloud thins toward the break's rim at the frame foot, reads as mist. If the cold read says "lake", give the gap floors the glow's warm light near their rims (the plan's "rims lit by the glow") rather than more lights.
3. **SF3's city** is built on the world's rectangular block grid with the meadows in its middle: the ragged edge and the old town's lead soften it, but the lit area keeps straight sides with the park as a notch. A stronger fix is in the world (an irregular city edge), not in the look.
4. **SF4's puffs** can still read as cotton balls at phone width: they are separate, crisp, rounded objects. The next step is merging neighbours into shared bases (one mesh per clump) rather than more variation.
5. **SF6's flat band above the strip** shows faint vertical shading streaks; the face is held flat there so the strip lies on it. The asset stage should give that band its own soft-cell pattern at a lower amplitude instead of flattening the heads.
6. **The skyline's landmark towers** are a proposal: they change the world, and layout must check them against every camera path and the plan's counts.
7. **SF2 is over the 25 s budget at the frames' own settings** (25.7 s warm with OIDN); at the shot settings (denoiser off) it is 17.4 s. The projection still lacks motion blur.
8. **People and props** in SF7 are placeholders; the window text's 9:1 depends on the room staying at 0.06 behind it, so any figure or lamp behind a text keeps its luminance under 0.12.
