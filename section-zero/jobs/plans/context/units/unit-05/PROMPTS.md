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
