# Unit 6 — comic panel prompts v1 (Ravi subagent, 2026-12-13 ~00:15 EST, row 8534 UPDF-MATCH-U06)

Recipe = Unit 5 v1 recipe (../unit-05/PROMPTS.md ← Unit 4 ← Unit 3 ← Unit 2 ← Unit 1 approved): the frame from OUR staging player is the ONLY image input; template verbatim + exact prop list. Each prompt is written here BEFORE its call. Output comic_v1/.
Restyle input = the SAME staging frame rendered with only the skel-cap-b057..b065 placeholder caption nodes removed (groundtruth/v1/nocap/, scratch copy work/u06-pdf/nocap, never staged). Ground truth for checks = groundtruth/v1/raw (with captions).
v1 changes vs Unit 5:
1. Unit 6 frames carry real word labels and name chips (size/age/speed axes, houseboat/cutter chips, home/patrol, Transport/Sport/Patrol/Staying aboard, houseboat/boatness/house). The generator may not redraw words: after grading, every label/chip box (exact boxes from the staging JSON nodes, + 8 px pad) is copied back pixel-exact from the panel's own frame (grade_v1_u06.py RESTORE). So the comic never changes a word.
2. Each comic image appears ONCE in the PDF (Hadi flagged repeats in Unit 2): the storyboard pages ARE the collage pages; no second 2x2 set of the same images.
Not generated: void-only frames (B063, B065: computer void + nothing built), and the B059.1 "not built" moment if its frame equals a generated neighbour; those get the deterministic soft cel pass of their own nocap frame (grade_v1_u06.py styled()).

TEMPLATE (T) = "Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean ink outlines, flat cel shading with two or three tone steps). Keep EVERYTHING in the same place, same camera angle, same composition: {PROPS}. Do not add, remove or move any object. Do not add any new text, letters, numbers, captions, speech balloons or sound effects; any word label already in the frame stays exactly where it is, same size. Not newspaper style, no halftone dots, no stippled vignette, no hatching, no stars, no sparkles, no extra glow. Same 16:9 framing. Keep the frame's own dark lighting and colours exactly: the background stays a near-black deep-navy empty void with only the frame's own faint haze (flat dark tones, no added texture, bands or objects), every arrow keeps its own colour and thin width, arrowheads stay small, and the soft glow stays as small and dim as in the frame. Size lock: every arrow, label and boat keeps exactly the frame's size and position (do not zoom in, crop or enlarge; the empty dark margins stay as wide as in the frame)."

v1 addendum (Hadi 2026-12-13 00:23, UNIT.md § 80% GATE = ACTUAL VISUALS): six panels where the film has no picture yet get a NEW VISUAL base composed by code from our own frames + staging JSON geometry (newvis_u06.py: P08 B059.1 slot machine rolling, P09 B060 dials landed + renamed axes, P16/P17 B063 copy to origin + grows, P20/P21 B065 house cluster, 13 arrows + mean). That base is the ONLY image input, same template T; page label "NEW VISUAL (not yet in film)".
Source sharing (film is static between these times; each panel is graded to its OWN frame so no two panel images are the same file): s02 → P01 P02 P05 P07 · s10 → P10 P11 P12 · s14 → P14 P15 · s18 → P18 P19. Output names u06-<src>-v1.

## s02 (P02; serves P01, P05, P07)
> T with PROPS = "a cluster of thirteen thin coloured arrows radiating from one crossing point at the exact picture centre: a pink arrow long up-left, a teal arrow up and slightly left, a pale grey arrow straight up along a thin grey vertical axis line, lavender and blue arrows short up-right, an orange arrow and a yellow arrow to the right, short lavender, teal and pale green arrows to the left, a long olive-yellow arrow down and slightly left; three thin grey axis lines with small grey word labels 'speed' at the top, 'size' at the right, 'age' at the left; below the cluster two flat name tags, a salmon-orange tag 'houseboat' and a lime-green tag 'cutter', with thin grey leader lines up to their arrows"
## s03 (P03)
> T with PROPS = s02 props without the two name tags, plus "at the lower left a see-through wireframe houseboat drawn only in thin pale-cyan lines (hollow, dark void showing through, no fill) joined by a thin grey line to the olive arrow tip, with the salmon word 'home' under it"
## s04 (P04)
> T with PROPS = s02 props without the two name tags, plus "at the lower right a see-through wireframe patrol cutter drawn only in thin pale-cyan lines (hollow, no fill) joined by a thin grey line to the cluster, with the lime-green word 'patrol' under it"
## s06 (P06)
> T with PROPS = s02 props plus "four small dark rounded square chips with a white '?' in each, two left and two right of the word 'speed' along the top"
## s08 (P08, NEW VISUAL)
> T with PROPS = "at the top a dark slot-machine strip: a long rounded dark panel with three dark windows side by side, each window showing a vertically blurred, spinning column of pale grey words (unreadable, motion-smeared), and a small lever with a round orange knob at the strip's right end; below it the s02 arrow cluster at the picture centre without its axis word labels, with a few faint ghost arrows (very dim blue, pink, green, yellow) showing where the arrows are starting to swing; the salmon tag 'houseboat' and the lime tag 'cutter' below the cluster"
## s09 (P09, NEW VISUAL)
> T with PROPS = "at the top the same dark slot-machine strip, now stopped: three windows read 'price', 'carrying' and 'time on board' in pale grey on a slightly lighter bar, tiny dim words above and below each, lever with orange knob at the right; the s02 arrow cluster at the picture centre; small pale grey axis words 'price' above the cluster, 'carrying' at the right, 'time on board' at the left; the salmon tag 'houseboat' and the lime tag 'cutter' below"
## s10 (P10; serves P11, P12)
> T with PROPS = "thirteen thin arrows from one softly glowing point at the picture centre, sorted into four bundles: three blue arrows up and slightly left, pink arrows short to the left, green arrows down-right, one long yellow arrow up-right; coloured category words with thin leader lines: blue 'Patrol' at the left, yellow 'Staying aboard' at the upper right, pink 'Sport' at the left lower, green 'Transport' at the lower right; a lime tag 'cutter' at the upper left and a salmon tag 'houseboat' at the upper right"
## s13 (P13)
> T with PROPS = s10 props without the two tags, plus "at the top right two small ceramic-figurine pictures side by side: a white cruise ship and a small wooden houseboat with a teal roof"
## s14 (P14; serves P15)
> T with PROPS = "a fan of thick arrows from one small glowing point left of centre: blue and yellow arrows up-right, a long yellow arrow to a word 'houseboat' at the upper right, green arrows down-right, short pink arrows down-left, a short white-pink thick arrow pointing right ending in a small dot labelled 'boatness' by a thin grey leader to the word 'boatness' at the lower right; a thin white dashed line from that dot up to the tip of the long yellow houseboat arrow"
## s16 (P16, NEW VISUAL)
> T with PROPS = s14 props plus "a second white dashed arrow, the same length and direction as the dashed line, starting at the glowing origin point, and two very faint white dashed copies between them showing it sliding back to the origin"
## s17 (P17, NEW VISUAL)
> T with PROPS = s14 props plus "a long solid cream-white arrow from the glowing origin up-right, parallel to the dashed line and about twice as long, with a faint short dashed arrow at its base where it started"
## s18 (P18; serves P19)
> T with PROPS = "a long fan of thick arrows from one small glowing point at the lower left: a single yellow arrow steeply up-right to the word 'house' at the top left; a bundle of long blue, yellow, white-pink, pink and green arrows nearly flat to the right; the word 'houseboat' at the right with a thin leader, the word 'boatness' at the lower right with a thin leader, a short white dashed step between the white-pink and yellow arrow tips"
## s20 (P20, NEW VISUAL)
> T with PROPS = "close view of the tip of a house arrow in a dark void: one thick yellow arrow coming up from the lower left edge ending at a small white dot just right of centre, with thirteen thin yellow arrows close around it ending at slightly different tips; the white word 'house' at the upper right with a thin grey leader to the dot"
## s21 (P21, NEW VISUAL)
> T with PROPS = s20 props but "the thirteen thin yellow arrows spread wider around the thick one, which sits in the middle of them as their average"
(Expansion of "sNN props without the tags" = the referenced prop text with the tag sentence deleted; exact sent strings in work/u06-pdf/prompts_v1.json, copied into comic_v1/PROMPTS_SENT_v1.json at build.)

## v1 verdicts after fresh checks (2026-12-13 ~02:40 EST)
- fresh_check_v1.md: v1 12/21 confirmed; v1b recheck 3/9; v1c recheck 1/6. Generator ghosts (offset arrowheads, ghost stripes beside yellow arrows, invented origin rings) kept surviving pixel patches on P01, P04, P12, P13, P19.
- Decision: P01, P04, P12, P13, P19 fall back to `code` (deterministic soft cel pass of the panel's own nocap frame, grade_v1_u06.py styled()) — faithful by construction; comic generator credit drops to 16/21. Generator calls s02/s04/s10/s13/s18 stay recorded above; s02/s10/s18 remain in use for other panels.
