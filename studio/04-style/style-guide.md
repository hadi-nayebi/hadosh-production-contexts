# Quadrillion: style guide (stage 3, style frames)

Dec 28, 2026. The art director's lock on the film's look. Five style frames are real Blender scenes. Each is rendered in Cycles at 1920x1080 from the film's own camera (`scripts/boards/campath.cam_at(t)`, with the boards' 36 mm sensor across 1920 px) and built by the scripts in `04-style/scripts/`. Each one is reproducible: run `MESA_SHADER_CACHE_DISABLE=true python3.13 sfN_*.py`.

The five frames were built by the render rules in shot plan section 5.0: no volumetrics, the deck as a displaced surface shell, a pre-lit (emission-only) stage, cards and sprites for far things, Cycles CPU at 16 spp with OIDN, and every value seeded or taken from the world functions. So the frames promise nothing that the render can't deliver.

Contact sheet: `style-frames-sheet.jpg`. Frames: `frames/sfN_*.png`, with 480x270 and 390 px copies beside each. Glyph masks: `frames/masks/`. Measures and timings: `frames/sfN_*.json`. Scene files: `sf1_0003.blend` (29.6 MB), `sf2_0112.blend` (58.8 MB), `sf3_0120.blend` (41.2 MB), `sf4_0205.blend` (20.1 MB), `sf5_0150.blend` (0.2 MB). There are no `.blend1` backups. Each file was re-opened and re-rendered, and matched its frame (mean absolute difference 0.7-2.0 of 255 at 480x270). The shared look is `look_library.blend`, described in section 10.

## 1. The five frames and what each locks

| # | Film time, camera | Locks |
|---|---|---|
| SF1 | 0:03.0, C1, 38 m, 35 mm, pitch +1.2 | The underside as a lit cloud base. The afterglow slit under the deck's far edge, in the river's valley. The soft skyline. The river as water, lined with trees. The hero line's treatment. Far rising words by their em. |
| SF2 | 1:12.5, C8, 3.3 km, 20.5 mm, pitch -20.8 | Cloud from above, as cumulus heads: lit caps, cool shadows, honey creases, backlit rims. The hill openings as gaps onto lit hamlets. The deck's far edge and coast as cloud thinning out. The night land beyond the deck. The dusk sky from 3 km. |
| SF3 | 1:20.5, C10, 4.3 km, 18.8 mm, pitch -38.7 | "Cognitive revolution": the land stays at night, the white-blue lights stay lit, and honey points grow among them. The region map's relief, rivers and coast. The light-sprite treatment. |
| SF4 | 2:05.3, C13, 900 m, 24 mm, pitch +1.15 | Act 4's layer as many small clouds: rounded lit crowns, soft bases, ragged and open. The first rain as honey threads with beads. The city at open dusk. The large dusk sky and a horizon that dissolves into it. |
| SF5 | 1:50.6, C11, 5.5 m from the board, 65 mm | The 2017 room's board: the enamel whiteboard in its frame and tray, marker handwriting at em 0.11 m, the honey grammar (arcs #B9772A, the words they left and "cup" in #6A481B), the ghosting, the two stacks and the motif. |

**Why these five.** Each brief-required frame carries the largest misread risk in its act:

- 0:03 is the opening image and the hero line on the underside (mud or smog, and the 4.5:1 ring).
- 1:12.5 is the deck top (sand, pebbles, leopard print, pools).
- 1:20.5 is the cognitive test (fog, dawn, the lights going out).
- 2:05.3 is Act 4's layer (saucer, tray, mushroom caps, jellyfish).

The fifth is the 2017 board rather than a window interior. The board is the interior surface the film holds longest (1:37-1:52). It carries the only must-read handwriting and the honey-on-white contrast, and its arcs are the film's picture of "attention".

## 2. Rendering decisions (for every stage after this one)

| Decision | Value | Reason |
|---|---|---|
| Engine | Cycles CPU, 16 spp, OIDN with albedo and normal passes, Blackman-Harris 1.5 px, seed 0 (not animated) | The plan's measured route (Eevee is 68 s a frame here). A fixed seed keeps the denoiser stable from frame to frame. |
| Stage lighting | **Emission only (0 diffuse or glossy bounces).** Every surface is pre-lit in its shader from its normal and position: a sky dome from above, honey from the deck above, the afterglow from the west, a height falloff for street-level shade, then haze. | This is the bake's equivalent, with no texture bake to manage for procedural assets. It has no noise, and its cost is camera rays plus transparency. Shadows are replaced by the occlusion falloff and haze, which suits the overcast, sun-below-horizon light of every scene. The asset stage may keep these shaders as they are; a bake is no longer needed. |
| View transform | **Standard**, look None, exposure 0 | Hex in = hex out, so the palette and every contrast figure in the plan hold on the render. AgX and Filmic would shift the honey and lower text contrast. |
| Haze (the mist pass) | Computed in the shader from the Camera Data view distance (`SF_Haze`: Beer-Lambert toward a haze colour, with a cap and an optional start distance). | No volumes (rule 5.0.1). Working at the surface, it stays correct behind transparent cloud edges, where a compositor mist pass would not. |
| Earth curvature | Far geometry drops d²/2R | The horizon from 3-4 km sits at its true dip. |
| Text | Real glyph geometry (Blender text objects), emissive, never graded. **The size is set with `sflib.em_factor`.** | Blender scales a font so that its head-table yMax-yMin spans the size. Lora's cap height came out at 0.488 of the size, not 0.70, so an uncorrected 87 px em was really 61 px. The correction is `size = em x (yMax - yMin)/unitsPerEm`: 1.433 for Lora, 1.334 for Nothing You Could Do. After the correction, the em measured on the renders from the glyph masks is 86.7 px for the hero line (computed 87.1) and 72.7 px for the board (computed 69.8, plus the stroke weight). **Every later stage must use `em_factor`.** |

## 3. Palette (hex, relative luminance)

One meaning per colour (shot plan 2.2). The stage sits at about 0.4 of the source saturation. Characters are never graded.

| Role | Hex | L | Note |
|---|---|---|---|
| Hero and window text | `#FCF3E0` cream light | 0.902 | Every word set against the underside |
| Rising words, human text | `#F3E6C8` cream | 0.798 | |
| Tokens, the cloud's light | `#E8A94A` honey | 0.460 | Honey points, threads, beads, the puffs' bellies |
| Token centre, glints | `#FFF4E0` warm white | | The brightest pixel only while a token or glint runs |
| Electricity | `#CFE0F2` electric | | Lights from altitude; current |
| Board words with arcs, "cup" | `#6A481B` ink honey | 0.070 | 6.8:1 on the board (measured) |
| Attention arcs | `#B9772A` arc | | 3.2:1 (a graphic object) |
| Ink | `#3A2E26` | 0.028 | |
| Underside, cell cores | `#5A3A14` | 0.053 | |
| Underside, seams (thin cloud) | `#8A5A14` | 0.128 | Plan's #8A5A14 "or darker" ceiling |
| Underside, glow | `#A46F20` | | Only as 0.22 x thin² |
| Underside, far (mist cap) | `#6E5560` | 0.107 | |
| Underside, lit far edge | `#D9A07C` | 0.413 | Only under 2.5 deg of elevation |
| Cloud top, lit cap | `#F4CFA6` | | |
| Cloud top, shadow | `#867494` | | Cool, never brown: the anti-sand cue |
| Cloud top, crease glow | `#D8954A` | | |
| Cloud rim | `#FFE2B8` | | |
| Puff shadow | `#BE968A` | | |
| Puff belly glow | `#F0AA4E` | | |
| Afterglow | `#E9C3A2` | | |
| Sky low / mid / top | `#B5AAC0` / `#958FB3` / `#6F6B92` | | |
| Air under the deck | `#6F6274` | | Distant land reads as a silhouette against the slit |
| Open dusk air over land | `#8E7E90` | | |
| Far horizon haze | `#C9A99E` | | |
| Night land / sea / haze | `#3D3833` / `#1F2433` / `#2E3242` | | |
| Stage (from world.P) | stone `#9C958D`, brick `#7E5749`, plaster `#A89C84` `#A08A66` `#8C9581`, street `#4E4B4E`, meadow `#5F6A5E`, river `#3F4560`, trees `#4E5A48` | | |
| Room | board `#F2F0EA` (warmed to `#F5ECDD` toward the lamp), frame `#8E8C88`, wall `#A59A8C`, floor `#6B5B4E`, table `#6A5444` | | |

The palette is also stored as `PALETTE.json` inside `look_library.blend`, and as `sflib.PAL`.

## 4. The cloud (no volumes anywhere)

The approach is one shader group, `SF_Cloud`, with three geometry types.

**`SF_Cloud`** works as follows:

- One key direction, with wrap-around diffuse (soft terminator).
- Shadow and lit colours.
- A rim term, (1-|N.I|)² x backlight, for the silver-gold lining where a lobe's edge is backlit. Every outdoor camera faces west, into the afterglow, so the rims are always backlit.
- A honey glow from within, masked.
- A soft silhouette alpha from the facing ratio.

### The underside, seen from below (SF1)

**Geometry.** A camera-adaptive polar heightfield at 600 m (`sfstage.underside`). It has lobes 70-150 m wide (110 m world grid, hanging 12-32 m) on soft billows (420 m grid), joined smoothly (a p-norm, so the creases are rounded), clustered by a 300-900 m field, and flattened with distance.

**Shading.** The shading is cells, not slopes. Two Voronoi scales (520 m and 150 m, distance to edge) and a slow noise give thick cell cores (#5A3A14) and thin seams where the honey light leaks through (#8A5A14, plus glow). Perspective stretches the cells into soft horizontal bands. The pouches are lit gently from below, and everything hazes toward #6E5560. The underside warms to rose-amber over the last 13 km before its far edge, where the afterglow lights it from beneath. That is the sunset under-lighting cue, and it sits below 2.5 deg of elevation, under every must-read text.

**Tried and rejected, as evidence for the reviewers.**

| Variant | Read |
|---|---|
| Lobes lit from the west with backlit rims | Hammered copper, then dunes or a choppy sea (renders 1-3) |
| Flat colour with low relief | A muddy ceiling (test a/b) |
| Bright thin seams | Pool caustics or a leopard print (test d/e) |
| The final soft cells (test f) | An overcast sunset deck |

**Measured.**

- Underside luminance over the frame's top half: median 0.109, 95th percentile 0.129.
- Hero line ring (2-6 px, 95th percentile): 0.1256, so 5.42:1 on the render and 5.55:1 on the encoded 720p path.
- The ring is no darker than the underside 2-7 em away (near/far 1.02), so there is no patch.

**The hill gaps from below.** At 4-6 deg up, the far wall of a gap is shaded cloud, so the gaps are drawn as soft thin patches (flattened lobes, a cooler shade), never bright holes. A bright gap would sit 50 px under "me?" and would break the ring.

### The deck top, seen from above (SF2)

**Geometry.** A heightfield of cumulus heads on world grids of 2,000, 650 and 200 m, summed so that heads stand on heads; the small scale fades with distance (`sfcloud.deck_top`).

**Shading.**

- The key light is the afterglow from the west at 8 deg, wrap 0.55.
- Caps are lifted by their height among the small heads. Shadows are cool lavender (#867494). Honey glows only in the narrow creases between heads (`hrel` < 0.38), never on a whole slope: on whole slopes it read as sand.
- Over the city and the coast towns, a pale-blue and honey light pattern shows through the creases (the towns beneath).

**The openings.** The cloud sinks 650 m over the last 900 m outside an opening, its heads intact, then drops to the base and opens. This is "the wall falling away in two soft strokes". With full-thickness walls, the far wall filled the opening from 18-25 deg down, and the openings read as craters (test a-b). With heads flattened on the slope, they read as dune sinkholes (test c-d). The ground below is the night land, with hamlets on a 1.2 km grid in cream and electric points and the hill village.

**The far edge and the coast.** The heads sink and thin over 4 km, so there is no cut line.

**Measured luminance on the deck:** 5th percentile 0.21, median 0.39, 95th percentile 0.59.

### Act 4's puffs (SF4)

**Geometry.** Eight puff prototypes (`sfcloud.puff_proto`). Each has a body ring of 7 lobes, a crown of 4 smaller lobes set off-centre, and an underside that is rounded and tucked in (z x 0.7 below each lobe's centre), so it is never a flat-bottomed half-dome or a cap on a stem. They are instanced as linked meshes on the plan's 110 m world grid inside the film's ragged outline (`timeline._film_shape`, `film_puffs`' 900 m edge dropout). Sizes are clustered by a slow field, and 35 % of cells get a smaller companion, so the layer is never a lattice.

**Material** (`mat_puff`). The silhouette is very soft (alpha rises over 75 % of the facing ratio, broken by noise). The base dissolves over the lower 30 %. The belly glows honey from within (#F0AA4E). Bun-like puffs with dark bellies read as bread rolls or mushroom caps (test a-b); the soft crowned puffs read as many small clouds.

## 5. The stage

### The city (`sfstage.city_mesh`, `mat_stage`)

**Soft edges.** Every building is a block with chamfered vertical corners and a chamfered roof edge, 1.2 m (24 vertices), so the edges catch light softly. There are no outlines. A cornice line catches the light under every roof.

**Windows.**

- They are a procedural pattern by facade coordinates. Floor height and pitch depend on the building type (old 2.9/2.4 m, mid 3.2/3.0 m, new 3.3/3.2 m), with no windows on the ground floor.
- They are lit in clusters at 45 %, by a building, floor-pair and column-triple hash, with a finer hash so clusters are ragged.
- Lit windows are warm grey-gold, at most luminance 0.21: dimmer than any character.
- Dark windows are only one step below the facade, so a facade never reads as a grid of holes.
- Beyond 1.2-2.2 km (2.6-5.2 km from the air), the windows dissolve into the facade's average tone. There are no individual windows far off, so the city is never a sea of windows.

**Tone and light.**

- Every building has its own tone (+-9 %), and roofs vary more (0.72-1.14).
- Light: sky 0.34-0.42, plus a roof term, plus honey from the deck above (0.30 under the deck, 0.06 in open dusk), plus the afterglow on west faces, times the street-level falloff (0.70-1.0 up the facade).

**Haze.** The air under the deck is #6F6274: the far city and hills go dark, and stand as silhouettes against the bright slit. Open dusk air is #8E7E90, plus a far haze toward #C9A99E from 9 km, so the horizon dissolves into the sky.

### The rest of the stage

- **River.** Water with no ray tracing: it reflects the shaded air near and the afterglow far, by view distance and Schlick angle, broken by ripples stretched across the line of sight. Trees line both banks (soft crowns of two lobes every 8.4-12.6 m). This is what made it read as a river, not a road.
- **Hills.** The western hills (world.draw_hills' two ridges) are cut by the river's valley, so the afterglow slit shows through the valley and the river leads the eye into it. This is SF1's composition.
- **Open land from the air.** A Voronoi patchwork of fields (+-8 %, muted sage, ochre and brown).
- **The city's edge.** It thins out into suburbs (`sfstage.suburbs`), so it is not a straight-edged slab.

## 6. Characters and text

- **Must-read text.** Light cream #FCF3E0 on the underside. There is no clear zone, darkening, halo, shadow or glyph copy: nothing is shaped round any text. Contrast comes from the underside's own tone ceiling (seams at #8A5A14).
  - Hero line at 0:03: em 86.7 px measured on the mask; title-safe; ring 5.42:1 on the render and 5.55:1 encoded; no patch (near/far 1.02).
- **Board handwriting.** Nothing You Could Do at em 0.11 m: 69.8 px at 5.465 m, 72.7 px measured, including a 1.1 px stroke offset, because the face's hairline strokes are thinner than marker.
  - The words the arcs left, and "cup", in #6A481B: 6.83:1 against the ring's darkest 5 % (6.97:1 encoded); "cup" alone 6.9:1.
  - Ink #3A2E26 strokes at the plan's pixel widths: boxes 4 px (6.3 mm), callout 5 px, arcs 6-17 px.
  - The ghosting is 64 smears at 70 % alpha, 6-10 % below the board, laid under the drawing. It is never over the drawing (the eraser scratches of V7, item 7).
- **Rising words by their em** (`sfchar.rising_words`, world.draw_rising_words' lanes, heights and fades).
  - Decision: **real Lora glyphs from em 8 px up**, cross-faded to soft motes over 7-9 px; the word-shaped blocks are retired.
  - Reason: in Cycles a real short word at 8-20 px renders cleanly and reads as a small word. The blocks read as boats or ships (render 1: "ships on a muddy sea").
  - Motes are faint (strength 0.16), or they read as stars or snow.
  - 33 real words and 307 motes at 0:03, and none inside the hero box plus one em.
- **Lights from altitude** (`sfchar.sprites`, `mat_sprite`). Camera-facing soft sprites (a core disc and a Gaussian halo), sized in pixels.
  - **Each sprite is pulled toward the lens by three of its own sizes.** Half-buried in the ground, they read as half-domes.
  - Electric cores are about 1.5-3 px with a halo of 0.22. Honey cores are 1-2.5 px with a halo of 0.38, set *beside* the white lights, so neither covers the other.
- **Rain** (SF4). Honey threads at 22 % strength, 2 px minimum, at least 10 px apart at the base line. Beads have a honey core with a warm-white centre and follow `world.fall_profile`. Threads appear only under the ragged layer itself (0.36 of the roofs at 2:05.3).

## 7. Depth cues, per frame

The plan requires at least four per shot.

| Frame | Cues |
|---|---|
| SF1 | Occlusion (buildings, trees, hills over the slit); relative scale (lobes, cells, blocks receding); aerial haze to the dark mauve; perspective cell compression; light falloff toward the horizon glow; the river's converging banks |
| SF2 | Head scale by distance (three grids fading); haze to the horizon; earth curvature; parallax depth through the openings (the ground 1.4 km below); cast-like shading of the cool shadows |
| SF3 | Light size and density by distance; night haze at the top; relief shading; the coast's curve |
| SF4 | Puff size by distance and occlusion of the city below; threads converging; the field patchwork receding; two-stage haze; the city's window fade |
| SF5 | The board's plane receding (pitch -3); the north wall's angle and darker value; the lamp's falloff across the board (warm south-east, cooler north); DOF at f/5.6 focused at 5.47 m |

## 8. Style-frame items, resolved with evidence

Items 1-18 come from the shot plan's lists (revisions 8, 8.1 and 8.2). The additions come from review-story-v7 section 6 and review-rules-v7. "Evidence" names the frame and the test. The cold-viewer tests ("what is this?") were run by me, the art director, at full size, at 480x270 and at 390 px wide; the fresh reviewers still have to run them.

| Item | Status | Evidence and decision |
|---|---|---|
| 1. Underside as a lit cloud base, never smog, mud or sea | **Resolved** | SF1: soft cells, honey seams, rose-amber under-lighting toward the slit. Rejected variants listed in section 4. Ring 5.42:1, no patch. At 390 px it still reads as a cloudy sunset sky over a city. |
| 2. The wall's face as a cloud bank, never a curtain | **Approach set, not framed** | The face uses `SF_Cloud` on a vertical heads field: the deck-top heads turned onto the face, honey glowing from within at the base (the plan's FACE_STOPS gradient), lavender toward the top, backlit rims along the top billows. This is the asset stage's first test shot (section 11). |
| 3. Line 19's rings as speech arcs | Not framed | Draw as three soft cream arcs of about 100 deg each, never nested quarter circles. Asset stage. |
| 4. Flat fills get form | **Resolved where framed** | Deck top (SF2), film (SF4), reading table grain and planks (SF5), ground fields and noise (SF4), the promenade kerb (SF1). |
| 5. Cliff base as cloud; sky a smooth gradient | Sky **resolved**; base not framed | Every sky is an EASE ramp by elevation, and Cycles dithering is on: there are no bands (SF2, SF4). The cliff base is to be the underside's lobes and cells carried to the cliff edge, never a ruled line. |
| 6. Region deck top as weather over lit land; town halos never bubbles | **Resolved** | SF2 (lit pattern through the creases, lights through the openings); SF3 (halos are Gaussian, sprites pulled toward the lens, so there are no half-domes). |
| 7. The thin film from below as lit cloud | **Approach set** | Use the SF4 puff and belly material from below: honey bellies, soft bases. |
| 8. The facade column dark and soft; board secondary life | Partly | The board look is SF5. Secondary life (lamp flicker, dust) is owed by the shot team. |
| 9 and 16. The valley's puffs as cloud, never bubbles | **Approach set** | SF4's puffs (soft crowns, alpha silhouettes, honey bellies) are the valley wall's building block. Bubble risk is low because no puff has a hard outline. Not framed at 1:21.5. |
| 10 and 14. Deck top from above as cumulus; openings as gaps, never pools | **Resolved** | SF2. At 480 px the openings can still read as broad craters (doubt 2). |
| 11 and 17, plus review section 6.5. Act 4's layer: lots of little clouds, rounded lit tops, soft bases, never a tray, mushrooms or jellyfish | **Resolved** | SF4. Crowned, soft, ragged and open, with companions breaking the lattice. Bun shapes rejected (test a-b). |
| 12 and 13. "Cognitive": land at night, white lights on, honey growing among them | **Resolved** | SF3. Land median luminance 0.032 (dark); electric lights at full strength; honey at strength 0.51, beside the white. **The plan's `alt_k` palette key lifts the land to #77707F by 1:20.5 (the reviewers' "grey wash"). It must stay at the night palette until the city handover (1:21.0-1:22.8). This is a layout fix.** |
| 15. Funnel walls and break rim as cloud lobes | Not framed | At 1:12.5 the break's west rim sits at the frame's foot; it takes the opening treatment (heads intact on the sinking slope). |
| 18, carried: a few real words near the camera in every rising stretch | **Resolved at 0:03** | Real words from em 8 px; at 0:03, "translate this", "hola", "bus times" and others at about 9-15 px. |
| Review section 6.6: the rising face's top as a soft cloud top, never a bright line | Not framed (2:05.4+) | The face rises out of the puffs: the swell lifts the puff field's own heads (the same instances, z scaled), never a pane in front. |
| Review section 6.7: the eraser | Not framed | Wave marks under the pad, by depth order as in SF5's ghosting; the streak as true motion blur on the pad (Cycles 180 deg), not stacked shapes. |
| V7-05: the swell's top as a white line | Not framed | Same as section 6.6. |
| V7-07 / V7-08 / V7-09 / V7-11 | 07 and 11 (blocks) resolved; 08 resolved by SF3 plus the `alt_k` note; 09 not framed | |

**Misread check** (fog, sand, pebbles, saucer, tray, mushroom caps, bubbles, mesh), checked at full size, 480 px and 390 px:

- SF1: no fog (the deck has cells and a lit edge); no sand (after the cell shader); no mesh.
- SF2: no sand (cool shadows, crowned heads); no pebbles (heads are 200-2,000 m, merged); no pools (the openings show lit ground and cloud walls). A weak crater read remains at 480 px.
- SF3: no fog, no dawn, no lights out; no bubbles (no half-domes).
- SF4: no tray or saucer (no closed outline; a ragged edge breaking into puffs); a weak cotton-ball read; no mushrooms (tucked, glowing bellies). The city at the frame's foot reads as a grid of roofs from 900 m (doubt 3).
- SF5: none.

## 9. Render times and the projection

Times are for 4 CPU cores, 1920x1080, 16 spp plus OIDN. Cold covers scene sync, BVH and render. Warm is the second render with Persistent Data: the per-frame cost once the static stage is built.

| Frame | Cold (s) | Warm (s) | Build, once per shot (s) | Main cost |
|---|---|---|---|---|
| SF1 0:03 | 24.9 | 18.7 | 6.5 | 420k-vertex underside, 1,961 blocks, alpha words and motes |
| SF2 1:12.5 | 24.5 | 19.7 | 14.9 | 780k-vertex deck top, 230 km night terrain, 3,244 light sprites |
| SF3 1:20.5 | 19.7 | 14.2 | 31.5 (relief polygons) | 18,800 alpha sprites |
| SF4 2:05.3 | 21.9 | 18.0 | 5.9 | 869 puff instances (soft alpha layers), 2,841 blocks |
| SF5 1:50.6 | 17.6 | 15.7 | 3.8 | Board strokes (light) |
| **Mean** | **21.7** | **17.3** | | |

**No frame is over 25 s.**

Projection for the full film, 4,362 frames:

| Basis | Total |
|---|---|
| Warm mean (17.3 s) | 20.9 h |
| Worst warm frame (19.7 s) everywhere | 23.9 h |
| Cold mean (21.7 s), if Persistent Data saved nothing | 26.3 h |
| Budget, 25 s a frame | 30.3 h |

Margin over the warm mean is 31 %. Two things are not in these stills:

- **Motion blur.** It is used on the moving layers only. Rain beads keep their drawn-in smear, per rule 5.0.6.
- **Per-frame re-sync** of animated instances (words, puffs, rain).

Allow +15-25 % for both. The film then lands at about 24-26 h on the warm basis, still inside budget, with room for one partial re-render rather than a full one.

**What costs, and the levers if a shot runs over.** Transparency depth is the main cost: overlapping alpha puffs, sprites and motes. In order:

1. Shrink sprite quads to 2.2x the core (the halo is mostly empty quad).
2. Merge distant sprites into one emission texture on the ground (lights from altitude are on the ground).
3. Lower `transparent_max_bounces` from 12 to 8 where puffs do not stack.
4. Cull puffs beyond 7 km, as the boards do.

Meshes are not a cost at these sizes.

## 10. What the asset stage must build (and may take as is)

**Take as is.**

- `look_library.blend` holds:
  - the node groups `SF_Haze` and `SF_Cloud`;
  - 17 materials prefixed `LK_`, with their approved values: underside, deck top, puff, city (under-deck and open-dusk), ground (2), water, trees, electric, honey and bead sprites, word, text, ink, ink honey, arc;
  - 8 puff prototypes;
  - the palette.
- `04-style/scripts/`: `sflib.py` (scene, camera, node builder, haze and cloud groups, meshes, text with `em_factor`, strokes, render and save), `sfstage.py` (city, terrain, hills with the valley, river, trees, underside, suburbs), `sfcloud.py` (deck top, openings, puffs), `sfchar.py` (rising words, sprites), and `measure.py` (ring with glyph masks; em from the mask; encoded path; patch check; small views).

**Build** (the shot plan's 5.1 assets, with these looks):

1. `token_deck.blend`:
   - the underside (heightfield plus the cell shader);
   - the top (heads plus creases plus the light pattern);
   - the openings (sinking slope plus base drop);
   - **the cliff face** (vertical heads field, `SF_Cloud`, FACE_STOPS gradient, backlit billows), and the cliff base as underside lobes carried to the edge;
   - the break's walls as heads on the slope;
   - the swell as the puff field rising (Act 4).
2. `words_gn.blend`: real glyphs from em 8 px, motes below; text sizes always through `em_factor`.
3. `tokens_gn.blend`: threads and beads as in SF4; curtain cards beyond 2.5 km (striated alpha at 0.35 at most).
4. `planet.blend`: the SF3 treatment (relief softened by averaging, rivers, coastline thread, sprites pulled to the lens), and a night `alt_k` until 1:21.0.
5. `city.blend`: soft blocks, procedural windows, suburbs. **Add roofscape detail for the aerial shots** (roof structures, courtyard trees, height variation within blocks). From 900 m the roofs still read as a grid (doubt 3).
6. `room2017.blend`: the SF5 room (pre-lit plaster, planked floor, enamel board, frame and tray, table and books) and a lamp pool for the desk shots.
7. First test shot (rule 5.0.8): C3's wall at 0:24-0:27. It is the one major look not framed here, and the heaviest (face plus strip plus city).

## 11. Remaining doubts

1. **The wall's face and the cliff base (items 2, 5, 18) are not framed.** They are the longest-held look in Act 1. The approach is set, but no render has proved it; it should be the asset stage's first look test, before any other shot.
2. **The SF2 openings can still read as broad craters at small size.** From 18-25 deg down, a physical opening in an 800 m deck shows mostly its far wall. The sinking-slope treatment shows the lit hamlets, but the bowl shape remains. If the cold viewer says "crater", the next step is to lower the deck top around the hill crest further (the deck thinner over the hills), rather than to paint the floor.
3. **The city from the air (SF4's foot) reads as a grid of roofs.** It is quiet, as the stage should be, but stylised. It needs the roofscape detail listed in section 10.5.
4. **SF4's puffs lean toward "cotton balls".** They read as small clouds, but uniformly lit. More scale contrast inside the field (a few larger heads where the seed was) would help. That is a growth-curve question for the shot team.
5. **The `alt_k` grey wash at 1:19-1:21** has to be fixed in layout, not in assets. SF3 shows the fixed look.
6. **The underside's horizon glow sits below 2.5 deg in C1 only.** In C15 ("river" at 2:20-2:25) the word is higher, but the camera rises to 253 m. Layout must check that the warm band never enters "river"'s ring as the horizon drops. The mist cap rule stands: 0.13 or less behind any text.
7. **Times are for stills.** Motion blur and per-frame instance sync are estimated (+15-25 %), not measured. The stage-5 test shot must measure them.
