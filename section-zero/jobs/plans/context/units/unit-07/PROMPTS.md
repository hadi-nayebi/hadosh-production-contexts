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
