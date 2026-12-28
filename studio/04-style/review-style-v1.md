# Quadrillion style frames v1: art review (fresh reviewer)

Dec 28, 2026. I did not make these frames. I first looked at all five at full size, at 480x270 and at 390 px, and wrote down what each showed before I read anything. Only then did I read the style guide, the shot plan (§1, §2, the style-frame lists in revisions 8, 8.1 and 8.2, and §7's "to test" list), the animatic v7 frames at the same times, the script and the voice timing, review-story-v7 §6, review-rules-v7 (V7-05 to V7-11), and the client gate.

**Verdict: FIX.** One frame (SF5) is ready. SF2 and SF4 still show the exact misreads that the stage was meant to remove. SF1 and SF3 carry their core idea, but each has look faults that a cold viewer names. Act 1's wall face and cliff base, the film's longest-held look, has no frame. The look can't lock without it.

| Frame | Score /10 | Verdict |
|---|---|---|
| SF1 0:03.0 underside, hero line | 5 | FIX |
| SF2 1:12.5 deck top from above | 3 | FIX (rebuild to plan) |
| SF3 1:20.5 "cognitive" | 5 | FIX |
| SF4 2:05.3 Act 4's puffs | 4 | FIX |
| SF5 1:50.6 the 2017 board | 8 | LOCK (small notes) |
| Missing: wall face + strip + cliff base (Act 1) | - | Add, required before the lock |
| Missing: a window-level facade with a room answer (Act 2) | - | Add (recommended) |

Scratch work, crops and measuring scripts are in `/tmp/rv/`. No other file was changed.

---

## 0. Cold read (written before reading any document)

- **SF1.** A dusk city seen from above a wide avenue. The avenue has a tree-lined median and runs to a vanishing point. The buildings are grey boxes with window grids, some windows lit amber. The sky is a flat orange-brown overcast slab sitting low over the city, like a lid, a ceiling or a smog layer, with a bright band at the horizon under it. Tiny white word chips are scattered at the top ("hola", "merci", "bus times", "2 cups"); many are 8-15 px and some are faded ghosts. At 480 and 390 px they are specks. A serif line, "hamburger near me?", sits in the sky. The avenue reads as a canal or a runway. The near-right building is a hard grey box: a sea of windows. **The "cloud" doesn't read as a cloud. It reads as a brown ceiling or smog, and at full size its banding reads as rippled sand seen from beneath.**
- **SF2.** Above a cloud deck or a snowfield. The texture is quilted and puffy, like a duvet, marshmallow, cotton or foam. Two dark holes in the middle have tiny lights at the bottom: **craters, sinkholes or a snow canyon.** Beyond is a flat grey plain with sparkles, and tiny black boxes stand on a hard horizon line. It reads as a sea with ships. There is no clear subject.
- **SF3.** A night map from above: a flat brown land plate with a hard coastline and a navy sea at the right. White and amber dots are scattered over it, some with large glow halos (bokeh or **bubbles**). A thin blue vertical line could be a river, a road or a wire. Near the bottom centre is a cluster of fine dots in a squared double-arch or horseshoe shape, split by the line. It reads as glitter, sand or a constellation, or a **stadium**, not a town. Most of the frame is empty brown.
- **SF4.** The upper half is empty lilac sky. Below is a flat grid city like a circuit board, a **tray** or a **mesh**, with a green rectangle and a road. Over it hover hundreds of small separate puffs: **popcorn, cotton balls**, sheep or cloud emoji. Thin golden vertical threads under them read as strings, bead curtains or rain. It is not one cloud.
- **SF5.** A whiteboard in a grey room. "She poured coffee into her cup" is handwritten inside a big ellipse. Orange arcs from the earlier words land on "cup", which is underlined. At the left is a column of small framed panels with mini arc diagrams (cut by the frame edge), and one larger orange arc group with dots. Faint grey smears look like erased marker. **It reads at once as a diagram of words paying attention to "cup".** It is warm and soft.

My read differs from the art director's own cold tests (style guide §8) on SF1 (sand, mud ceiling), SF2 (a strong crater read at full size, not only at 480 px) and SF4 (a strong cotton-ball and popcorn read, not a weak one).

---

## 1. Measured (my own script on the PNGs: `/tmp/rv/s/ring.py`, `/tmp/rv/s/em.py`)

**Em is measured from glyph height on the mask, using the font's own outline heights (fontTools):**
- Lora SemiBold: "h" is 755 units of 1,000.
- Nothing You Could Do: "h" is 756 units of 1,024; "e" is 474.

**Contrast is the WCAG ratio:**
- For cream text, the glyph core (mask eroded 2 px, median) against the ring's 95th percentile.
- For dark text on the board, the core against the ring's 5th percentile.
- The ring is 2-6 px out from the glyphs. The encoded path is 1080 → 720p x264 CRF 23 yuv420p → bicubic back to 1080.

| Item | Measure | Limit | Result |
|---|---|---|---|
| SF1 hero line em | "h" 66 px → 87.4 px; "g" 75 px → 86.5 px; x-height → 84.6 px | ≥ 63 px | Pass (style guide 86.7, agrees) |
| SF1 hero line title-safe | box x 531-1387, y 333-422 | inside 96-1824 x 54-1026 | Pass |
| SF1 hero ring contrast | core 0.902 vs ring p95 0.1256 → **5.42:1** (core p5: 5.37:1); encoded 5.53:1 | ≥ 4.5:1 | Pass (style guide 5.42, agrees) |
| SF1 patch / halo | ring area within 1 em: median 0.111, p95 0.128; 2-7 em out: median 0.109 | no patch | Pass: no darkened zone or halo shows |
| SF5 callout em | "h" 55 px → 74.5 px; "e" 35 px → 75.6 px (includes the 1.1 px stroke offset) | ≥ 63 px | Pass |
| SF5 board contrast | callout words 0.078 vs ring p5 0.823 → **6.83:1**; "cup" 6.83:1; encoded 7.2:1 | ≥ 4.5:1 | Pass |
| SF5 title-safe | callout text x 441-1466, y 478-558 | inside | Pass |
| Phone width (390 px) | hero line ≈ 17.7 px em, legible; board handwriting ≈ 15 px em, legible | readable | Pass |
| SF1 far rising words | em about 8-15 px | texture < 20 px (§2.3 rule 5) | Pass as texture; see SF1 notes 4-5 |

All the text measures pass. **The failures in this review are all look and read failures, not text measures.**

---

## 2. Per frame

### SF1, 0:03.0: "Three point two quadrillion tokens…" (line 2; hero line up)

**What it locks:**
- the underside as a lit cloud base;
- the afterglow slit;
- the soft skyline;
- the river with trees;
- the hero-line treatment;
- the far rising words.

**What works:**
- The composition: the river leads the eye into the slit through the valley.
- The hero line's treatment: real Lora, light cream, no halo, 5.4:1.
- The slit's warm band, and the hills as a silhouette against it.
- Real small words in place of the retired blocks: no ships or boats read.

**Misreads and faults:**
1. **The underside reads as rippled sand seen from beneath, or as a brown mud ceiling** (sand, mud, smog).
   - Perspective stretches the Voronoi cells into long horizontal bands with alternating dark troughs and lit crests (crop `/tmp/rv/c1_words.png`). That is exactly the pattern of wind ripples on dunes.
   - The hue is the other half of the problem. The cores at #5A3A14 to #6A472B (sampled #6a472b at 960,200) are a saturated mid-brown, the colour of mud.
   - Real dusk cloud bases are dark slate-mauve with warm light only at seams and rims.
   - At 390 px the whole top half is one brown slab: a lid, not weather.
2. **The near building is a sea of windows.** The near-right block fills about 25 % of the frame with about 100 identical windows.
   - Dark windows sample #645b55 (L ≈ 0.11) on a facade of #897f75 (L ≈ 0.21). That is nearly 2:1, not the guide's "one step below the facade".
   - There are no sills, bays, cornice relief or ground-floor band. The edges are straight and crisp.
   - It is the most structured, highest-detail area of the frame, and the stage, which competes with the subject (client: "the city reads as a skyline… not a sea of windows"; "background never competes").
3. **The far city has no skyline.** It is rows of slab blocks of almost equal height: no roofs, towers, chimneys or setbacks. It reads as a blockout or a housing estate, not a soft skyline.
4. **The river reads as a road or canal lane.**
   - It samples #474251, almost the street's value. The tree median makes the pair read as a dual carriageway.
   - No reflection of the slit is visible on the water. That reflection is the one cue that would say "water".
5. **Small faults in the rising words:**
   - Two ghost words overlap each other at about (170-215, 180), and a mote sits on "how far?".
   - Words are cut mid-glyph by the frame top. That is acceptable in motion, but in the still they read as stray labels.
   - None of the words read as rising *from the city*. All sit high under the deck, so the still says "labels in the sky" more than "words rising from every window".

**Narration:** it serves the line (one question rising into a flow from everywhere), as long as the underside reads as cloud.

**Soft and quiet:** the sky is soft but not quiet: brown, banded, busy. The city is sharp.

**Depth:** good. Occlusion, the haze to the slit, and the converging river all work.

**In motion:**
- The banded underside will slide as the crane rises and will read as a moving sand or water surface.
- The underside is a *camera-adaptive polar heightfield*. If its vertices follow the camera, silhouettes and shading will swim. It needs a 3-second moving test before the asset stage (the shimmer from the 16 spp + OIDN on 8-15 px glyphs and 1-2 px motes can be checked in the same test).

### SF2, 1:12.5: "…processing language at this scale." (line 23)

**What it locks:**
- the deck top as cumulus;
- the openings;
- the far edge and the coast;
- the night land beyond;
- the dusk sky from 3 km.

**Misreads:**
- **craters, sinkholes or a snow canyon** (the openings);
- **snow, cotton wool, a quilted duvet or marshmallow** (the deck);
- **a sea with ships** (the land beyond).

**Faults:**
1. **It does not match the locked plan or the animatic.**
   - §4 line 23 (revision 8) says that above the deck "the deck top is a translucent honey glow over the land (cover 0.35-0.5), the land's relief, rivers, roads, coast and towns' lights reading through it at 3:1 or more, billowed cloud only near the camera". It also asks for three soft gaps at mid-frame and the bay's shore with lit towns and dark water at the right.
   - The animatic at 1:12.5 shows exactly that: three gaps and the dark bay top-right.
   - SF2 is an opaque billowed deck to the far edge, with two gaps and no bay. The plan's own test 19 ("land with towns under a glow, a bay and its shore") cannot pass, because no land, towns or bay show.
2. **The openings are holes with sheer walls**: draped, wax-like walls with vertical honey streaks dropping to a dark floor (crop `/tmp/rv/c2_open.png`). This is the crater read the guide's doubt 2 predicts, and it is strong at full size too. Cloud gaps seen from above are cloud *thinning* (wisps, translucency, land showing through), not a sinking slope with walls.
3. **The heads read as quilting.** They are hemispherical bumps of even size tiled edge to edge, satin-lit in pink and lavender. Cumulus seen from above clumps into towers and streets with gaps and varied scale.
4. **The land beyond reads as a sea.**
   - It is a flat mauve plain with no relief, and its light dots read as boats.
   - Tiny black box silhouettes stand on a hard, ruled horizon line (x ≈ 390, 730-790, 1120, 1300-1360, 1800). Nothing that small can stand on a 200 km horizon from 3 km up, so they read as ships or as render errors.
5. **The honey identity is gone.** From below (SF1) the deck is honey-brown; from above it is pink-white. The honey light from within (the creases, the town pattern through them) is not visible at this distance. A viewer can't tell this is the same token cloud.
6. **Figure-ground fails.** At "at this scale" the subject is every inhabited place under the weather. Here the foreground cloud's relief takes about 75 % of the frame and is the brightest, busiest area, while the towns are 2 px specks.

**Soft:** yes. **Quiet:** no (busy relief everywhere). **Depth:** good (scale falloff, haze, curvature).

**In motion:** the 780k-vertex "camera-adaptive" detail will need checking for swimming. Rebuilt to the plan, most of the frame becomes a glow over land, which also removes that risk.

### SF3, 1:20.5: "…the start of a cognitive revolution" (line 25, on "revolution")

**What it locks:** the cognitive test; the region map; the sprite treatment.

**What works:** the core test passes. The land stays dark (no fog, no dawn, no wash), the white lights stay lit, and honey sits among them: "warm lights appearing among the city lights". It already fixes the animatic's grey wash (V7-08).

**Misreads:** bubbles or bokeh (the halos); **stadium** or horseshoe (the near town), which is a word the plan's test 16 lists as a fail; glitter or sand; a wire (the river line).

**Faults:**
1. **The coastline is aliased**: hard stair steps along the whole shore (crop `/tmp/rv/c3_jag.png`, nearest-neighbour ×4). It is the sharpest edge in all five frames, against "soft".
2. **There are lights on the sea.** About two dozen white and honey points sit on the navy water top-right (crop `/tmp/rv/c3_coast.png`). Either the bay's far shore has lost its land plate, or the points are placed at sea. They read as boats. Honey over the sea breaks "a token never… falls over the sea", and it fails the client's common-sense pass ("what is lit and what is not").
3. **The near town is an even random scatter with an empty core**, in a squared double arch split by the river. A town from 4 km has a dense bright core thinning outward along streets, roads and the river. As drawn, the placement reads as noise, not settlement (the client's ≤1 % randomness rule). The shape reads as a stadium or horseshoe.
4. **Depth is inverted by the halos.** The far towns at the top have the largest glow discs (about 40-60 px); the near town has pin points. They read as bubbles or bokeh and flatten the depth.
5. **Each honey point is a fixed-offset twin of a white point** (visible along the coast): white-and-amber doublets. That reads as a pattern or artefact, not as honey "growing inside" the electric light.
6. **The land is nearly flat brown** with faint mottling. The plan requires relief at 6-10 % luminance so the descent registers (§7 test 13). Here it reads as a tabletop.
7. **About 65 % of the frame is empty brown**: a mostly empty frame, with the subject in a small cluster at the foot.
8. **River lines stop mid-land** (top-left segments end at about (95,352) and (340,240)). Disjointed lines read as scratches or wires.

**Narration:** it serves "cognitive revolution" in idea; the execution needs the fixes. **Soft:** no (the jagged coast). **Quiet:** yes.

**In motion:** the halos and doublets will crawl as the camera descends. The sprites "pulled toward the lens by three of their sizes" are fine.

### SF4, 2:05.3: "how predicting the next word became agentic systems doing jobs." (line 36, on "next")

**What it locks:** Act 4's layer as many small clouds; the first rain; the city at open dusk; the large dusk sky.

**What works:**
- No saucer, tray-disc, lens, bump or mushroom: R82-1 and the bun rejection hold.
- The horizon dissolving into the sky is good.

**Misreads:**
- **popcorn, cotton balls, cloud emoji, sheep** (the puffs);
- **strings, bead curtains, jellyfish tendrils** (the threads);
- **grid, mesh, tray, circuit board** (the city).

**Faults:**
1. **The puffs read as repeated icons.**
   - There are 869 puffs of nearly one size and one lighting, each a separate rounded cartoon cloud, spread evenly on the 110 m grid (crop `/tmp/rv/c4_puffs.png`). This is the "repeated icons standing in for variety" smell.
   - The 35 % companions don't break it at this distance.
   - The honey bellies barely show: the puffs are uniformly pink-peach, so the honey that ties them to the token cloud is lost.
   - The guide's doubt 4 names it. At full size the read is strong, not weak.
2. **The threads read as strings.**
   - They are single 2 px vertical lines with beads, hanging from each puff to the frame foot. From near-level, a vertical line with beads under a floating puff is a balloon string.
   - Where they cross the river and the meadow in screen space (around x 880-910), they read as falling onto them, even if the 3D landing point is a roof.
3. **The city is a flat grid of roof outlines**: a waffle or circuit board. It has no height and no roofscape (the guide's doubt 3; its §10.5 fix is right).
4. **The upper 55 % of the frame is flat gradient sky.** That is acceptable only because the swell rises into it within 2.3 s. The still alone is a mostly empty frame.

**Narration:** many small clouds raining on a city does picture "systems doing jobs", once the clouds read as clouds and the rain as rain.

**Soft:** yes. **Quiet:** yes. **Depth:** fair (size by distance, haze). The puffs barely overlap or shade one another, so the layer reads as stickers on one plane.

**In motion:** noise-broken alpha on 869 instances is stable if the noise is in object space. The threads at 2 px will alias and crawl unless they are kept at 2 px or more after motion blur.

### SF5, 1:50.6: "…when predicting the next word." (line 32; "cup" landed at 1:49.8)

**What it locks:** the enamel board, the frame and tray, marker handwriting at em 0.11 m, the honey grammar, the ghosting, the stacks, the motif.

**Read:** clear at all three sizes. Attention as arcs converging on the predicted word. It is the strongest frame.

**Text:** em 74.5 px (pass); 6.83:1 (pass); title-safe; legible at 390 px.

**Small notes (do not block the lock):**
- **"cup" is not set apart from the other words.** All six words are the same ink honey #6A481B at this moment. The arcs (#B9772A) are the most saturated marks and lead the eye there, which is enough. If the shot team can add a short warm-white glint on "cup" as it lands, or a step deeper ink, the figure-ground rule is met outright.
- **The left stack is cut mid-box by the frame edge.** Prefer the crop to fall in a gap between boxes, or show the stack's edge.
- **The lower third of the board is blank** (y 680-950). That is acceptable for a held drawing; the secondary life owed by the shot team (lamp, dust) should live partly there.
- **The ghost smears are under the drawing, as V7 item 7 asked.** They read as erased marker, not worms, at full size; keep their alpha at 70 % or less.

**In motion:** the board is static and safe. The draw-on of strokes and the eraser streak (review-story-v7 §6.7) are not framed, but they belong to this look.

---

## 3. Misread checklist (from the brief)

| Misread | SF1 | SF2 | SF3 | SF4 | SF5 |
|---|---|---|---|---|---|
| crater | - | **yes (openings)** | - | - | - |
| sand | **yes (underside bands, full size)** | - | weak (dot scatter) | - | - |
| pebbles | - | weak | - | - | - |
| snow | - | **yes** | - | - | - |
| cotton balls | - | weak (cotton wool) | - | **yes** | - |
| popcorn | - | - | - | **yes** | - |
| saucer | - | - | - | no | - |
| tray | - | - | - | weak (the city grid) | - |
| fog | no | no | no | no | - |
| mushroom | - | - | - | no | - |
| bubbles | - | - | **yes (halos)** | - | - |
| mesh / grid | **near facade window grid** | - | - | **yes (city)** | - |
| other | mud or smog ceiling; river as road | sea with ships on the horizon | stadium or horseshoe; boats on the sea | strings | - |

---

## 4. What is not framed, and whether the look can lock without it

- **The wall's face, the strip and the cliff base (style items 2, 5 and 18; V7-09).** This is the longest-held look in Act 1 (0:11-0:38, about 27 s of 145 s) and returns at 2:06-2:10. It has the highest misread risk (curtain, rows of domes, lampshades, jellyfish), and it carries the strip's recognition text (em 63 px or more, 4.5:1, title-safe). It is where the honey glow from within, the cloud as a volume, and text on cloud meet. **The look cannot lock without it.** The guide proposes it as the asset stage's first test shot, but that test would then be designing the film's main look after "lock". Frame it now, at C3 about 0:25, with the strip and a wall-foot section of the cliff base in view.
- **A window-level facade with a room answer (0:44-0:47).** This is the must-read light cream text on a shaded facade, the honey answer forming and cooling to cream, and the near facade at street scale (the city's soft-edge test at its closest). The board frame doesn't stand in for it. Recommended as SF7.
- **Not required for the lock, framed later:**
  - line 22's power station and current (the electric colour at street scale);
  - the swell's top (V7-05; review §6.6);
  - the valley's puffs (item 16, which can reuse SF4's fixed puff);
  - the funnel walls (item 15, which should share SF2's fixed opening treatment).

---

## 5. FIX list (exact changes)

**SF1**
1. **Underside.**
   - Kill the horizontal ripple. Shade the near underside as hanging pouches: rounded lobes 150 px or more across in the top third, each with a darker core and a soft lighter rim on its afterglow side. Lower the band contrast in the far, compressed region so it becomes a smooth gradient, not stripes.
   - Desaturate the cores from brown toward a dusky warm mauve-grey (for example about #4E3E44, L ≈ 0.05). Keep honey (#82550F to #8A5A14) only in the seams and the glow pockets, so the honey reads as light leaking through cloud, not as the cloud's colour.
   - Re-measure the ring (it must stay at 0.13 or less at p95) and re-run the cold test at 390 px. Pass: "cloudy evening sky". Fail: "mud", "sand", "ceiling", "smog".
   - This is a plan-level change to §2.2's "underside #8A5A14 or darker" wording. Raise it with the story director; the meaning of honey is kept.
2. **Near building.**
   - Dark windows to 1.15:1 or less against the facade.
   - Add facade relief that catches light: cornice, string course, ground-floor shop band, a few bays or balconies.
   - Vary the window rhythm between buildings.
   - Remove the bright roof-edge line, or soften it to a gradient.
3. **Skyline.** Vary heights and roof forms (pitched roofs, setbacks, a few taller blocks, chimneys or water towers on the old town) so the far city has a silhouette against the slit.
4. **River.**
   - Add the slit's reflection as a soft warm streak running up the water into the valley.
   - Make the water darker and cooler than the street.
   - Give the quay edge a soft lit line, so it can't read as a carriageway.
5. **Words.** No two words or a word and a mote overlap at any size; cull the overlap. At the frame top, words may cross the edge only while moving.
6. **Motion test.** Before the assets are built, render 3 s of C1 (0:02.5-0:05.5) to check the underside for swimming and the small glyphs and motes for OIDN flicker.

**SF2 (rebuild to plan line 23)**
1. **Rebuild the composition.**
   - Billowed cloud only in the lower third near the camera.
   - Beyond it, the deck top as a translucent honey glow (cover 0.35-0.5) over real land: relief, rivers, roads, towns' lights reading through at 3:1 or more.
   - Three soft gaps at mid-frame.
   - The bay's south shore at the right, with lit towns and dark water.
   - The deck's west edge with lit land to a hazy horizon.
   - Match the animatic's 1:12.5 layout.
2. **Openings.** No walls and no vertical streaks. The cloud thins over the last few hundred metres into wisps and translucency, with the lit ground visible through the thinning edge. A gap is where the cloud runs out, not a hole cut in it.
3. **Near heads.**
   - Clump them into towers and cloud streets with gaps, at three or more clearly different scales, not an even tile.
   - Show the honey light in the creases and the town pattern through them, so the deck is recognisably SF1's honey cloud from above.
4. **Horizon.**
   - Remove the black box silhouettes.
   - Give the land beyond relief and towns along roads.
   - Haze the horizon into the sky instead of a ruled line.
5. **Cold test.** Pass: "land with towns under a glowing cloud, a bay and its shore". Fail: "crater", "snow", "sea", "duvet".

**SF3**
1. **Coastline.** Anti-alias it (pixel filter on the land plate, or a 2-4 px soft shore gradient plus the coastline thread). No stair steps.
2. **Sea.** Remove every light from the sea, or restore the far shore's land plate under them. No honey over water.
3. **Towns as settlements.**
   - A dense bright core thinning outward, organised along a street grid, the roads and the river.
   - The old town's core must be its brightest part, not empty.
   - Re-test cold for "stadium" and "horseshoe".
4. **Halos.**
   - Make light size and halo fall with distance.
   - The far towns become clusters of small points with a faint shared glow, not single 40-60 px discs.
   - Halo radius at most about 3x the core.
5. **Honey placement.** Honey grows *inside* the white clusters (between and among the points, densest at the cores), not as a fixed-offset twin beside each white point.
6. **Land relief.** Bring it to the plan's 6-10 % luminance (hill shading, valleys), with lights 3:1 or more above it.
7. **Rivers.** Continuous, from the hills to the coast. No dangling segments.
8. **Subject size.** Make the towns growing honey fill more of the frame: more towns at mid-distance in the camera's view, less empty plate. Layout may pick the moment within 1:20.3-1:21.0 that does this best.

**SF4**
1. **Puffs.**
   - Break the icon look with strong scale contrast: a few large heads, many small.
   - Let them merge into clumps and short cloud streets along the wind, with real overlaps and the near puffs shading the far ones.
   - Vary base heights slightly.
   - Let the honey bellies show (the belly glow is the token tie).
   - Cold test. Pass: "lots of little clouds" or "a layer of cloud forming". Fail: "popcorn", "cotton balls", "stickers".
2. **Rain.**
   - Draw it as soft striated shafts under the clouds that rain, fading in toward the roofs, with a visible landing glow on each roof.
   - Fade near threads out before the frame foot, so no line hangs from a puff to the frame edge.
   - No thread may appear in screen space over the river or the meadow without its landing roof in view.
3. **City.** Roofscape detail and height variation (guide §10.5), so the city reads as roofs and blocks, not a grid.
4. **Sky.** Keep the empty sky only if layout confirms that the swell's face enters it within about 1 s. Otherwise pitch the frame down a degree within the camera rules.

**SF5 (lock; notes for the shot team)**
- A short warm-white glint on "cup" as it lands, or one step deeper ink.
- Crop the left stack through a gap.
- Put the board's secondary life partly in the blank lower third.

**Frames to add before the lock**
- **SF6, about 0:25 (C3): the wall face with the strip and the cliff base.**
  - The face as a cloud bank (vertical heads field, honey from within at the base, lavender toward the top, backlit billows).
  - The strip's recognition text at em 63 px or more, 4.5:1, title-safe.
  - The cliff base as underside lobes carried to the edge, never a ruled line.
  - Cold test. Pass: "a huge cloud bank". Fail: "curtain", "domes", "jellyfish", "lampshades".
- **SF7, about 0:45: a facade at window level with a room answer in light cream.** This is the near city's soft-edge test and the window-text contrast test.

When SF1-SF4 are fixed and SF6 (and SF7) are added, a fresh reviewer should re-run this review cold before the look is locked.

---

## 6. Against the client's direction and gate

| Client point | Status |
|---|---|
| Soft look, not sharp | SF2, SF4, SF5 soft. SF1's city and SF3's coast are sharp. |
| City reads as a skyline with soft building edges, not a sea of windows | **Fail** (SF1 near block, flat far skyline; SF4 grid). |
| Background a quiet stage, never competing | **Fail** in SF1 (banded brown sky, window grid) and SF2 (cloud relief over the subject). Pass in SF3, SF4, SF5. |
| Token source a literal cloud over the city | SF1 doesn't read as cloud (ceiling or smog). SF2 reads as snow and craters. SF4 reads as popcorn. **Not yet met.** |
| Must-read text em ≥ 63, title-safe, ≥ 4.5:1, no halo or patch | **Pass** (SF1 5.42:1 at 87 px; SF5 6.83:1 at 75 px). |
| At most 1 % randomness | SF3's town scatter reads as random noise. Fix 3 gives it structure. |
| Common sense (what is lit, where things go) | **Fail**: SF3 has lights and honey on the sea; SF2 has building silhouettes on a 200 km horizon. |
