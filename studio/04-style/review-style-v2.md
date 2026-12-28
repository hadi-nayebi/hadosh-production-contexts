# Quadrillion style frames v2: art review (fresh reviewer)

Dec 28, 2026. I did not make these frames and did not write review v1.

**How I worked.** I looked at the seven frames first, cold, at full size, at 480x270 and at 390 px, and wrote down what each one showed (my notes are in `/tmp/rv2/cold_notes.md`; section 0 below copies them). Only then did I read:
- review-style-v1;
- the style guide (v2);
- shot plan §1, §2, the §4 rows at each frame's time, the "For style frames" lists (revisions 8, 8.1 and 8.2) and the Revision 8.3 row;
- the client gate.

I also checked the locked animatic v7 at the same seven times, watched the moving test frame by frame (`frames/move/`, all 20 frames) and measured every must-read text with my own script. Scratch work, crops and scripts are in `/tmp/rv2/`. No other file was changed.

**Verdict: FIX.**
- **Lockable now:** SF1 and SF5. Their remaining notes can be carried by layout and the asset stage.
- **Needs one change before it locks:** SF7. The speech arcs leave through the wall, and the "lit" rooms are as dark as the unlit shops below.
- **Still fail their own cold tests on the very misreads the plan lists as fails:** SF6, SF2, SF3 and SF4.
  - SF6: dust storm, and a news ticker.
  - SF2: the cloud over the region doesn't read; there are lens scratches and a pole.
  - SF3: a table or stadium.
  - SF4: popcorn, cotton balls and cloud emoji over a quilt.
- **New fault:** the moving test shows rising words popping and swapping their text from one frame to the next.

| Frame | Film time | Score /10 | Verdict |
|---|---|---|---|
| SF1 underside, hero line | 0:03.0 | 7 | LOCK (notes carried) |
| SF6 wall face, strip, cliff base | 0:25.0 | 5 | FIX |
| SF7 her window, room answer | 0:45.0 | 6 | FIX (small; one round) |
| SF2 deck top from above | 1:12.5 | 5 | FIX |
| SF3 "cognitive" | 1:20.9 | 5 | FIX |
| SF5 2017 board | 1:50.6 | 8 | LOCK (notes carried) |
| SF4 Act 4's puffs, first rain | 2:05.3 | 4 | FIX |
| Moving test (C1, 0:03.0-0:04.9) | - | - | Surfaces pass; words fail (section 5) |

---

## 0. Cold read (written before reading any document)

- **SF1.**
  - **The scene:** dusk, a low aerial view down a straight canal with a road and a hedge row between flat-roofed blocky apartment buildings. The near-right block's wall fills the right half with a grid of windows.
  - **The text:** "hamburger near me?" in the sky, and about 15 tiny words scattered high up (merci, gracias, danke, how far?), mostly unreadable.
  - **The sky:** a brown-purple overcast with orange streaks. At full size it reads as marbled, wood grain or an oil smear more than as clouds; at 390 px it reads as a cloudy evening sky.
  - **The horizon:** a bright pale band over a purple hump with a smooth symmetric dip in the middle, like a theatre curtain, a stage flat or a dam.
  - **Other:** the canal is a flat navy lane. The building edges are crisp CG boxes.
- **SF6.**
  - **The cloud:** a wall of beige-to-orange cloud with a lumpy top edge on lavender, filling the frame. The orange foot reads as a haboob, a dust storm, a sand dune or a bread loaf.
  - **The strip:** a cream ribbon of mixed-script text ("…ups flour", мир, x = 42;, λόγος, STORM HITS, +1 same bug) reads as a TV news ticker. "STORM HITS" on an orange storm wall reinforces the dust-storm read.
  - **The foot:** a sliver of hills and city at the bottom.
- **SF7.**
  - **The facade:** a flat grey facade with two window rooms, like doll-house cutaways.
  - **Left room:** a person at a laptop, a mushroom lamp, and a plant of stacked green tiles. "Quay Diner / 400 m" floats in the room: a sign painted on the back wall, or the room *is* the diner.
  - **Right room:** a person on a phone with three cream arcs above them (eyebrows, wifi, upside-down smiles, gulls).
  - **Figures and space:** faceless bean figures with ribbed sausage arms. A lot of dead grey wall above and below.
- **SF2.**
  - **The scene:** above a cloud layer at dusk, looking out over a dark plain covered in clusters of white dots and dotted threads: night lights seen from a plane.
  - **The near clouds:** they read as waxy, translucent mounds (melted wax, meringue, snow drifts at 390 px).
  - **The dot fields:** frost, glitter, sequins.
  - **Faults:** dotted lines run across the near clouds like scratches or spider silk, and a thin dark vertical bar stands at the bottom centre (a pole, or a render seam).
  - **What's missing:** I did not see a cloud lying over the far land, gaps in it, or a bay.
- **SF3.**
  - **The scene:** top-down, a dull mud-brown plane with a dense rectangle of white and orange dots, split by a ruler-straight black bar, with two dotted "legs" below.
  - **The reads:** **a table / Π / stool / gate**, a lit stadium, an LED panel, or a rug with a fringe. The black bar reads as a crack or a pole.
  - **Other:** a dark arc in the bottom-right corner reads as a vignette. The upper half is empty.
- **SF5.**
  - **The board:** a whiteboard with handwritten "She poured coffee into her cup" in an ellipse, orange arcs converging on the underlined "cup", and a column of small framed arc thumbnails at the left.
  - **The read:** it reads at once as a diagram of words linked to "cup". Warm and soft.
- **SF4.**
  - **The ground:** an empty flat plain to a hard horizon, with scattered pale specks (boats, pebbles). A blocky city laid out as flat tiles (a quilt, circuit board or tray) with a green park and a straight canal.
  - **The clouds:** about 150 visible cartoon cumulus puffs with thin golden threads hanging under them: **popcorn, cotton balls, cloud emoji**, jellyfish with tendrils, a bead curtain.
  - **The sky:** the top half is an empty lavender gradient.
  - **The overall read:** not one cloud over a city; many little clouds over a tray.

**My read matches the art director's own risk notes on:**
- SF1's fire-glow seams;
- SF4's cotton balls and grid;
- SF3's stadium;
- SF7's eyebrows.

**It is harsher on:**
- SF6 (dust storm and ticker; the guide's read is "a huge cloud bank");
- SF2 (the cloud doesn't read over the land at all);
- SF3 (table; the guide calls the stadium read "weaker but possible").

---

## 1. Measured (my own script, `/tmp/rv2/s/text_measure.py`; handwriting in `/tmp/rv2/s/hand.py`)

**How I measured.**
- **Glyph masks:** my own, thresholded from the frame, not the delivered masks.
- **Em:** from the ink's vertical extent and the font's own glyph bounds (fontTools), for Lora SemiBold, Liberation Sans Bold and Nothing You Could Do.
- **Contrast:** WCAG ratio of the glyph core (eroded 2 px, median) against the ring 2-6 px out. The ring is taken at its 95th percentile behind light text and its 5th percentile behind dark text.
- **Encoding:** the frame and a 1080 → 720p x264 CRF 23 yuv420p → 1080 bicubic round trip.
- **Patch check:** the ring median within 1 em compared with 2-7 em out.

| Text | em (px) | Ring, frame | Ring, encoded | Title-safe | Patch (near / far median) | Guide's figure |
|---|---|---|---|---|---|---|
| SF1 "hamburger near me?" | 86.7 | 5.95:1 (ring p95 0.110) | 6.21:1 | yes | 0.066 / 0.072: none | 86.7, 5.93, 6.18: agrees |
| SF6 "STORM HITS" (cap height incl. O overshoot) | **69.2** | 6.90:1 | 7.05:1 | yes | n/a (it sits on the strip) | 72.0: over-stated, still a pass |
| SF7 "Quay Diner" | 68.9 | **6.28:1** (ring p95 0.101) | 6.65:1 | yes | 0.053 / 0.100 | Guide gives 9.14 for the answer; that is the "400 m" line only. "Quay Diner"'s ring is lifted by the open left casement leaf: the "Q" (x 318) overlaps the leaf (x 270-335) |
| SF7 "400 m" | 69.7 | 9.14:1 | 8.72:1 | yes | as above | agrees |
| SF5 callout (handwriting) | **≈70**: "S" 54 px / 0.766, "h" 52 / 0.739, "e" 33 / 0.463, "o" 28 / 0.389, "c" 34 / 0.475 | 6.76:1 | 7.21:1 | yes | 0.839 / 0.832: none | 74.5: a little high; the plan's 69.8 is right |
| SF5 "cup" | ≈70 ("c" 34 px) | 6.83:1 | 7.20:1 | yes | - | agrees |
| SF1 small rising words | "danke", "merci" ascender 9 px → em ≈ 12 px; "how far?" ≈ 9 px | - | - | - | - | Texture by size. No real word at em 20 px or more in the still (plan §2.1, item 18). The moving test reaches about 24 px by 0:04.3 |

**All must-read text passes** em ≥ 63 px, title-safe, ≥ 4.5:1, with no halo or patch. Two corrections to the guide's figures:
- SF7's worst ring is 6.28:1, not 9.14:1.
- SF6's em is 69.2 px, not 72.

**SF6's wall top** reaches y = 50 at x 1173: 4 px above title-safe and above plan line 8's "no billow crown above +480 px" (y < 60). Layout can carry this with half a degree of tilt.

**Mid-scale relief** (`/tmp/rv2/s/relief.py`): luminance band-pass at about 40-120 px, relative to the local mean, p5 to p95.

| Frame | Relief |
|---|---|
| SF6 face | **±4 %** (std 0.026) |
| SF1 underside top | ±30-37 % |
| SF2 lower half | -22 to +15 % |
| SF3 land, upper half | ±6-8 % |

- **SF6:** the face is under the 6 % relief the plan sets for cloud surfaces (§4 line 2's figure, which §7 test 4 relies on so that the truck registers on the face at 900 m).
- **SF3:** the land meets the plan's 6-10 %.

**SF1 luminance by depth.**

| Area | Luminance |
|---|---|
| Near facade | 0.139 |
| Left near blocks | 0.129 |
| Far city band | 0.106 |
| Hills | 0.100 |
| Underside | 0.049 |
| Near water | 0.032 |

The near block is the lightest large mass in the frame after the slit.

**SF7 luminance.**

| Area | Luminance |
|---|---|
| Facade | 0.100 |
| Both "lit" rooms | 0.052 |
| Unlit ground-floor openings | 0.053 |

The lit rooms are exactly as dark as the unlit shop openings below, and half the facade.

---

## 2. Review v1's fixes, checked

| v1 item | Status in v2 | Evidence |
|---|---|---|
| SF1-1 underside: no ripple; mauve-grey cores, honey only in seams | **Done; passes the cold test at 390 px** ("cloudy evening sky"). At full size the near seams still read as streaky marble or fire-lit smoke rather than pouches | crop c1_words; relief ±30 % |
| SF1-2 near building: windows 1.15:1, relief, varied rhythm | Done. The grid is quieter; the balconies are bare floating slabs (shelves or drawers). The block's tone (0.139) is the lightest mass in the lower frame and sits milky against a darker far city: inverted aerial perspective | c1_near |
| SF1-3 skyline with roof forms and landmarks | Partial. The roof forms are there, but at this distance the far city is still one flat red-brown band. The spire is about 12 px | c1_horizon |
| SF1-4 river darker, slit reflection, quay lines | Done (reflection near the horizon, pale kerb). The near water is a flat navy fill | c1_horizon |
| SF1-5 words: no overlaps or cuts | **Done in the still; broken in motion**: the per-frame cull makes words pop and swap (section 5) | mv_pop |
| SF1-6 moving test | Done; the surfaces are stable, and I agree | strip, frames m01-m20 |
| SF2-1 rebuild to plan line 23 (glow over land, three gaps, bay, west edge) | **Not met.** The near billows take about 50 % of the frame (plan: the lower third). The glow shell reads as a brown tint on clear land, not as cloud. I can't find three gaps (one dark smudge right of centre reads as shadow or mist). The bay doesn't read as water. The animatic at 1:12.5 shows all of these clearly | c2_tr, c2_tl, an_72.5 |
| SF2-2 openings without walls | Done (no walls); but not legible as openings at all | - |
| SF2-3 near heads clumped, honey in the creases | Clumped. They read as waxy, glossy mounds (meringue, silicone), not cauliflower cumulus | full frame |
| SF2-4 horizon: no boxes, hazed | Boxes gone. The horizon is still a ruled line with a bright sparkle row on it | c2_tr |
| SF2-5 cold test | "Clouds near us, a lit landscape beyond": **half.** "Land with towns under a glowing cloud, a bay and its shore": **fail** | - |
| SF3-1 coast anti-aliased; SF3-2 no sea lights | Done | c3_corner |
| SF3-3 towns as settlements; no stadium | **Fail.** The city is a hard-edged lit rectangle in strict grid rows with two legs: table, Π, stadium, LED panel | c3_city |
| SF3-4 halos fall with distance; SF3-5 honey inside the clusters | Done; the cold test "warm lights appearing among the city lights" passes | - |
| SF3-6 relief 6-10 % | Done (±6-8 %) | relief |
| SF3-7 continuous rivers | Done, but the main river is now a 25 px ruler-straight black bar from the frame top to the foot, with no bridge lights across it (a crack or a pole) | c3_city |
| SF3-8 subject size | Partial: the upper half is still empty dark hills | - |
| SF4-1 puffs: clumps, scale contrast, bellies | Done as specified, and **the cold read is unchanged**: separate, crisp, uniformly lit cartoon puffs (popcorn, cotton balls, cloud emoji). The guide's doubt 4 is right | c4_puffs |
| SF4-2 rain as veils, none to the frame foot | Done; reads as golden rain or a bead curtain. Acceptable | c4_puffs |
| SF4-3 city roofscape | Still flat tiles from this angle: quilt, tray, circuit board | c4_left |
| SF4-4 sky kept for the swell | Accepted (the swell enters about 1.1 s later) | - |
| Add SF6 (wall face, strip, cliff base) | Added; fails its cold test (section 3) | - |
| Add SF7 (window, room answer) | Added; close (section 3) | - |

---

## 3. Per frame

### SF1, 0:03.0, line 2 "Three point two quadrillion tokens…": 7/10, LOCK

**Reads as intended:** yes at 480 and 390 px (a cloudy dusk sky over a city and river, a question in the sky).

**Misreads that are left:**
- **Marble, wood grain or fire-lit smoke** in the near honey streaks at full size.
- **A stage curtain, dam or bowl** in the horizon hills. They are one smooth purple silhouette whose curve dips symmetrically round the river, with no ridgeline detail and no aerial gradient.
- **A road** in the near canal's flat navy fill.

**Narration:** it serves the line. One question rises into a cloud bigger than the city.

**Soft and quiet:**
- The sky is soft; the city is soft enough at a glance (soft edges, buildings read as buildings).
- **Not quite quiet:** the near block (luminance 0.139) is a large, pale, milky mass. It is the second-brightest area in the frame, lighter than the far city (inverted aerial perspective), and it carries about 100 windows.

**Depth and light:** good. Occlusion, the converging river, the haze to the slit, the reflection.

**Text:** passes (86.7 px, 5.95:1, 6.21:1 encoded, no patch).

**In motion:** the surfaces are stable (section 5). The words are not.

**Carried by assets and layout (not blocking):**
1. `city.blend`, dusk shade: the near facades one step darker than the far city (about 0.09-0.10, warm-shaded, like SF7's stone). Restore aerial perspective so the nearest block is the darkest and most saturated, and the far blocks are lighter and hazier.
2. Balconies get a rail or a shadowed slab underside, so they read as balconies, not shelves.
3. `token_deck.blend`: the near seams broken into short curved lengths between rounded pouch outlines, so no streak runs more than about 1/4 of the frame width. Keep the 0.11 ring behind text.
4. The horizon hills as two or three overlapping ridgelines with an uneven crest and a lighter, hazier far ridge. No single symmetric dip.
5. The near water gets the underside's dim mauve reflection with a slight gradient; it must not be a flat fill.
6. Words: the declutter becomes temporally coherent (section 5). The nearest real words reach em 20 px or more within the line (item 18), and at least one does in the hero's first second.

### SF6, 0:25.0, line 8 "That's about a tenth of Google's monthly volume": 5/10, FIX

**Reads as:** a wall of cloud, but **a dust storm, haboob or sand wall** first. The brightest, most saturated colour is the orange foot. Real cloud banks are darkest at the base and brightest at the sunlit tops, so the inverted lighting (the base as the light source) is what reads as dust. With "STORM HITS" in frame the read is close to certain for some viewers. The top edge reads as bread or a dune crest (a smooth ridge, as the guide's own doubt says). **The strip reads as a news ticker:** a cream band with two ruled edges across the full width, carrying mixed text.

**Narration:** the line needs the whole wall in view with the strip at its foot as one tenth: the composition does that, as plan line 8 asks.

**Soft:** yes. **Quiet:** yes, too quiet. The face's mid-scale relief is ±4 %, under the plan's 6 %. The cumulus columns barely register, so the truck at 27-35 m/s may read as a sliding flat (§7 test 4).

**Depth and light:** weak. There is no clear light direction, no shadowed creases between heads, no backlit rim on the top billows (claimed, but not visible at this size), and no sun-side and shade-side.

**Cliff base:** not demonstrated. The strip's bottom edge is the base line. It is a ruled line across the whole frame (V4-16: "never a ruler line"), and the hanging lobes below it are a few px of low-contrast brown, hidden by the hills.

**Text:** passes. "STORM HITS" is em 69.2 px at 6.90:1 (7.05:1 encoded). The strip's other snippets are at the same em. "…ups flour" is cut by the left edge, which is by design in a truck, but reads as a cut word in the still.

**In motion:** the face is a static heightfield (good), but at ±4 % relief the truck will barely show. The strip's straight ruled edges will slide as two perfectly straight lines.

**FIX:**
1. **Light the face as cloud.**
   - The base becomes darker and cooler (the foot in the underside's mauve-grey family of Revision 8.3 at about 0.10-0.15 luminance, so the identity matches SF1). Honey shows as glow from within in the creases and seams of the lower third.
   - The tops become brightest, lit warm-white and lavender by the sky.
   - Raise the face's mid-scale relief to at least 8-12 % (at 40-120 px): darker, cooler creases between the heads, and a lit side on every head (one light direction for the whole face).
   - Cold test. Pass: "a huge cloud bank at sunset". Fail: "dust storm", "sandstorm", "bread", "wall of foam".
2. **Top edge.** Cauliflower heads at two scales along the crest (the 85-120 m heads plus 30-40 m sub-heads), with a thin backlit rim visible at 1080p (at least 3 px). No crown above y 60 (plan line 8).
3. **Strip.**
   - Feather both edges, top and bottom, over about 8-12 px on screen, and let the band's opacity vary slightly along its length (±8 %, paper-light), so it reads as light on cloud, not a TV ticker band. The text stays at ≥ 4.5:1 in the worst ring (6.9:1 now leaves room).
   - Keep "STORM HITS" out of the composition's centre third in this still, or move the snippet order so a recipe or novel line sits there. "STORM HITS" is the dust-storm trigger.
4. **Cliff base.** Show 40-80 px of the face's foot below the strip: hanging lobes, mauve-grey with honey seams, carried into the underside, so the base reads as cloud and no ruled line crosses the frame.

### SF7, 0:45.0, lines 14-15 "A search comes back as a written answer…": 6/10, FIX (one round)

**Reads as:** answers appearing in windows; next door, someone on the phone.

**Misreads:**
- "Quay Diner" painted on the room's back wall (or the room *is* the diner).
- The arcs as eyebrows, gulls or a halo.
- The figures as ghosts or bowling pins with ribbed sausage arms; the plant as stacked tiles; the lamp as a mushroom.

**Common-sense fault (gate):** the top arc sits on the facade above the lintel. The sound rings visibly pass through the solid wall and ceiling instead of out of the opening, as plan line 14 says ("first out of the opening").

**Lit or not:** the "lit, warm" rooms measure 0.052, exactly the unlit ground-floor openings (0.053) and half the facade (0.100). At dusk a lit window must read lighter and warmer than the wall around it. Here they read as dark caves. The lamp has no pool. Plan line 13 wants windows that warm to honey-tinted gold.

**Narration:** the answer is clear and in the right place, and the film's first question comes back answered.

**Soft and quiet:** soft yes, quiet yes. But the facade is a flat grey fill with no surface (the "flat colour fill as a surface" slideshow smell). "Rounded stone surrounds" read as square.

**Text:** passes at em 68.9 and 69.7 px. Worst ring 6.28:1, because "Q" overlaps the open casement leaf.

**In motion:** fine. The arcs at about 46 px wide and 5-6 px stroke are at the plan's size; their path is the problem.

**FIX:**
1. **The arcs leave through the opening.** They rise from the phone toward the camera and up out of the window opening, staying inside the opening's outline until they clear the sill plane. None is ever drawn over the facade or lintel. Keep them 100° arcs; offset them toward the open side so they don't sit on the head like a halo.
2. **Light the rooms.**
   - Keep the text zone's back wall at ≤ 0.06, but add a warm lamp pool (0.18-0.35) on the desk, the lower back wall and the figure, below the text and away from it.
   - Give the room a warm-to-dark vertical gradient, and spill warm light onto the sills and reveals.
   - Take the facade one step down in dusk shade (0.07-0.08).
   - Pass: the two rooms read as lit windows at dusk, brighter and warmer than the wall, at 390 px. The ring stays ≥ 4.5:1.
3. **Move "Quay Diner"** about 20 px right (or the casement leaf a few degrees), so no glyph overlaps the leaf.
4. **Carried by the asset stage:** proper figures (the guide's doubt 8), and the facade's stone courses and weathering at ≤ 3 % luminance. **One figure design sheet must be reviewed cold before `her_block.blend` is built:** proportions, face or no face, hands, the clothing tone against the room. People recur from the first frame to the last, and the style frames haven't locked how they look.

### SF2, 1:12.5, line 23 "…processing language at this scale": 5/10, FIX

**Reads as:** flying over clouds at dusk toward a lit landscape. That is good as far as it goes, but **the line's picture is "one cloud covering every inhabited place in view, stopping at the water and the empty hills"**, and that is not in the frame. Beyond the near billows the land reads as clear air with a brownish tint. So the scale claim is lost and the cloud seems to end near the camera. The animatic at 1:12.5 makes the point clearly (a honey layer, three dark gaps with lit floors, the dark bay top right). The frame does not.

**Misreads:**
- the near cloud as meringue, wax or silicone (glossy, smooth, translucent rims);
- the dot fields as frost, glitter or sequins (equal-size, equal-brightness white points at even density with hard ragged boundaries);
- **dotted road strings drawn across the opaque near cloud** (lower right, x 1300-1800, y 550-950), read as scratches or spider silk on the cloud;
- **a dark vertical bar at bottom centre** (x ≈ 950, y 940-1080, about 12 px wide, ruler-straight): the city's river seen through the near cloud. It reads as a pole or render seam, the same seam revision 8.2 asked layout to remove (§4 "For layout" a).

**Soft:** yes. **Quiet:** no. The near billows are the brightest, most textured area of the frame (about 50 % of it), while the subject (every inhabited place under the weather) is fine dots.

**Depth:** good (scale falloff, curvature, haze).

**In motion:** the near heads are static geometry (fine).

**Render cost:** 25.7 s warm at the frame's own settings, and 38.1 s at 32 spp without the denoiser. It is the costliest frame.

**FIX:**
1. **The near billows** go to the lower third only, as the plan says, and the brightest values move off them. Shade them as cumulus: lit caps at most about 0.45 luminance, cool shadowed troughs, crisp cauliflower edges, no glossy translucency at the rims.
2. **The glow shell must read as cloud over land.** Visible soft cloud texture at 2-3 km scale (thin, thick, thin), lavender-grey where thick, honey pooling over the towns, its edges thinning into wisps.
   - Pass at 390 px: "a thin cloud layer over lit land". It must not read as brown land.
   - Keep the lights at ≥ 3:1 through it (the guide's median of 3.2:1 is fine; the dimmest quartile at 2.1-2.7:1 is acceptable for road lights only).
3. **The three gaps** at mid-frame read as openings in that layer: rims lit by the glow, the dark ground and a lit village on their floors. Pass: "holes in the cloud with land below". Fail: "lakes", "shadows".
4. **The bay** at the right as dark water: no lights, a lit shoreline, the shell stopping at the water.
5. **Occlusion:**
   - No light, road string or river is drawn through opaque near cloud. Lights show only where the cloud is thin (alpha-weighted by the shell's cover).
   - Remove the bottom-centre river bar, or let the cloud cover it.
6. **Settlements:** brightness grading from each town's core outward, a few brighter main-street lines, and light sizes varied within a town (1-3 px by the core's distance). They must not read as an even sprinkle. Keep the white-blue and honey palette.
7. **Horizon:** remove the sparkle row; haze the limb into the dusk sky.

### SF3, 1:20.9, line 25 "…the start of a cognitive revolution": 5/10, FIX

**Reads as:** a lit city at night from above, white and warm lights mixed. The plan's test 13 ("warm lights appearing among the city lights") **passes**.

**Misreads:**
- **Table, Π, stool, gate, stadium, LED panel** (the city's lit area): a hard rectangle with straight sides and strict grid rows, the dark park making two legs.
- **Crack or pole** (the river): a 25 px black bar, ruler-straight through the frame, with no bridge crossing it.
- A vignette (the sea in the corner).

The plan lists "stadium" as a fail. The guide's doubt 3 says the fix is "in the world". I disagree: the look can fix most of it, below.

**Common sense:** a city on both banks with no lit bridges across its river.

**Soft:** yes. **Quiet:** yes.

**Depth and light:**
- Relief meets 6-8 %, but the land is mud-brown (#37322E). Night land from altitude reads near-black with a cool tint; brown reads as dirt.
- The upper half is empty dark hills.

**In motion:** fine (the sprites are pixel-sized, falling with distance).

**FIX:**
1. **Break the rectangle with light, not geometry.**
   - Brightness and density fall continuously from the old town's core: the outer blocks at about 40-60 % of the core's light density, the block-grid rows visible only in the core.
   - Brighter lines along the main streets and the riverside quays.
   - The park's paths lit, so the notch reads as a park.
   - Pass: "a city at night". Fail: "table", "stadium", "rectangle".
2. **The river:** lit quays on both banks, 3-5 bridges as short lines of light across it, and its colour a step above black (the night river #262A36 plus a faint sky reflection), so it reads as water between lit banks.
3. **Land:** a cool near-black night land (about #24262C to #2E2C30), keeping the 6-10 % hill shading. Not brown.
4. **Subject size:** pitch or the frame's moment within 1:20.3-1:21.0 so the city and its neighbouring towns fill at least 60 % of the frame width and the empty upper half shrinks (layout may choose).

### SF5, 1:50.6, line 32 "…when predicting the next word": 8/10, LOCK

Unchanged from v1. It reads at once, at every size. The handwriting em is about 70 px (my measure), at 6.76:1 and 7.21:1 encoded.

**Carried by the shot team:**
- v1's notes: a glint or deeper ink on "cup", the left stack cropped through a gap, secondary life in the blank lower third.
- **The handwriting is a font.** Per the motion-graphics standard, it must be revealed along its strokes in writing order, never wiped left to right.
- The 6 px "thin" arcs stay at 6 px or more on screen through the push.

### SF4, 2:05.3, line 36 "…how predicting the next word became agentic systems doing jobs": 4/10, FIX

**Reads as:** many little cartoon clouds raining gold onto a city. **Misreads:**
- **cloud emoji, cotton balls, popcorn** (the puffs);
- **quilt, tray, circuit board** (the city);
- **sea with boats, or tidal flats** (the land beyond the city): a flat featureless plain with scattered pale specks to a ruled horizon. Act 1's purple hills to the west are missing.

**The client's direction is "the token source is a literal cloud over the city."** Plan R82-1 wants "a ragged, open layer of small clouds", which is fine meteorology (a cumulus field). The fault is that each puff is a separate, crisp, uniformly lit icon of the same shape.

**Common sense:**
- The city ends in straight edges on an empty plain: a tray on a void.
- The world disagrees with SF1 (no hills or towns inland).

**Soft:** yes. **Quiet:** yes. **Depth:** fair.

**Text:** none.

**In motion:** the veils don't crawl (10 % seed flicker, measured).

**FIX:**
1. **Puffs into a cloud field (the guide's doubt 4 fix, required now).**
   - Merge neighbours into shared flat bases: one mesh per clump or cloud street, with a common dark-honey base line and heads rising from it.
   - Only the clumps' crowns are rounded; no isolated round puff under about 1/3 of a clump's size in the near half of the field.
   - Shade from one light direction: a lit side and a shade side, the shade cool mauve.
   - Puffs nearer the camera overlap and partly hide the far ones.
   - Pass at 390 px: "a layer of small clouds forming". Fail: "cotton balls", "popcorn", "emoji".
2. **City from 900 m:** facades visible on the near blocks (the camera's depression angle shows walls), roof tones in families rather than a checkerboard, and the city edge broken by suburbs, roads and trees into the land.
3. **The land beyond:** the region of SF2 and SF3 (fields, roads with lights, towns, the hills as a far ridge into the haze), not a plain with specks.
4. **The rain** stays as veils; keep only shafts whose roof is in frame (done).

---

## 4. Misread checklist (the brief's list)

| Misread | SF1 | SF6 | SF7 | SF2 | SF3 | SF5 | SF4 |
|---|---|---|---|---|---|---|---|
| crater | - | - | - | no (gaps don't read at all) | - | - | - |
| lake | - | - | - | weak (dark smudge mid-right) | - | - | - |
| sand | weak (streaks) | **yes (dust storm, dune crest)** | - | - | - | - | - |
| snow | - | - | - | weak at 390 (near billows) | - | - | - |
| quilt | - | - | - | - | - | - | **yes (city)** |
| cotton balls | - | - | - | - | - | - | **yes** |
| popcorn | - | - | - | - | - | - | **yes** |
| emoji | - | - | - | - | - | - | **yes (cloud emoji)** |
| rectangle | - | - | - | - | **yes (table / Π)** | - | weak (city tiles) |
| stadium | - | - | - | - | **yes** | - | - |
| fire | weak (honey streaks at full size) | - | - | - | - | - | - |
| curtain | **horizon hills: stage flat or curtain** | - | - | - | - | - | - |
| jellyfish | - | - | - | weak (glossy translucent rims) | - | - | weak (puffs with threads) |
| tray | - | - | - | - | - | - | **yes (city on a void)** |
| fog | no | no | - | lower right reads as mist | no | - | horizon plain |
| mesh / grid | near facade window grid (quieter) | - | - | - | **LED grid rows** | - | **city** |
| ships | no (fixed) | - | - | no | no | - | **specks on the plain read as boats** |
| other | marble; canal as a road | **news ticker; bread** | eyebrows, halo; dark caves | scratches or silk; a pole | crack or pole | - | sea or tidal flats |

---

## 5. The moving test (`frames/move/`, 20 frames at 10 fps, 0:03.0-0:04.9)

- **Surfaces: pass.** The underside and stage are static in the world. Frame-to-frame change rises smoothly (mean |ΔL| 0.037 → 0.063 per 0.1 s as the crane speeds up; no jump). The seed difference on the underside is nil. I agree with the guide.
- **Rising words: fail (new; not reported in the guide).**
  - **What happens:** words vanish and reappear between consecutive frames, and a word's text moves to another word.
  - **Example:** "late again" at (≈ 96, 177) in frame 12 of the crop `/tmp/rv2/mv_pop.png` (x 820-1100 of the 1280 frame) does not continue upward in frame 13. A larger "late again" appears instead about 200 px to the right and lower. Frames 10 → 11 show the same thing with "pharmacy".
  - **The cause** is in `sfchar.declutter`, called per frame by `moving_test.py` and `sf1_hero.py`. It is a greedy cull, re-run every frame, that drops any word overlapping a stronger one and any repeated text ("one of each word in a frame"). As the words move, the cull's winners change, so words pop in and out and labels swap.
  - **What it would fail:** G9 (a one-drawing local jump) and the client's rule that every asset moves in one continuous motion.
  - **The fix (binding for `words_gn.blend`; carried by the asset stage, but the moving test must be re-run before shots):**
    - Make the declutter temporally coherent. Decide overlaps and repeats once per word over its whole life (at spawn, along its known path), or resolve a conflict by a fade of at least 0.3 s.
    - A word's text never changes during its life.
    - The same applies to motes dropped for overlapping a word.
- **Small-glyph flicker.** The measured flicker is 39 % of the words' contrast at 16 spp and 23 % at 32 spp. A 23 % twinkle on 12 px words is still visible on a dark sky. Render the rising words and motes as their own view layer at 64 spp (13 %; the layer is small, so the cost is a fraction of 32 s) and composite them. This is cheaper than 32 spp on the whole frame for 465 frames.

## 6. Render settings and projection

**The decisions are sound:**
- emission-only pre-lit stage;
- no volumes;
- static heightfields built once per shot, with per-vertex patterns (that is what kills swimming);
- Standard view transform (the hex values hold);
- the denoiser off for shots (the seed tests show OIDN doesn't reduce moving flicker and costs 7-8 s).

**Claims to correct or qualify:**
- **The 16 spp, denoiser-off frame time** is measured only for SF2 (17.4 s) and SF4 (10.4 s). The other five are their OIDN time minus an assumed 7.5 s. The 32 spp, denoiser-off times are measured for all seven (`shot_settings_times.json`: mean 19.9 s; SF2 38.1 s). So the "10.1 s mean, 12.2-16.1 h" projection is part estimate. Re-time all seven at 16 spp with the denoiser off before the stage-5 test shot.
- **SF2 is over the 25 s budget** at both 16 spp with OIDN (25.7 s) and 32 spp without the denoiser (38.1 s). Only 16 spp without the denoiser is under (17.4 s). Region shots (C8-C10, about 1:07-1:25) must stay at 16 spp.
- **Motion blur is not in any figure.** The rain's drawn smear is excluded, but the camera moves fast in C8-C10 and C15. Measure it in the stage-5 test shot, as the guide says.
- **The moving test was encoded at 1280x720 and 10 fps.** That's fine for surfaces. The word-pop fault and the flicker need a 30 fps, 1080p re-test.
- **The +22 % re-sync overhead** is measured on SF1's scene (the cheapest heightfield). SF2's 20,000 sprites and 550k-vertex heads may re-sync slower; measure it on one region frame.

## 7. Against the client's direction and gate

| Client point | Status |
|---|---|
| Soft look, not sharp | **Pass**, all frames. |
| City reads as a skyline with soft building edges, not a sea of windows | SF1: pass at a glance (buildings; the window grid quieter), though the far skyline is still a flat band (carried). SF4: **fail** (quilt / tray). SF3: **fail** (table / LED grid). |
| Background a quiet stage that never competes | SF1: near block too light (carried). SF2: **fail** (the near billows are the brightest, busiest area). SF5, SF6, SF7: pass. |
| Token source a literal cloud over the city | SF1: **pass** (cloudy sky). SF6: cloud or dust storm (**fix**). SF2: the cloud doesn't read over the land (**fix**). SF4: many emoji clouds (**fix**). |
| Must-read text em ≥ 63, title-safe, ≥ 4.5:1, no halo or patch | **Pass** everywhere (lowest: SF7 "Quay Diner" 6.28:1; SF6 69.2 px). SF6's strip is a designed band, not a patch, but reads as a ticker (fix 3). |
| At most 1 % randomness | Placement is seeded and structured. SF2's even dot sprinkle and SF3's uniform grid rows read as pattern, not intent (fixes SF2-6 and SF3-1). |
| Every asset moves in one continuous motion | **Fail in the moving test:** words pop and swap labels (section 5). |
| Common sense (what is lit, what goes where) | **Fail:** SF7's rings pass through the wall and its lit rooms are darker than unlit shops; SF2's lights show through opaque cloud; SF3 has no bridges; SF4's city sits on a void with no hills or towns inland. |

## 8. Exact work before the look locks

**Must change in the style frames** (re-render and re-test cold at 1920, 480 and 390 px):
- SF6: fixes 1-4.
- SF2: fixes 1-7.
- SF3: fixes 1-4.
- SF4: fixes 1-3.
- SF7: fixes 1-3.
- The word declutter made coherent, and the moving test re-run at 30 fps, 1080p, covering both words and motes.

**Carried by layout and the asset stage (listed so they aren't lost):**
- SF1 notes 1-6.
- SF5's notes.
- SF6's crown height (a tilt).
- SF7 note 4: figures, plus **one figure design sheet reviewed cold before `her_block.blend`**.
- The 64 spp words layer.
- Re-timing at the shot settings, motion blur and region re-sync measured in the stage-5 test shot.

**Not framed and still owed** (as v1 listed; the guide's §8 agrees):
- the funnel walls and the break's rim (item 15; should take SF2's fixed near-cloud shading);
- the valley's puffs (item 16; should take SF4's fixed clumps);
- the newborn cloud from wisps (§7 test 11);
- the power station's current at street scale.

None blocks the lock if SF2 and SF4 are fixed, because these reuse their looks.

When the five frames above are redone, a fresh reviewer should re-run the cold read on SF6, SF2, SF3, SF4 and SF7 only. SF1 and SF5 stay locked.
