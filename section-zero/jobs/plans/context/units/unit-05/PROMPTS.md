# Unit 5 — comic panel prompts v1 (Ravi subagent, 2026-12-12 ~23:00 EST, row UPDF-MATCH-U05)

Recipe = Unit 4 v1 recipe (../unit-04/PROMPTS.md ← Unit 3 ← Unit 2 ← Unit 1 approved): the frame from OUR player is the ONLY image input; template verbatim + exact prop list. Written here BEFORE each call. Output comic_v1/.
v1 change vs Unit 4: (1) the scene is the dark computer void (ARC-5/6), so the template pins the near-black navy void, the thin coloured arrows and the soft origin glow; (2) every Unit 5 frame on staging carries a white placeholder caption (skeleton layer) over the middle of the picture. Instead of asking the generator to "keep the middle clear" (Unit 4), the restyle input is the SAME staging frame rendered with only the skel-cap-b048..b056 caption nodes removed (groundtruth/v1/nocap_p/pNN.jpg, scratch copy work/u05-pdf/nocap, never staged). So the comic never has to guess what the caption hides. Ground truth for checks stays groundtruth/v1/pNN.jpg (with captions); the comic does not draw placeholder captions (Unit 4 skeleton convention), their words are the code-lettered balloons.
Not generated: black skeleton cards (P2-P5, P8, P9, P15) and empty void frames (P6, P7, P21-P25): nothing to draw, the panel is the nocap frame with a deterministic cel pass (grade_v1_u05.py styled()). P1 hinge = Unit 4's P10 comic (Unit 4 P18 at 314.27 s already reused it; this frame is 314.23 s). P17 = same frame as P16 (349.0 s), reuses the P16 comic.

TEMPLATE (T) = "Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean ink outlines, flat cel shading with two or three tone steps). Keep EVERYTHING in the same place, same camera angle, same composition: {PROPS}. Do not add, remove or move any object. Do not add any text, letters, numbers, labels, captions, speech balloons or sound effects. Not newspaper style, no halftone dots, no stippled vignette, no hatching, no stars, no sparkles, no extra glow. Same 16:9 framing. Keep the frame's own dark lighting and colours exactly: the background stays a near-black deep-navy empty void with only a very faint lighter haze band across the lower middle (flat dark tones, no added texture or objects), every arrow keeps its own colour and thin width (pink stays pink, teal stays teal, pale grey stays pale grey, lavender stays lavender, yellow stays yellow, orange stays orange, pale green stays pale green), arrowheads stay small, and the soft glow stays as small and dim as in the frame."

FAN (P10-P14 base) = "a head-on cluster of thin coloured arrows radiating from one crossing point a little left of the picture centre: a pink arrow up-left, a teal arrow straight up, a pale grey arrow up-right, two lavender arrows to the right slightly up, an orange and a yellow arrow to the right slightly down, short lavender and pale green arrows down-left, and two long yellow-green arrows straight down"

Measured reuse (nocap frames, mean |Δ| / pixels >30): P10/P11/P12/P13 vs P14 = 1.29/0.76/0.65/0.30, 9410/4778/4319/2440 px — the 13 arrows are pixel-identical, ONLY the origin glow moves (up-left, shrinking). So ONE fan comic (from P14) serves P10-P14 and grade_v1_u05.py's low-frequency transfer puts each panel's own glow back from its own frame. P16 = P17 (same frame, Δ 0.00). P26 vs P27: Δ 0.78 (glow + white origin dot appear in P27) → both generated.

## P14 (fan, also P10-P13)
> T with PROPS = FAN + "; a small dim pale-yellow round glow floats on its own in the dark at upper left, well above and left of the crossing point, not touching any arrow"

## P16 (also P17)
> T with PROPS = "a side view: a long thin bundle of about thirteen coloured arrows (pale cyan, lavender, pink, orange, yellow, pale green) running almost together from a tiny point at the left-middle to their small arrowheads at the right, spreading only very slightly at the right end, lying across the middle of the picture a little below centre; along the top edge a row of small pale-cyan wireframe line-drawing boats (a three-masted ship, a small cabin boat, a long thin canoe, a boxy houseboat, a long galley with oars, cut off at both edges), drawn as thin glowing outlines"

## P19
> T with PROPS = "a side view: a long thin bundle of about thirteen coloured arrows (pale cyan, lavender, pink, orange, yellow, pale green) running almost together from a tiny point at the left-middle to their small arrowheads at the right, spreading only very slightly at the right end, across the middle of the picture a little below centre; along the top edge a row of small pale-cyan wireframe line-drawing boats from left to right: a small cabin boat, a long thin canoe, a boxy houseboat, a long galley with oars, a cabin cruiser, a tiny round coracle, all thin glowing outlines; a tiny dim pale-yellow glow dot in the far top-left corner"

## P26
> T with PROPS = "a head-on cluster of thin coloured arrows radiating from one crossing point just left of the picture centre, slightly below middle: a pink arrow long up-left, a teal arrow up and slightly left, a pale grey arrow straight up, lavender and blue arrows short up-right, an orange arrow to the right, a yellow arrow down-right, short lavender, teal and pale green arrows to the left and down-left, a yellow arrow down-left, two long yellow-green and orange arrows down and slightly left; a small pale pink dot at the crossing point; no glow"

### Round 1 verdicts (Ravi, side-by-side vs nocap frame, work/u05-pdf/cmp1.jpg)
- P14 REJECTED: composition drift, the whole fan is drawn ~1.3x larger and lower-right of the frame's fan (alignment can't fix scale). Retry v1b with an explicit size/position line.
- P16 REJECTED: wireframe boats turned into solid filled pale-cyan boats + two invented blue haze bands across the middle. Retry v1b.
- P19 REJECTED: wireframe boats filled solid (look). Retry v1b.
- P26 kept (fan size/place match, colours kept, pink origin dot kept).
Retry addition (A) appended to T for v1b: "Size lock: every arrow and boat keeps exactly the frame's size and position (do not zoom in, crop or enlarge; the empty dark margins stay as wide as in the frame). The boats stay hollow see-through wireframe line drawings (thin pale-cyan lines, dark void showing through them, no solid fill). No new bands, stripes or shapes in the background."

## P27 (v1, with A)
> T + A with PROPS = P26 props but "a soft small pale-yellow glow around the crossing point with a tiny white dot at its centre"

### Round 2 verdicts (work/u05-pdf/cmp2.jpg)
- P14 v1b KEPT with grade: fan size/place now within the align window (~1.1x), colours kept; the invented haze band and the over-bright glow are low-frequency and are replaced by the frame's own by grade_v1_u05.py (panel + blur(frame) - blur(panel)). Serves P10-P14 (glow per panel from its own frame).
- P16 v1b REJECTED again: wireframe boats filled solid (2nd time). P19 v1b REJECTED again: boats filled + bundle fanned wider than the frame (2nd time).
- P27 KEPT.
- Decision (defect seen twice = stop retrying the same thing): the B054 side-view panels P16-P20 are NOT generated; they use the deterministic cel pass of their own nocap frame (grade_v1_u05.py styled(): median smooth + half posterize + dark ink on edges). Wireframe boats and the thin bundle stay exact. Logged as a comic-item gap (5 panels code-styled, not comic-restyled).

## P19 (v2, different template L = line-art; one try, not a repeat of T)
> "Trace this exact video frame as a comic-book ink panel. Every boat at the top is a see-through outline drawing made only of thin pale-cyan lines: draw only their edges and the inner wire lines, leave the inside of every boat the same near-black navy as the background (no white or cyan fill anywhere inside a boat). The long bundle of thin coloured arrows across the middle stays exactly as narrow as in the frame, starting from one tiny point at the left and ending in small arrowheads at the right, all nearly parallel. Same positions, same sizes, same 16:9 framing, nothing added or removed. Background: flat near-black deep navy with a very faint lighter band low in the middle, no new bands. Comic look comes only from crisp dark ink edges and flat colour; no halftone, no hatching, no stars, no text."
- P19 v2L KEPT (cmp3: boats hollow line drawings, bundle width/place match; the tiny top-left glow dot is put back from the frame by the grade). Template L adopted for the side view.
## P16, P18, P20 (v2L): same template L text verbatim, each with its own nocap frame as the only image.

### Fresh check v1 fixes (fresh_check_v1.md: 19/27)
- P10-P14 invented olive disc + light band + inset rectangle, P26/P27 inset rectangle: grade_v1_u05.py now keeps the comic only inside a dilated object mask of the panel's own nocap frame (arrows, boats, origin dot); outside it the panel is the frame's soft background. Each panel's glow is the frame's own soft glow.
- Void/side-view haze posterized into hard ovals: dark pixels (<40) now get the soft pass (median + smooth, no posterize).
- P01 balloon covered the stem/tray and was clipped at the edge: keep-out over the lower 42% + 24 px lettering margin from every panel edge.
- Fresh check v2 (22/27): P10-P14 kept a faint crescent of the removed disc near the pink tip (P14: hard rim on the far glow). Fix: in box (440-530, 170-255) of 1280x720 the panel uses its own frame's cel pass (pink arrowhead + glow straight from the frame).

# v2 — NEW VISUALS for the 80% gate (Ravi subagent, 2026-12-13 ~00:55 EST, row UPDF-MATCH-U05)
Hadi 00:23 rule (UNIT.md § 80% GATE = ACTUAL VISUALS). v1 panels P2–P9, P15 (black skeleton cards), P21–P25 (empty void) had no picture; B049.1/B052.1/B053.1 had no slot; curves into a local origin and the pull-back reveal were not built. NEW panels created in Unit 5's established void look (panels_v1/p14, p16, p26 comics: near-black navy void, thin coloured arrows, hollow pale-cyan wireframe boats), extended from Unit 4's photographs (unit-04/panels_v2/p01 = first photo, top-down tray [6, 2]; unit-04/panels_v2/p09 = second photo, the 13-arrow flower), following walkthrough steps 7–11 (hadi-chat 2026-12-11 13:52: photo grows, arrows become colourful void arrows flat for the 2D image; rotate to 3D, overlay the second image, backgrounds disappear, arrows stay; origin much further back; curved locally but straight in high dimensions; boatness when they all come the same direction) and Hadi 21:31–22:25 (controlled reveal, local origin vs distant origin, flower-bunch curves). Labelled NEW VISUAL (not yet in film). Written BEFORE each call. Output comic_v2/.
E5 = "Edit this comic-book panel, keeping its exact look: a near-black deep-navy empty void with only a very faint lighter haze band across the lower middle, thin glowing coloured arrows (pink, teal, pale grey, lavender, orange, yellow, pale green) with small arrowheads, flat cel shading, clean thin outlines, same 16:9 framing. Change it to show: {CHANGE}. No text, letters, numbers, labels or captions except any quoted words. No halftone dots, no stars, no sparkles, no extra glow."

## M02 (P2 B049 "Remember this photograph?") canvas panels_v1/p21.jpg + ref unit-04/panels_v2/p01.jpg
> E5 with CHANGE = "the second image (a top-down comic picture of a pale-green tray with a faint grid, two small toy boats and handwritten Size and History axes) appears as a cream-bordered instant photograph floating in the middle of the dark void, slightly tilted, about half the picture wide, softly lit, as if growing toward the camera; keep the photograph's own picture and its words \"Size\" and \"History\"; the void around it stays empty and dark"
## M03 (P3 B049 "…two numbers, one for size and one for history.") same inputs
> E5 with CHANGE = "the same cream-bordered photograph of the second image now fills most of the picture, flat and facing the camera; drawn over the photo's tray, thin glowing coloured arrows (teal, pink, lavender, orange, yellow, pale green) fan out flat across the tray from the crossing of the handwritten Size and History axes, two of them ending at the two toy boats, all lying flat in the photo's plane; keep the words \"Size\" and \"History\""
## M04 (P4 B049 "Together they gave each word a direction.") canvas panels_v1/p21.jpg + ref unit-04/panels_v2/p01.jpg
> E5 with CHANGE = "the photograph of the second image has faded almost away into the dark void (only a faint ghost of its cream border and tray remain), while a flat fan of about thirteen thin glowing coloured arrows stays bright, all starting from one point and lying flat in one plane, seen face-on"
## M05 (P5 B049.1 silent: the arrows lift out of the photo) canvas panels_v1/p26.jpg
> E5 with CHANGE = "the fan of thin glowing coloured arrows tilts and lifts up out of a faint ghostly flat photograph that now lies below like a floor seen in perspective (a cream border and a pale tray barely visible); the arrows rise off that plane into three dimensions, with faint short motion trails showing the lift"
## M06 (P6 B050 "Then we gave speed its own axis.") canvas panels_v1/p26.jpg + ref unit-04/panels_v2/p09.jpg
> E5 with CHANGE = "a second cream-bordered photograph (the second image: a flower of arrows with name tags above a tray) is laid over the fan of thin glowing coloured arrows, semi-transparent, its background fading away so that only its arrows stay and line up with the void arrows; one new thin pale glowing vertical axis line rises straight up through the fan's crossing point"
## M07 (P7 B050 "That third number lifted some arrows above the plane and sent others below it.") canvas panels_v1/p26.jpg
> E5 with CHANGE = "a faint flat translucent teal grid plane passes through the crossing point of the fan of thin glowing coloured arrows, seen slightly from above at an angle; about half the arrows rise above the grid plane and the others point below it, each tip with a faint dotted drop line to the plane; one pale vertical axis line through the crossing point"
## M08 (P8 B051 "Here, each boat sits at the tip of its arrow.") canvas panels_v1/p26.jpg + ref panels_v1/p16.jpg
> E5 with CHANGE = "at the tip of each thin coloured arrow of the fan sits one small hollow pale-cyan wireframe line-drawing boat in the style of the boats along the top of the second image (a three-masted ship, a cabin boat, a canoe, a boxy houseboat, a galley with oars, a coracle, a kayak, a sailing yacht), each boat a different kind, small, see-through thin outlines"
## M09 (P9 B051 "Size, history, and speed show how one differs from the next. But what makes them all boats?") canvas panels_v1/p26.jpg + ref panels_v1/p16.jpg
> E5 with CHANGE = "the fan seen a little from the side, with a small hollow pale-cyan wireframe boat at each arrow tip like the boats in the second image, the boats spread far apart from each other; three faint pale perpendicular axis lines (one across, one going back into depth, one straight up) pass through the crossing point"
## M13 (P13 B052.1 "Keep the tips where they are, and follow the arrows back.") canvas panels_v1/p14.jpg
> E5 with CHANGE = "the camera has started to pull back and swing to the side: the arrowheads stay where they are toward the right, but each thin coloured arrow now continues backward far past the old crossing point as a long shaft into the dark depth toward the left, the old crossing point left behind as a small faint ring; the shafts lean together as they recede"
## M14 (P14 B052.1 "They don't start here. Their origin is much, much farther away.") canvas panels_v1/p14.jpg
> E5 with CHANGE = "a wide view: on the right a small cluster of thin coloured arrowheads, and from them long thin coloured shafts run back together across the dark void, converging to one tiny bright white origin dot far away in the left distance; a small faint ring marks the old nearby crossing point near the arrowheads"
## M15 (P15 B053 "From the side, most of each arrow runs together.") canvas panels_v1/p16.jpg
> E5 with CHANGE = "a pure side view without the boats: the whole length of the arrows from a tiny bright white origin dot at the far left edge to their small arrowheads at the far right; for almost all their length the thin coloured shafts lie on top of each other as one bundle, separating only slightly in the last fifth near the tips; remove the row of wireframe boats"
## M17 (P17 B053.1 "Or curving in toward a local origin…") canvas panels_v1/p16.jpg
> E5 with CHANGE = "the same arrows drawn the other way: near the right, the thin coloured arrows bend in steep exponential curves into one small glowing local origin point just left of their tips, fanning out from it like a flower bunch so they differ only at their tips; the long straight shafts running to the far left are still there but faint and ghostly; the row of wireframe boats stays along the top"
## M21 (P21 B055 "This middle arrow is their average.") canvas panels_v1/p16.jpg
> E5 with CHANGE = "a three-quarter side view of the bundle of thin coloured arrows from a far origin dot at the left, and running exactly through the middle of the bundle one thicker bright warm-white arrow with a slightly larger arrowhead, the average of the others; no boats"
## M22 (P22 B055 "…concept space… We'll call it boatness.") canvas = M21 result
> E5 with CHANGE = "the thicker warm-white middle arrow stays bright while the coloured arrows around it dim to half strength; at its arrowhead a small cream name tag with a thin dark outline, in the style of the name tags earlier in this film, reads \"boatness\""
## M23 (P23 B055 "You won't find it in a typical dictionary. We made it up.") canvas = M22 result
> E5 with CHANGE = "keep everything; beside the \"boatness\" tag add a small handwritten note in pale chalk-like letters reading \"made-up word\" with a small curved arrow pointing to the tag"
## M24 (P24 B055 "Ness usually goes on qualities, like kindness or darkness…") canvas = M22 result
> E5 with CHANGE = "the \"boatness\" tag is split into two pieces, \"boat\" and \"ness\", with a small gap; floating faintly nearby in the void, two dim ghostly cream tags \"kindness\" and \"darkness\", each with its \"ness\" ending glowing softly in the same way as the \"ness\" piece"
## M25 (P25 B055 "…what makes a boat a boat. Hold on to that word…") canvas = M22 result
> E5 with CHANGE = "the \"boatness\" tag whole at the tip of the bright warm-white arrow; along the arrow, small faint hollow pale-cyan wireframe boats of many kinds sit in a soft line beside it, all aligned with it, and the arrow glows a little brighter"

### v2 round-1 verdicts (Ravi, contact sheet M02–M09)
- M02, M03, M05, M06, M07, M08 kept (M06: photo arrows drawn greener than the void arrows; acceptable look note for fresh check).
- M04 REJECTED: a symmetric half-fan of THICK arrows (established look = thin, irregular fan in all directions). Retry M04b canvas panels_v1/p26.jpg (the established fan) with CHANGE = "keep the arrows exactly as thin and in exactly the same directions as they are; flatten them so they all lie in one flat plane facing the camera; behind them, a very faint ghost of a cream-bordered photograph of a tray, almost faded away into the dark".
- M09 REJECTED: the boats all became the same generic hull (B051 needs different kinds). Retry M09b = resume M08 snapshot with CHANGE = "keep every boat exactly as it is; turn the view a little to the side and add three faint pale perpendicular axis lines (one across, one going back into depth, one straight up) through the crossing point".

### v2 round-2 verdicts (M04b, M09b, M13, M14, M15, M17, M21)
- M04b, M09b, M14, M15, M21 kept. M13 kept with note (the receding shafts converge left; the "old crossing" ring is drawn left of the fan rather than at it: fresh check decides).
- M17 REJECTED: arrowheads drawn on the LEFT, local origin at the right (reversed). Retry M17b canvas panels_v1/p16.jpg CHANGE = "the arrowheads stay at the RIGHT end exactly where they are. About one fifth of the picture width to the left of the arrowheads sits one small softly glowing local origin point; from it the short arrows fan out to their arrowheads like a flower bunch, so they differ only at their tips. To the left of the local origin each shaft is no longer straight: coming from the far left almost together, the shafts bend in steep exponential curves into that local origin point. Faint ghostly straight shafts still run underneath to the far left. The row of wireframe boats stays along the top."
- M22 = resume M21 snapshot (fe565c07-…:kznxks) with the M22 CHANGE above.
- M17b kept with note: a visible glowing local origin, faint straight shafts from the far left curving into it, the arrows bursting out of it as a flower bunch (some tips to the left). Fresh check decides vs the locked line.
- M22 kept (tag small, sits on the arrowhead). M23/M24/M25 = resume M22 snapshot (fe565c07-…:f7vag4) with their CHANGE lines above.
- M23 kept. M25 kept. M24 REJECTED: a stray extra "ness" word floats under "kindness". Code removal tried (M24b, a smear left visible: not used). M24c = resume M24 snapshot (fe565c07-…:x057nk) CHANGE "remove the extra separate word ness under kindness; kindness/darkness dim ghostly cream tags; nothing else" — check.
- M24c kept (kindness 'ness' not glowing as strongly as darkness'; minor, fresh check notes).
- M09b REJECTED for layout: the faint axis lines run edge to edge, so the two B051 balloons find no clear spot (0 spots, any order). M09c = resume M09b snapshot (dcd2a206-…:ylf1ff) CHANGE "keep every boat, arrow and the three faint axis lines exactly as they are, but shrink the whole arrangement to about two thirds of its size and centre it slightly lower; the axis lines stop just past the outermost boats; the upper left and upper right corners become plain empty dark void". No text.
- M09c kept: arrangement smaller and lower, corners empty; the faint axis lines dropped out in the edit (moves text updated; boats of different kinds at their tips still carry 'how one differs from the next').

# v3 — redo of the 10 OFF panels (fresh_check_v3.md), Ravi subagent 2026-12-13 ~01:55 EST, row UPDF-MATCH-U05
Method change: the generator cannot hold an exact arrow count, a shared origin or tip-to-origin geometry (v2: 6/11/8 arrows, reversed heads, ghost halos).
So the geometric panels are DRAWN BY CODE (panels_v3/make_v3.py) from our own film elements: the 13-arrow fan of our B056 frame (panels_v2/p26 = film,
directions + colours sampled), the void background of that frame (arrows removed by median filter), and the hollow pale-cyan wireframe boats cut from our
B053.1/B054 frames (panels_v2/p16, p20). One canonical 3D fan (13 arrows, one origin) is projected for every view, so the count and origin cannot drift.
Code recipes (no generator): P5 lift, P6 speed axis, P8/P9 boats at tips + axes, P13/P14 pull-back to the far origin, P17 local-origin bunch,
P24 kindness 'ness' lit like darkness, P25 six boat kinds along boatness, P7 stray line removed, P22/P23/P25 tag enlarged.
Only P3 uses the generator, to clear the old rays off the grown photo; the 13 rays and the two boats are then placed by code.

## M03v3 (P3 B049) canvas panels_v2/p03.jpg — called after this line is written
> "Edit this comic-book panel, keeping its exact look, framing and tray: remove every coloured arrow and line drawn on the tray, and remove the two small toy boats, leaving the empty pale tray with its faint grid, its cream and green rim, and the handwritten words \"Size\" and \"History\" exactly where they are. Add two thin plain dark pencil axis lines, one along the bottom toward \"Size\" and one up the left side toward \"History\", meeting at a corner, with no arrowheads. Nothing else; no new text."

### v3 outcome note (2026-12-13 02:42 EST)
- M03v3 generator prompt above was NOT called: P3 was finished fully by code (panels_v3/make_v3.py: old rays erased by their own geometry, inpainted, plain pencil size/history axes, the same 13 rays as P4, photo boats placed at ray tips). No image-generator call was made for any v3 panel; all 10 redone panels (P3 P5 P6 P8 P9 P13 P14 P17 P24 P25) + P7/P22/P23 touch-ups are code-drawn from our own film elements (p26 fan + void, p16/p20 wireframe boats).
- Verdicts: see fresh_check_v4.md (different fresh worker).

## P1v3 hinge (B048 "Let's step inside the computer and look at our map another way.") — logged 2026-12-13 02:45 EST BEFORE the call
Why: Unit 4 v4 P18 (B048) now ends on the real camera move from ChatGPT's cut 300.8–305.8 s (camera leaves the tray, travels along the table to the small cream retro computer, one dot on its dark screen, pushes in, screen fills frame, then dark space). Unit 5 P1 must continue that move into the screen instead of the held flower. Staging still holds the flower at B048 → label NEW VISUAL (not yet in film).
Canvas: unit-04/groundtruth/v4/cut_304.6.jpg (cut, closest push). Style reference: unit-04/panels_v4/p18.jpg (Unit 4's comic of the start of this move).
Prompt (media_generate_image): "Redraw the first image (canvas) in the exact comic ink style of the second image (style reference). Continue the camera push-in: the camera is now much closer, the computer's dark screen fills most of the frame, only the cream bezel, the vent slits and the two round knobs visible around the edges, one small glowing dot in the middle of the dark screen, soft motion-blur zoom streaks at the frame edges. No text, no labels, no arrows, no extra objects. 16:9."

## v4 visual rebuild (2026-12-13 ~04:00–05:00 EST, after Hadi rejected v3 at 03:47) — NO image-generator prompts
All 23 rebuilt panels are true 3D renders, not generated images: Blender 4.2 Cycles (CPU, 24 samples + denoise, Fog Glow),
script v4work/scene_u05_v4.py, data v4work/data_u05_v4.json (13 boat words: size/history read from the B033 photo's tip dots,
speed assigned, film b052 palette), cameras + per-panel params v4work/shots_u05_v4.json. Labels/tags composited by
v4work/overlay_u05_v4.py at projected 3D tip positions (overlay_spec_u05_v4.json). P2/P3 texture = the film's own B033
asset J0065-snapshot-6322.webp (cream border added). Bend (P17): stem p(s)=O-a·L..O, then Hermite H(t)=h00 O + h10 k0R a + h01 (O+R d_i) + h11 k1R d_i,
k0=0.35, k1=0.9 — curvature concentrated near the local origin. Kept unchanged from v3: P1 (hinge, generated earlier, prompt above), P10–P12 (film frames, Hadi ✓).
