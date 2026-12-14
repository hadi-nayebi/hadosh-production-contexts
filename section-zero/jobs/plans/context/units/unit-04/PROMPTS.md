# Unit 4 — comic panel prompts v1 (Ravi subagent, 2026-12-12 ~21:50 EST, row UPDF-MATCH-U04)

Recipe = Unit 3 v1 recipe (../unit-03/PROMPTS.md ← Unit 2 ← Unit 1 approved): the frame from OUR player (groundtruth/v1/pNN.jpg, staging measurement scene work/u04-staging) is the ONLY image input; template verbatim + exact prop list with quoted on-screen text. Written here BEFORE each call. Output comic_v1/.
v1 change vs Unit 3: the scene is now the low 3D tabletop camera with a blurred window (ARC-4), so the template pins the blur, the floating teal-blue grid, the orange-brown speedboat arrow and the 13 cream name tags.
Skeleton captions: frames p13, p17, p18 carry a white placeholder caption (the beat's own words) over the middle of the picture and a tiny grey skeleton tag top-left; these are NOT part of the picture (B044/B047/B048 skeleton layer). The prompt asks for that middle space to stay clear; the words are lettered by code as the balloon. p11/p12 (B043) are black caption cards: not generated, see below.

TEMPLATE (T) = "Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean black ink outlines, flat cel shading with two or three tone steps, warm palette kept). Keep EVERYTHING in the same place, same camera angle, same composition: {PROPS}. Do not add, remove or move any object. Do not add any other text, labels, captions, speech balloons or sound effects; the only words allowed are the ones quoted above, spelled exactly and in the same lettering style and place. Not newspaper style, no halftone dots, no stippled vignette, no hatching that looks like writing. Same 16:9 framing. Keep the frame's own warm lighting, brightness and colours exactly: the reddish-brown wood grain of the table, the softly blurred window, shelf and vase background stays soft and out of focus (simplified into flat soft shapes, never sharpened into detail), the tray's single smooth pale-green ceramic rim with one inner lip and its pale grey-beige floor, every grid line, axis and arrow in its own colour (teal-green stays teal-green, the speedboat's orange-brown arrow stays orange-brown, never black). The boats stay small ceramic toy figures with a tight soft shadow."

## P01
> REJECTED: v1 first call REJECTED: invented a shelf with pots across the top (frame top = table wood); call u04-p01-v1b
> T with PROPS = "the camera looks down at the tray from high above at an angle; the tray floor has a faint square grid with a thin teal-green horizontal axis labelled in handwriting "Size" at its right end and a thin teal-green vertical axis labelled "History" at its top; a small brown-and-white speedboat at lower centre-left and a teal-and-cream houseboat at right; a thin orange-brown arrow from the axes' crossing to the speedboat; a cream readout card below the speedboat reading "[6, 2]"; a red-brown book at far left edge and a cream card with a leaf and a key at left; the whole top strip of the picture is the same reddish-brown wooden table surface continuing beyond the tray (no shelf, wall, window or pots anywhere in the picture)"

## P02
> REJECTED first call: v1 first call REJECTED: grid drawn higher (up in the window area) and the houseboat lifted off the tray; prop list pins grid height + boats resting; call u04-p02-v1b
> T with PROPS = "low camera close to the table top; the square teal-blue grid has lifted only slightly off the tray and floats as a thin flat wireframe sheet low over the back half of the tray, at the height of the boats, crossing just behind them (it does NOT rise up into the window area); under and through it on the tray the small brown-and-white speedboat at left and the teal-and-cream houseboat with four round blue portholes at centre-right, both resting on the tray at the same height as in the frame; a short teal-green vertical axis stands at the centre of the tray; a cream readout card at lower left reading "[6, 2, 0]"; a red-brown closed book lying flat at left on the table just behind the tray and a cream card with a leaf and a key beside it; the window background behind is strongly blurred"

## P03
> T with PROPS = "low camera; the thin teal-blue wireframe grid floats high above the tray across the upper middle of the picture; the small brown-and-white speedboat floats above the grid at upper left with a cream readout card under it reading "[6, 2, 3]"; the teal-and-cream houseboat with four round blue portholes floats just below the grid at centre; thin teal-green and orange-brown guide lines join them to a vertical teal-green axis that stands up from the middle of the tray; handwritten "SPEED" with a small up arrow beside the axis just above the tray; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it; empty tray floor below"

## P04
> REJECTED: v1 first call (media-generation-u04-p04-v1-0-ea91…) REJECTED: my prop list said the houseboat "sits low near the tray", the generator moved it onto the tray floor; frame has it mid-air above SPEED. Prop list corrected, regenerated as u04-p04-v1b. | v1b REJECTED: background turned into sharp ink line-art window/vase/stool; call u04-p04-v1c
> T with PROPS = "low camera; the thin teal-blue wireframe grid floats across the upper middle; the small brown-and-white speedboat high at the top left, above the grid; a long orange-brown line runs from it right and then straight down through the grid along a vertical teal-green axis; the teal-and-cream houseboat with four round blue portholes floats in mid-air at the centre of the picture, below the grid, just above the handwritten word "SPEED" with a small up arrow; the tray floor below it is empty except for a dashed orange line dropping to a small orange ring on the tray floor; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it; the window, shelf, vase and stool behind stay a soft out-of-focus warm blur exactly like the frame, with NO ink outlines on them at all (only the grid, lines, boats, tray, book and card get ink lines)"

## P05
> T with PROPS = "low camera; the thin teal-blue wireframe grid floats across the upper middle; the small brown-and-white speedboat at the very top left edge, high above the grid; a long orange-brown line and a dashed orange line run straight down from near it through the grid to a small orange ring mark on the tray floor beside the vertical teal-green axis; the teal-and-cream houseboat with four round blue portholes floats in mid-air at the centre of the picture, below the grid, just above the handwritten word "SPEED" with a small up arrow; the tray floor below it is empty except for that ring; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it"

## P06
> T with PROPS = "low camera; the thin teal-blue wireframe grid floats across the upper middle; the small brown-and-white speedboat at the very top left edge, high above the grid; a long orange-brown line runs from it down through the grid along the vertical teal-green axis to the tray; the teal-and-cream houseboat with four round blue portholes floats in mid-air at the centre of the picture, below the grid, just above the handwritten word "SPEED" with a small up arrow; the tray floor below it is empty; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it"

## P07
> T with PROPS = "low camera; the boats and grid are gone; above the middle of the tray a flower of teal-green arrows fans out from one point, one arrow orange-brown, each ending at a small cream name tag; tags read "speedboat", "runabout", "hovercraft", "yacht", "trireme", "longship", "galleon", "carrack", "kayak", "canoe", "coracle", "houseboat"; one vertical teal-green axis stands from the tray up through the flower's centre; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it"

## P08
> REJECTED first call: v1 first call REJECTED: the photo interior background was redrawn as a sharp sketched room (frame: blurred); prop list adds the blur rule; call u04-p08-v1b
> T with PROPS = "a large cream-bordered instant photograph fills most of the picture, slightly inset with the blurred room still visible around its edges; inside the photo, exactly as in the frame: the flower of teal-green arrows with cream name tags "runabout", "hovercraft", "yacht", "trireme", "longship", "galleon", "carrack", "kayak", "canoe", "coracle", "cutter", the tray with its square grid floor below and the teal-and-cream houseboat with four round portholes on the tray, the red-brown book at left; INSIDE the photograph the window and room behind the arrows stay just as soft, blurred and warm as in the frame, no sharp window bars, no drawn vase, no outlines on the background; behind the photo at top the edge of a faded "speedboat" tag"

## P09
> T with PROPS = "a flower of 13 teal-green arrows fanning out from one point above the middle of the tray, each ending at a small cream name tag; tags read "speedboat", "runabout", "hovercraft", "yacht", "trireme", "longship", "galleon", "carrack", "kayak", "canoe", "coracle", "houseboat", "cutter"; one vertical teal-green axis stands from the tray up through the flower's centre; one arrow is orange-brown; a small cream-bordered photograph of the same arrow flower sits at the lower right of the tray; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it"

## P10
> REJECTED first call: v1 first call REJECTED (dim state lost: all 13 tags drawn strong); prop list rewritten, call u04-p10-v1b
> T with PROPS = "a flower of 13 arrows fanning out from one point above the middle of the tray, each ending at a small name tag, each word appearing exactly once: "speedboat", "runabout", "hovercraft", "yacht", "trireme", "longship", "galleon", "carrack", "kayak", "canoe", "coracle", "houseboat", "cutter"; ELEVEN of the arrows and their tags are washed out and ghostly, almost transparent (about one quarter strength, pale grey-green lines, tags pale with faint grey words, the blurred room showing through them); ONLY two stay strong: the bold dark-green arrow running down to the light-green tag "houseboat" and the bold dark-green arrow to the light-green tag "cutter", side by side at the bottom left; one vertical teal-green axis from the tray up through the flower's centre; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it"

## P11
> NOT GENERATED: the frame is a skeleton caption card on black (B043 has no picture yet); panel = the frame itself with its placeholder caption masked, balloon lettered by code

## P12
> NOT GENERATED: the frame is a skeleton caption card on black (B043 has no picture yet); panel = the frame itself with its placeholder caption masked, balloon lettered by code

## P13
> NOT GENERATED: picture identical to P10 frame (differs only by the white skeleton placeholder caption + grey skeleton tag, mean |Δ| ≈2.2/255 on 2.2–2.8% of pixels, inside the caption box); panel reuses the P10 comic; balloon = locked words by code

## P14
> REJECTED: v1 first call REJECTED (dim state lost: all 13 tags drawn strong; duplicate "carrack" tag + invented ship icon); prop list rewritten, call u04-p14-v1b | v1b REJECTED: background turned into sharp ink line-art window/vase/stool and an extra arrowhead on cutter; prop list adds no-outline-on-background; call u04-p14-v1c
> T with PROPS = "a flower of 13 arrows fanning out from one point above the middle of the tray, each ending at a small name tag, each word appearing exactly once: "speedboat", "runabout", "hovercraft", "yacht", "trireme", "longship", "galleon", "carrack", "kayak", "canoe", "coracle", "houseboat", "cutter"; ELEVEN of the arrows and their tags are washed out and ghostly, almost transparent (about one quarter strength, pale grey-green lines, tags pale with faint grey words, the blurred room showing through them); ONLY two stay strong: the bold dark-green arrow running down to the light-green tag "houseboat" and the bold dark-green arrow to the light-green tag "cutter", side by side at the bottom left; one vertical teal-green axis from the tray up through the flower's centre; below the two green tags on the tray the handwritten dark green words "[ size, history, speed ]"; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it; no ships, pictures or extra tags anywhere; the window, shelf, vase and stool behind stay a soft out-of-focus warm blur exactly like the frame, with NO ink outlines on them at all (only the arrows, tags, tray, book and card get ink lines); the cutter arrow ends at its tag with no extra arrowhead"

## P15
> NOT GENERATED: picture identical to P14 frame (pixel-identical, mean |Δ| 0.00); panel reuses the P14 comic; balloon = locked words by code

## P16
> NOT GENERATED: picture identical to P14 frame (pixel-identical, mean |Δ| 0.00); panel reuses the P14 comic; balloon = locked words by code

## P17
> NOT GENERATED: picture identical to P14 frame (differs only by the white skeleton placeholder caption + grey skeleton tag, mean |Δ| ≈2.2/255 on 2.2–2.8% of pixels, inside the caption box); panel reuses the P14 comic; balloon = locked words by code

## P18
> NOT GENERATED: picture identical to P10 frame (differs only by the white skeleton placeholder caption + grey skeleton tag, mean |Δ| ≈2.2/255 on 2.2–2.8% of pixels, inside the caption box); panel reuses the P10 comic; balloon = locked words by code

## P08 (v1c, frame 279.33 s)
> P8 frame moved from the 278.6 s peak (snapshot fills the frame: no still background left for a balloon; kept as groundtruth/v1/p08_peak.jpg and described) to 279.33 s, the print shrinking to its keepsake place, inside the B040 spoken window 278.0-279.94; call u04-p08-v1c
> T with PROPS = "a flower of 13 teal-green arrows fanning out from one point above the middle of the tray, each ending at a small cream name tag; tags read "speedboat", "runabout", "hovercraft", "yacht", "trireme", "longship", "galleon", "carrack", "kayak", "canoe", "coracle", "houseboat", "cutter"; one vertical teal-green axis stands from the tray up through the flower's centre; one arrow is orange-brown; a cream-bordered photograph of the same arrow flower (its picture softly blurred, its tiny tags unreadable) sits at the lower right, overlapping the tray's right end, a little larger than a playing card; a red-brown closed book lying flat at left on the table and a cream card with a leaf and a key beside it; the window, shelf, vase and stool behind stay a soft out-of-focus warm blur exactly like the frame, with NO ink outlines on them at all"

# v3 — NEW VISUALS for the 80% gate (Ravi subagent, 2026-12-13 ~00:40 EST, row UPDF-MATCH-U04)
Hadi 00:23 rule (UNIT.md § 80% GATE = ACTUAL VISUALS): every panel needs an actual visual. Where our film shows a black card (B043), or a picture that does not move/teach (B044–B047 reuse the frozen flower), or never enters the computer (B048), a NEW panel is created in Unit 4's established comic look, extended from our own comic panels (panels_v2/p10 = flower, houseboat+cutter strong; panels_v2/p14 = same + bracket), toy boats as in P2–P6, walkthrough steps 5–6 (hadi-chat 2026-12-11 13:52: "argue with their similarities"; "step inside the computer so we zoom in the point"). Labelled in the PDF: NEW VISUAL (not yet in film). Canvas = the panel image named; written BEFORE each call. Output comic_v3/.
E4 = "Edit this comic-book panel, keeping its exact comic style and everything not named below: clean black ink outlines, flat cel shading, warm palette, the soft out-of-focus warm window blur behind with no ink lines on it, the reddish-brown wooden table, the pale-green ceramic tray with its pale grey-beige floor, the washed-out ghost arrows and tags, the two strong dark-green arrows to the light-green tags \"houseboat\" and \"cutter\", the red-brown book and the leaf-and-key card at left, same camera and 16:9 framing. Change only this: {CHANGE}. Do not add any other text, labels, captions, speech balloons or sound effects. Not newspaper style, no halftone dots."

## N11 (P11, B043 "This cutter patrols the coast.") canvas panels_v2/p10.jpg
> E4 with CHANGE = "on the tray floor, below and right of the \"cutter\" tag, add a small ceramic toy patrol cutter (white hull with a thin blue stripe, small grey wheelhouse with a short mast), the same toy-figure scale and tight soft shadow as the ceramic boats earlier in this film, gliding along the tray's front rim as if patrolling a coastline, with a thin curved pale wake line behind it; the small ceramic teal-and-cream houseboat with four round blue portholes rests a little to its left on the tray"

## N12 (P12, B043 "…close to the houseboat in size, history, and speed.") canvas panels_v2/p10.jpg
> E4 with CHANGE = "on the tray floor directly below the two green tags, the small ceramic teal-and-cream houseboat (four round blue portholes) and a small white-and-blue ceramic patrol cutter with a grey wheelhouse sit side by side, almost the same length, each joined by a thin dashed dark-green line up to its own tag; the two strong dark-green arrows run almost parallel, their tips close together, with a small soft green glow where the two arrowheads nearly touch"

## N13 (P13, B044 "…designed to be a home. Where does that purpose show up?") canvas panels_v2/p10.jpg
> E4 with CHANGE = "on the tray below the two green tags, the small ceramic teal-and-cream houseboat is shown as a home: its four round portholes glow warm yellow like lit windows, a tiny potted green plant and a small chimney pipe with a thin wisp of smoke on its roof, a tiny washing line with two cloths on deck; beside it the plain small white-and-blue ceramic patrol cutter with a grey wheelhouse and none of those details; the two strong arrows above them stay exactly as they are, side by side"

## N14 (P14, B045 "Move it this way, and its size changes. This way changes its history.") canvas panels_v2/p14.jpg
> E4 with CHANGE = "the small ceramic teal-and-cream houseboat rests at the centre of the tray floor; two thin teal-green arrows are drawn on the tray floor from it like handwriting: one pointing right with the handwritten word \"Size\" at its tip, one pointing back away from the camera with the handwritten word \"History\" at its tip; along each arrow a faint see-through ghost copy of the same houseboat slid a short way along it, with short motion streaks; the handwritten bracket \"[ size, history, speed ]\" stays below the green tags"

## N15 (P15, B045 "Lift it, and its speed changes.") canvas panels_v2/p14.jpg
> E4 with CHANGE = "the small ceramic teal-and-cream houseboat is lifted straight up into the air above the centre of the tray, hovering, with a dashed teal-green vertical line from it down to a small ring mark on the tray floor where it stood, a faint see-through ghost copy of the houseboat still sitting on the ring, short upward motion streaks under it, and the handwritten word \"SPEED\" with a small up arrow beside the vertical line; the handwritten bracket \"[ size, history, speed ]\" stays below the green tags"

## N16 (P16, B046 "…we'd need a fourth number.") canvas panels_v2/p14.jpg
> E4 with CHANGE = "at the centre of the tray three thin teal-green arrows meet at one corner point at right angles like the corner of a box: one along the tray to the right, one along the tray going back, one straight up; the small ceramic teal-and-cream houseboat sits at that corner; the handwritten dark green bracket below the green tags now reads \"[ size, history, speed, ? ]\" with the question mark in orange"

## N17 (P17, B047 "Where could its arrow go? There's no direction left in this room that's perpendicular to all three.") canvas panels_v2/p14.jpg
> E4 with CHANGE = "at the centre of the tray three thin teal-green arrows meet at one corner point at right angles like the corner of a box (one along the tray to the right, one along the tray going back, one straight up), each pair marked with a tiny square right-angle tick at the corner; three faint dashed orange trial arrows start from the same corner and point between the axes, each leaning at a slant and fading out, none of them at a right angle to all three; the handwritten bracket below still reads \"[ size, history, speed ]\""

## N18 (P18, B048 "Let's step inside the computer and look at our map another way.") canvas panels_v2/p10.jpg
> E4 with CHANGE = "the camera pushes in toward the crossing point of the arrow flower: at that crossing point a round opening has appeared, about one third of the picture high, with a soft glowing pale-green rim, and through it you see a near-black deep-navy empty void with one tiny pale-green glowing dot in its middle; the table, tray, arrows and blurred room around the opening are slightly motion-blurred outward as if the camera is rushing into the opening"

### v3 round-1 verdicts (Ravi, contact sheet /tmp/u4new.jpg)
- N11, N13, N14, N17, N18 kept. N12 kept (tags/arrows drawn closer together than p10: acceptable for a NEW visual whose point is "close", noted for fresh check).
- N15 REJECTED: the lifted houseboat drawn ~3x the toy scale. Retry N15b = same CHANGE + " The lifted houseboat keeps exactly the small toy size of the ghost copy on the tray (about as long as the \"cutter\" tag is wide), not enlarged."
- N16 REJECTED: bracket lettered "[ size, history, speed ? ]" (comma missing). Retry N16b = resume N16 snapshot with: "Fix only the handwritten bracket so it reads exactly \"[ size, history, speed, ? ]\" with a comma before the orange question mark; change nothing else."
- N15b kept (toy scale). N16b still lettered without the comma → comma added BY CODE (PIL ellipse+tail in the bracket's dark green at x≈985,y≈912–936 of the 2048x1152 image) = comic_v3/N16c-comma-by-code.jpg; no further generator call.

### v3 round-3 (balloon clearance) — N17 REDO
- N17 REJECTED for layout: the tag cloud + tray rim leave no spot where the 12-word B047 balloon clears drawn content by >=4 px (search over all widths at 44-50 px: 0 spots). Retry N17b = resume N17 output as canvas, CHANGE = "keep the tray, the three right-angle teal arrows with their tiny square ticks and the fading dashed orange trial arrows exactly as they are; shrink the whole arrow flower with its name tags to about two thirds of its size and move it toward the upper left; the right third of the picture (the blurred window, vase and stool) becomes plain soft out-of-focus warm room background with no objects or lines; the tray's right end may be cropped by the frame". No new text.

# v4 — Hadi review of v3 (2026-12-13 01:48 EST): P17 map shifted left; P18 black void circle not in our video (real end = camera moves toward the computer and zooms in). Ravi subagent, row UPDF-MATCH-U04.
## P17 v4 — NO generator call
P17 now uses the round-1 N17 output (comic_v3/media-generation-u04-n17-v3-0-879e7f3e…jpg), whose tray, flower and tags sit exactly where P16/our frames B045–B047 put them (N17b had shrunk and moved the flower up-left only to make balloon room — that was the defect). Balloons re-placed by code in the P16 zones (two balloons, reading order kept).
## N18v4 (P18, B048 "Let's step inside the computer and look at our map another way.") canvas = ChatGPT cut frame 303.4 s (groundtruth/v4/cut_303.4.jpg; cut B046–B048 move 300.8→305.8 s: camera pans right off the tray to the small cream retro computer on the table and pushes into its dark screen; 305.8 = inside, dark void with one dot). Style reference = panels_v3/p16.jpg. Our staging film at 314.3 s holds the flower (no move) → panel is NEW VISUAL (not yet in film), composition from the cut.
> "Redraw the first image (a video frame) as a comic-book panel in exactly the style of the second image: clean black ink outlines, flat cel shading, warm palette, the soft out-of-focus warm room blur behind with no ink lines on it. Keep the first image's exact camera, composition and every object in its place: the pale-green ceramic tray corner at lower left on the reddish-brown wooden table, the two cream name tags \"galleon\" and \"carrack\" with the ends of their teal arrows at upper left, the small cream retro computer with wood-brown top, dark screen with one tiny pale dot in its centre, side vents, two round tan buttons and cream keyboard on the table at right, the blurred stool, shelves and vases behind. Add only slight horizontal motion streaks in the background as the camera moves toward the computer. Do not add anything else: no other objects, no glowing circle or portal, no text, labels, speech balloons or sound effects. Not newspaper style, no halftone dots. 16:9."
## N17v4 (P17 redo after fresh_check_v7: N17 round-1 had only two clear axes, a tick on the flower stem, no bracket). Canvas = comic_v3/N16c-comma-by-code.jpg (approved P16 image: same camera/layout as our frames B045–B047, three right-angle axes at the houseboat's corner, bracket).
> E4-style edit: "Edit this comic-book panel, keeping its exact comic style, camera, framing and everything not named below exactly in place: the arrow flower with all its name tags, the tray, the table, the book, the blurred room, the small ceramic houseboat, and the three teal-green arrows that meet at one corner at right angles (one along the tray to the right, one along the tray going back, one straight up). Change only this: (1) at that corner draw one tiny square right-angle tick between each pair of the three teal arrows; (2) add three thin dashed orange trial arrows starting from the same corner, each pointing at a slant between the teal arrows and fading out toward its tip, none at a right angle to all three; (3) the handwritten bracket on the tray now reads exactly \"[ size, history, speed ]\" (remove the comma and the orange question mark at its end). Do not add any other text, labels, captions, speech balloons or sound effects. Not newspaper style, no halftone dots."
### v4 round-2 (fresh_check_v7: P17 OFF — only two clear axes, tick on the stem, bracket missing; P18 CONFIRMED)
- N17v4 generator output (comic_v4/media-generation-u04-n17-v4-0-10e3a799…webp) REJECTED as a whole: a dashed arrow started at the flower hub, stray tick squares near the galleon tag, ghost tags turned opaque.
- P17 v4 final = BY CODE (no further generator call): base = approved P16 image panels_v3/p16.jpg (same layout as our frames B045–B047, three right-angle axes at the houseboat's corner); bracket strip x285–700/y540–600 pasted from the N17v4 output (reads "[ size, history, speed ]", no ", ?"); three right-angle tick squares at the corner and three fading dashed orange trial arrows from the corner drawn with PIL → comic_v4/N17v4c-p16-composite-by-code.jpg.
- Balloons: only two clear spots exist (top-right, left gap); B047 as two linked balloons, first half top-right (higher = read first), second half left, the same arrangement as approved P16.

## ASSET-U04-CUTTER (row 13148, 2026-12-13) — NO image-generator call; Blender procedural
Spec (acceptance panels_v5/p11.jpg + p12.jpg, desc_v5 moves): white-and-blue ceramic toy
patrol cutter — white glossy hull, one blue stripe along the hull side, grey cabin with
dark windows, small mast, bow to the right — almost the same length as the ceramic
houseboat, same 19-frame turntable sprite format/lighting as
assets/cut-parity/b036-040/houseboatNN.png (420x280 RGBA, transparent, camera-drop
tilt progression frame 00 high/tilted -> 18 low/side). Built in Blender
(work/13148/cutter.py), Eevee, warm key light; no generator prompt used.

## ASSET-U04-HOUSEBOAT-HOME (row 13158, 2026-12-13) — NO image-generator call; Blender procedural
Spec (acceptance panels_v5/p13.jpg, desc_v5 panel 13 moves, B044 "But the houseboat was
designed to be a home. / Where does that purpose show up?"): houseboat home-dressing
variant — teal ceramic barge hull with 3 warm lit (amber emissive) portholes, cream cabin
with 2 warm lit portholes and teal roof, small chimney with curling smoke puffs, potted
plant on the roof, washing line with 3 cloths on deck beside the cabin. Same 19-frame
turntable sprite format/lighting/camera-drop progression as houseboatNN / cutter
(420x280 RGBA, transparent). Built in Blender (work/13158/houseboat_home.py), Cycles,
warm key light; no generator prompt used.

## ASSET-U04-TRAY-AXES (row 13168, 2026-12-14) — NO image-generator call; code-lettered (PIL)
Spec (acceptance panels_v5/p14.jpg + p15.jpg + p16.jpg, desc_v5 panels 14-16 moves, B045/B046):
handwritten teal tray-floor axis labels "Size" (right), "History" (back), "SPEED" with up
arrow, and the handwritten bracket "[ size, history, speed ]" / "[ size, history, speed, ? ]"
(orange question mark), written directly on the tray, no plaque. Existing
opening/muse/final/label-size.webp + label-longer-history.webp are pale-green plaques in
dark sans — do NOT match, not reused. Lettered by code with vendored Kalam Bold /
Patrick Hand (unit-01/fonts, OFL), per-letter jitter, transparent PNG; no generator prompt.
