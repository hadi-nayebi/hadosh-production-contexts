# Unit 7 — image prompts v1 (Ravi subagent, 2026-12-13 ~01:20 EST, row 8554 UPDF-MATCH-U07)

Recipe = Unit 6 v1 recipe (../unit-06/PROMPTS.md ← Unit 5 ← … ← Unit 1 approved). Each prompt is written here BEFORE its call.
Film panels: the frame from OUR staging player (placeholder caption nodes removed, /tmp/u07/nocap scratch) is the only image input.
NEW VISUAL panels (Hadi 2026-12-13 00:23, UNIT.md § 80% GATE): the base is composed BY CODE (newvis_u07.py) from our own staging
frames, our film's assets (computer void, ceramic props, '?' chip, Unit 6 B064 frame) and the geometry of ChatGPT's intake
home_space.py / purpose_return.py; every word is placed by code and restored pixel-exact after grading (restore boxes), so the
generator never letters anything.

## A0 — prop: stone cottage ceramic (new asset proposal; the film only has timber-cabin + stone-manor ceramics)
Inputs: assets/computer/b066/stone-manor.png (style reference), assets/computer/b066/timber-cabin.png (style reference).
> "Make a small one-storey stone cottage as a glossy ceramic figurine in exactly the same style, glaze, lighting and colours as these two ceramic houses (pale cream stone blocks, dark teal glazed roof tiles and door, small square teal windows): same size as the timber cabin, a low cottage with one chimney, front door in the middle, one window each side. Single object, plain white background, three-quarter front view like the cabin, no text."

## TEMPLATE (T) for the comic restyle (same as Unit 6, verbatim)
"Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean ink outlines, flat cel shading with two or three tone steps). Keep EVERYTHING in the same place, same camera angle, same composition: {PROPS}. Do not add, remove or move any object. Do not add any new text, letters, numbers, captions, speech balloons or sound effects; any word label already in the frame stays exactly where it is, same size. Not newspaper style, no halftone dots, no stippled vignette, no hatching, no stars, no sparkles, no extra glow. Same 16:9 framing. Keep the frame's own dark lighting and colours exactly: the background stays a near-black deep-navy empty void with only the frame's own faint haze (flat dark tones, no added texture, bands or objects), every arrow keeps its own colour and thin width, arrowheads stay small, and the soft glow stays as small and dim as in the frame. Size lock: every arrow, label and boat keeps exactly the frame's size and position (do not zoom in, crop or enlarge; the empty dark margins stay as wide as in the frame)."

Per-panel PROPS strings are appended below before each call.

## NEW VISUAL panels — input = groundtruth/v1/nocap_p/pNN.jpg (code base, newvis_u07.py); prompt = T with PROPS below. Output comic_v1/u07-sNN-v1.
## s03 (P03, B067 s1-2)
> PROPS = "on the left two small glossy ceramic houses stacked: a stone cottage on top labelled 'stone cottage' and a log timber cabin below labelled 'timber cabin', each with a thin grey leader line to the map; in the middle a flat star of thirteen thin cream arrows from one small glowing yellow centre point, two of them (pointing left, almost on top of each other) bright with a soft warm glow, the other eleven dim; a thin grey horizontal axis to the right with the word 'floor area' and a thin grey vertical axis up with the word 'age'"
## s04 (P04, B067 s3)
> PROPS = s03 props plus "a small dark rounded square chip with a white '?' just left of the word 'age'"
## s05 (P05, B068 s1)
> PROPS = "the same thirteen thin cream arrows from one small glowing point, now lying on a faint tilted see-through floor plane seen from above at an angle (perspective), the floor axes labelled 'floor area' and 'age'; a thin pale grey third axis arrow rising straight up from the centre, solid for its lower part and dashed above, with the word 'material' at its top"
## s07 (P07, B068.1 s1)
> PROPS = "a tilted see-through floor plane with thirteen thin arrows from one small glowing centre, coloured by material (orange-tan, pink, pale teal), most of them dim; two arrows bright with a warm glow, one pointing up-left above the floor, one pointing down-left below it, with a thin white dashed double-headed arrow between their tips; on the left two small glossy ceramic houses: a log timber cabin labelled 'timber cabin' at the top and a stone cottage labelled 'stone cottage' below, each with a thin grey leader line; floor axis words 'floor area' and 'age'"
## s08 (P08, B068.1 s2)
> PROPS = "three faint stacked see-through tilted planes (top tinted orange, middle pink, bottom teal) with thirteen thin arrows from one small glowing centre: orange-tan arrows rising into the top plane, pink arrows in the middle plane, pale teal arrows dropping to the bottom plane; the words 'wood', 'brick', 'stone' at the right, each with a thin grey leader line; the word 'floor area' on the middle plane"
## s09 (P09, B071)
> PROPS = "a fan of thick arrows from one small glowing point at the lower left: a thick yellow arrow steeply up-right to the word 'house' at the top left, with a tight bundle of thin yellow arrows and faint short yellow dashes converging into its tip; a bundle of long blue, yellow, white-pink, pink and green arrows nearly flat to the right; the word 'houseboat' at the right and 'boatness' at the lower right, each with a thin leader; a short white dashed step between the white-pink and yellow arrow tips"
## s10 (P10, B076 s1)
> PROPS = "close view of the tip of a house arrow in a dark void: one thick yellow arrow coming up from the lower left edge ending at a small white dot just right of centre, with thirteen thin arrows ending around it in three small bundles, orange-tan on the left, pink above, pale teal on the right, each bundle with a faint soft tinted haze; the white word 'house' at the upper right with a thin grey leader to the dot"
## s11 (P11, B076 s2)
> PROPS = s09 props without the converging dashes, plus "three tiny coloured step arrows (orange-tan, pink, pale teal) branching off the house arrow tip, and at the glowing origin three short dashed arrows of the same colours pointing left and up-left, labelled 'wood', 'brick', 'stone', with two very faint dashed copies between tip and origin showing them sliding back"
## s13 (P13, B073 s3)
> PROPS = "a fan of thick arrows from one small glowing point at the lower left: a single yellow arrow steeply up-right to the word 'house' at the top left; a bundle of long blue, yellow, white-pink, pink and green arrows nearly flat to the right; the words 'houseboat' at the right and 'boatness' at the lower right with thin leaders; a short white dashed step at the yellow tip; three short coloured dashed step arrows: a blue one up from the blue tip labelled 'patrol', a pink one down from the pink tips labelled 'sport', a green one down-right from the green tip labelled 'transport'"
## s14 (P14, B075.1)
> PROPS = s13 props plus "soft coloured haze around each group of tips (blue, salmon-yellow, pink, green) and the salmon word 'home' just right of the yellow tip"
## s15 (P15, B072)
> PROPS = "a fan of thick arrows from one brightly glowing point at the lower left: a thick yellow arrow up-right to 'house' with thin orange-tan, pink and teal arrows bunched at its tip and three tiny coloured steps; a bundle of long blue, yellow, white-pink, pink and green arrows nearly flat to the right with three small coloured dashed steps at their tips; two faint white dashed lines running back along the house arrow and the bundle to the glowing origin; words 'house', 'houseboat', 'boatness' with thin leaders"
## s16 (P16, B078)
> PROPS = "a star of thirteen thick coloured arrows from one small glowing point at the picture centre, each with its small coloured word at its tip: 'boat', 'house', 'brick', 'wood', 'stone', 'patrol', 'sport', 'transport', 'home', 'floor area', 'size', 'age', 'speed'; the three arrows 'size', 'age', 'speed' at the bottom slightly brighter with a soft glow at their tips"
## s17 (P17, B081 s1-2)
> PROPS = s16 props, but the 'wood' and 'stone' arrows have swung close together on the left with faint dashed ghosts where they were, a soft green haze around them and the green word 'nature' beside them"
## s18 (P18, B081 s3-4)
> PROPS = "the same star of thirteen labelled coloured arrows, now partly regrouped: 'wood' and 'stone' together on the left in a soft green haze with the word 'nature'; 'boat', 'house', 'brick' together at the upper right in a soft warm haze with the words 'things people make'; 'size', 'age', 'speed' together at the bottom in a soft lavender haze with the words 'how we describe'; faint dashed ghosts where moved arrows were"
## s19 (P19, B082)
> PROPS = s18 props plus "'patrol', 'sport', 'transport' together at the lower right in a soft blue haze with the words 'things people do'"
## s20 (P20, B079)
> PROPS = "a star of thirteen thick coloured arrows from one small glowing point at the picture centre, grouped by direction, each with its small coloured word at its tip ('boat', 'house', 'brick', 'home', 'wood', 'stone', 'floor area', 'size', 'age', 'speed', 'patrol', 'sport', 'transport'), with many very faint thin grey ghost arrows between them showing room for many more"
## film panels (P01, P02, P06) — PROPS written after the frames are inspected (below).

## Retries v1b (written before the calls): s11 (dropped the thin house-tip bundle + houseboat leader), s17 (added an extra green blob at far left), s20 (enlarged the labels = size-lock breach). Same prompts as above + this suffix:
> " Strict: copy every arrow, every small word and every leader line exactly as in the frame, same small word size; add no clouds or blobs; haze only as faint as in the frame."
## s12 (P12, B073 s1-2) — written before the call; input groundtruth/v1/nocap_p/p12.jpg (B064 frame of our film + code-brightened houseboat step)
> PROPS = "a fan of thick arrows from one small glowing point at the lower left: a thick yellow arrow steeply up-right to the word 'house' at the top left; a bundle of long blue, yellow, white-pink, pink and green arrows nearly flat to the right; the word 'houseboat' at the right and 'boatness' at the lower right, each with a thin leader; a short bright white dashed step with a small arrowhead from the white-pink arrow tip up to the yellow arrow tip, with a small soft glow at both ends" + Strict suffix (v1b).
## Film panels — PROPS written 08:05 UTC after viewing frames 13068/13167/13452 (staging nocap scratch, make_nocap_tree.sh), before the calls. Input groundtruth/v1/nocap_p/pNN.jpg, prompt = T with PROPS + Strict suffix (v1b).
## s01 (P01, B066 s1)
> PROPS = "a small timber log-cabin ceramic at the left with the small text 'timber cabin / 48 sq m, 75 yr' under it; a stone manor ceramic at the top centre with the small text 'stone manor / 284 sq m, 135 yr' under it; between them a fan of about thirteen thin cream arrows radiating from one small point"
## s02 (P02, B066 s2)
> PROPS = s01 props plus "a thin grey vertical axis line labelled 'age' above the fan and a thin grey horizontal axis line labelled 'floor area' to its right"
## s06 (P06, B068 s1-2)
> PROPS = "a fan of thin arrows from one small point with thin grey axis lines labelled 'age' (up) and 'floor area' (right); the arrows coloured by material: pale teal arrows, pink arrows and tan arrows, with the small coloured words 'stone', 'brick' and 'wood' at their tips; a small dark rounded square chip with a '?' at the upper left of the 'age' label"
## Retries v1c (08:15 UTC, written before the calls): s16–s20 regenerated because their bases changed: the star was scaled 0.80 and moved down 60 px (newvis_u07.py OC/KS), so the balloons get a clear top band. Same PROPS as s16–s20 above + the Strict suffix.
> v1c wording change: 'at the picture centre' -> 'in the lower middle of the picture' (the star moved down).
## Retry v1d (08:30 UTC, written before the calls): s16 and s20 v1c aligned badly (align 0.38 / 0.30; doubled smeared arrows after regrade). Same v1c prompt + suffix: " Do not shift, rotate or redraw the star: trace it in place, one outline per arrow."
> P16 result: v1d still doubled every arrow (align 0.28). P16 ships as the code-built NEW VISUAL base without the comic restyle (panel_plan '16': 'code'); comic counted 19/20.

## v2 (2026-12-13 ~04:00–05:00 EST) — no image-generator calls
All v2 redraws (P1–P8, P16–P20) are real 3D Cycles renders from seeded data (spec_u07_v2.py, spec_concept_u07_v2.py, blender_u07_v2.py),
composited with our own film props/labels (compose_u07_v2.py). No prompts were sent to any image generator in v2. The A0 stone-cottage prop
from v1 is reused as-is (generated, not a film asset — flagged).
P9–P15 also redrawn as Blender 3D renders (spec_b064_u07_v2.py), no generator calls.

## v3 (2026-12-13 ~10:20–10:55 EST, written BEFORE the v3 renders) — no image-generator calls
Why: fresh_check_v2d.md risks 1–2: P1–P6 one head ~50% hidden under a bright shaft; arrows emission-only (L-522) read flat; homes bundle
opened mostly to one side like a wide fan (Hadi 03:47: no 2D fans, real 3D).
- Homes local space P1–P8: spec_u07_v3.py (same data, cottage = cabin 48 m² / 75 yr, same equation family):
  d_i = cos θ_i F + sin θ_i (cos φ_i U + sin φ_i V) — V no longer squashed (v2 0.75) so the space opens a full circle round F;
  θ_i = 30° + 80°·rank(floor area)/12 (v2 22°+46°): big homes lean past side-on, the space opens round the origin, not one way;
  φ_i = 360°·rank(age)/13 + offset_i (h=0, |offset| ≤ 24°) · φ_i = material sector + 30°·(age rank in material − centre) + offset_i (h=1, ≤ 14°).
  Offsets, lengths (1.35–2.0) and camera orbits fitted by opt_u07_v3.py (seeded rng 7307/11/12) on the exact projected Blender geometry
  (geom_u07_v3.py): every head ≥ 25 px (P1–P6) / ≥ 15.8 px (P7–P8) clear of every foreign shaft edge and head, all heads in frame, no
  arrow within 40° of the view ray, max angular gap of tips round the origin 82° (all-round; v2 was one-sided). Saved in chk_u07_v3.json.
  Bundle still arrives along F from the shared far origin and bends near the local origin (cubic Bezier, tangent-continuous).
- Material: blender_u07_v3.py = v2 geometry code + Principled BSDF in the arrow colour (roughness 0.32, coat 0.35) + weak same-colour
  emission (0.15× v2) for the film glow; warm key area light upper-left-front, cool rim behind, faint fill (camera-relative); smooth tubes
  (bevel res 6) and 32-segment smooth cones. Origin halo stays emissive. Fog-glow bloom unchanged.
- P9–P20: same v2 geometry (render_v2/rNN.json), re-rendered lit (render_u07_v3.sh). Composite: compose_u07_v3.py (= v2 compositor,
  reads render_v3). Every render through tools/render_slot.sh, one panel per call, timeout 1800 s, one retry, never dropped.
### v3b (2026-12-13 ~16:15 EST, written BEFORE re-rendering P7/P8) — after fresh_check_v3.md (18/2: P7/P8 one-sided 0.42, brick/stone mixed)
- P7: split marker removed (it crossed the origin and shafts after the re-fit); cabin prop lifted 58 px.
- After B068.1 only (P7, P8): theta narrows to th0b + th1b·rank(floor area)/12 (fitted) so the material sector decides direction; sector
  angles, in-material spread and per-home offsets (±10°) and the P7/P8 camera re-fitted by opt1_u07_v3.py (seeded rng 9307) on the exact
  projected geometry: one-sidedness |mean unit(tip−origin)| 0.142 (was 0.42), each material one screen cluster (spread ≤ 67°), 0 tips
  nearer another material's centre, heads ≥ 22 px clear, view ≥ 64°, cabin–cottage 477 px apart. P1–P6 unchanged (h=0 parameters untouched).
