# Unit 5 storyboard v7 — independent FRESH CHECK (third worker, not builder, not cross-checker)
Checked 2026-12-14 04:46 EST. PDF: unit-05-storyboard-v7.pdf
sha256 computed: e946386eabe3062bd0978812ad2eabbc61be95357c4b3745884f738191293845 (= expected). 37 pages, A4 landscape, no text layer.
Method: pdftoppm 50 dpi (whole PDF) + 100 dpi every page read by eye + 150–250 dpi crops (page 1, balloons P22/P24, every TARGET panel bottom caption strip, P120/P121 captions) + pixel diffs between look-alike panels (P105/P110/P113, P10/P11, P2/P3, P22/P23/P24, P12/P10). Approved bar looked at: unit-01-APPROVED-v9 p4, unit-04-APPROVED-v7 p5.

**VISUAL_GRAMMAR_STANDARD.md was applied to every panel** (one continuous camera move per idea at one speed; objects turn into their abstraction with no flips; recurring markers keep one look; pull back for scale then push in; words land with their picture; material progression). Film (v5) panels that break the grammar were checked for a stated reason + the TARGET that replaces them; each has one, so none is OFF on grammar. Also applied: VISUAL_NARRATION_STANDARD.md, Hadi items 1–5 (HADI_FEEDBACK_20261213-2141.md), Gemini V4 items 1–3, balloon rules (vs TRANSCRIPT_LOCKED.md + unit-04 B048 hinge), banned drawn words.

## Verdict
51 of 53 panels CONFIRMED, 2 OFF (both small, fixable in the build script). All page-level checks pass. done = 51/53 = 0.962.

## OFF items
1. **P131 (page 24, bottom panel, TARGET)**: the in-panel caption quotes `B055 "This middle arrow is their average": one wire diagram per boat arrow streams…`, but the panel header and description put it at B055 2.4–6.0 s. "This middle arrow is their average" is 0.1–2.4 s (P21, P134), and the VISUAL STORY says the stream starts after the average has grown. The caption ties the stream to the wrong line. 2.4–6.0 s is "Here in concept space, it stands for what these boats share" (P22 2.6–7.8 s). Fix: change the P131 caption quote to "Here in concept space, it stands for what these boats share", or drop the quote.
2. **P120 (page 11, top panel, TARGET)**: the bottom caption line "camera fitted to the print (lens 169 mm): origin on the printed origin, every printed tip on our tip (fit_p120.json)" sits flush on the blue frame. Descenders and the underscore in "fit_p120.json" are clipped by the border (seen at 250 dpi). Every other TARGET caption has clear margin (35 strips compared). Fix: raise the caption ~6 px or tighten the 2×2 grid.

## Per-panel results (PDF order)
- P1 B048 film: CONFIRMED. Balloons "Let's step inside the computer…" / "…and look at our map another way." = Unit 4 B048 lock, 2 balloons, clear of the dot. Description matches.
- P100 B048→B049 TARGET (Hadi 1): CONFIRMED. Four moments of one ease (push, screen fills with the dot, dot opens into the print, print near full), one ease curve drawn, "no hold on the dot, no pop", and the fault in the cut is noted.
- P104 B048→B049 TARGET (Gemini 2): CONFIRMED. Both kept prints are in the void: the B033 tray print in front, the B040 speed print dimmed upper right. Stripping is handed to P101–P103/P107/P120.
- P2 B049 film: CONFIRMED. "Remember this photograph?" exact. 12 tags counted, the cutter dot is unlabelled as described.
- P3 B049 film: CONFIRMED. The flip is stated as the rejected v5 behaviour and superseded by P101/P102 (stated reason). Balloon exact. A different frame from P2 (pixel diff 66).
- P101 B049 TARGET (Hadi 2): CONFIRMED. Lit tubes on the printed lines, tags on top, no head over a word, one colour per boat.
- P102 B049 TARGET (Hadi 2): CONFIRMED. Background faded to about 25%, arrows registered, same camera, no flip.
- P4 B049 film: CONFIRMED. Layout mismatch stated (F1), replaced by P102→P103. Balloon exact.
- P103 B049.1 TARGET (Hadi 2, F3): CONFIRMED. Print gone, arrows in place, top-down.
- P107 B049.1 TARGET (F2, F3): CONFIRMED. Oblique ease, 12 dim tags ride their tips, the cutter stays untagged.
- P5 B049.1 film (silent, no balloon, correct): CONFIRMED. Weakness stated (F3).
- P6 B050 film: CONFIRMED. Balloon exact. F4 stated.
- P108 B050 TARGET (F4, F5): CONFIRMED. Low level camera, axis grows from the origin, one smooth lift, ghosts only on the 3 fastest and 3 slowest (both named).
- P7 B050 film: CONFIRMED. Balloon exact (one balloon). F5 stated.
- P120 B050 TARGET (Hadi 2, speed print): **OFF**, bottom caption clipped by the frame (see above). The content is right: camera fitted to the print, 4 steps, no flip.
- P8 B051 film: CONFIRMED. Balloon exact. F6 stated.
- P121 B051 TARGET (F6, F4): CONFIRMED. One orbit in 3 frames, tracked tags on their tips, lit axes with cone heads in frame 3. Frame-3 caption is inside the frame.
- P9 B051 film: CONFIRMED. 2 balloons (exact), clear of the arrows. F4/F6 stated.
- P122 B052 TARGET (F7): CONFIRMED. One swing from three-quarter to head-on, same colours.
- P10 B052 film: CONFIRMED. Balloon exact. F7 stated.
- P124 B052 TARGET (F8): CONFIRMED. Print-frame ghost, then the frame widens and fades and the fourth direction runs out of its plane.
- P11 B052 film: CONFIRMED. 2 balloons exact, recede rings, F8 stated. Not a copy of P10.
- P12 B052.1 film: CONFIRMED. "Look closer." exact. F9 stated.
- P13 B052.1 film: CONFIRMED. Balloon exact. F10 stated.
- P123 B052.1 TARGET (F9, F10): CONFIRMED. About 39° off axis, cones show their sides, shafts fade, no meeting point.
- P14 B052.1 film: CONFIRMED. 2 balloons exact. Far origin reveal (pull back for scale).
- P105 B053 TARGET (Hadi 4): CONFIRMED. Zoom WAY out, the whole shaft reads as one needle, origin on the left.
- P15 B053 film: CONFIRMED. Balloon exact. 10% spread stated, replaced by P105/P106.
- P106 B053 TARGET (Hadi 4): CONFIRMED. Push back in at the tips; the separation is readable.
- P16 B053.1 film: CONFIRMED. 2 balloons exact. F12 stated.
- P110 B053.1 TARGET (Hadi 5a): CONFIRMED. Far straight bundle, no marker. A different render from P105 (not a repeated image).
- P111 B053.1 TARGET (Hadi 5b): CONFIRMED. Ghosted marker splits off the far origin and glides up the shaft: straight behind, fan beginning ahead.
- P17 B053.1 film: CONFIRMED. Balloon exact. Missing marker stated (Hadi 5).
- P112 B053.1 TARGET (Hadi 5c): CONFIRMED. Fan ahead of the marker, dashed straight run behind.
- P18 B053.1 film: CONFIRMED. Balloon exact. Superseded by P113 (stated).
- P113 B053.1 TARGET (Hadi 5d): CONFIRMED. Marker returns home, fan collapses, same far shot as P110 (pixel diff 2.0, marker position differs).
- P19 B054 film: CONFIRMED. Balloon exact. F13 stated.
- P126 B054 TARGET (F13, F11): CONFIRMED. First-print ghost behind the tips, then the P105 shot. The reuse is shown small and stated as deliberate.
- P20 B054 film: CONFIRMED. Balloon exact. F11 stated.
- P21 B055 film: CONFIRMED. Balloon exact. F14 stated.
- P134 B055 TARGET (F14): CONFIRMED. The average grows out of the origin in 3 frames; coloured arrows at 60%.
- P131 B055 TARGET (Hadi 3): **OFF**, the in-panel caption quotes the wrong line for its 2.4–6.0 s window (see above). The picture is right: 13 wire boats (carrack and speedboat included) across the top band, shaft holding.
- P22 B055 film: CONFIRMED. 2 balloons exact, clear of the arrows (150 dpi crop). The missing stream is stated (Hadi 3).
- P132 B055 TARGET (Hadi 3, Gemini 3): CONFIRMED. "boatness" lands top-centre under the last wire boat (yacht), with a leader to the average tip.
- P23 B055 film: CONFIRMED. 2 balloons exact. "a made-up word" note is drawn.
- P24 B055 film: CONFIRMED. Balloon exact (one), clear of the arrowheads (crop). F15 stated.
- P133 B055 TARGET (F15): CONFIRMED. kind·ness / dark·ness / boat·ness column, aligned.
- P25 B055 film: CONFIRMED. 2 balloons exact. F16 stated.
- P135 B055 TARGET (F16, Gemini 3): CONFIRMED. Steady glow, one pulse ring, "reveal 1 of 4", the B091.2 recall named.
- P26 B056 film: CONFIRMED. Balloon exact. Hadi 5e gap stated.
- P114 B056 TARGET (Hadi 5e): CONFIRMED. The same ghosted marker reappears, the only glow, camera off axis; the Unit 10 B088.3 look is named.
- P27 B056 film: CONFIRMED. Balloon exact.
- P141 B056 TARGET (F13): CONFIRMED. Second-print ghost at about 20% under the opened fan.

## Page-level checks (all pass)
- Page 1: shows 99%. Checklist adds up: 15+10+15+10+15+10+5+5 = 85, plus fresh check 14 = 99, and Hadi approval 0/1 is open. It carries "STAMPED (Hadi 2026-12-14 04:05: "passes 80")". No overflow (page ends about 75% down).
- Pages 2–3, Visual Choreography & Intent (Gemini 1): opens the PDF. It has the 80% core (camera path in 12 steps, spatial reveals, recurring motifs, what persists) and the 20% freedom. It matches VISUAL_REQUIREMENTS.md § Unit choreography → Unit 5 in every core clause (one move/one speed, dot → first image, extraction with no flip and the background gone, pull back to the far origin, two drawings, boatness as the middle arrow, wire stream landing at top-centre, marker split/glide/fan ahead/straight behind/reappearing at B056). Boatness is named reveal 1 of 4 (Gemini 3).
- Gemini 2: P104, P101–P103, P107 and P120 show both kept prints recalled, backgrounds stripped, and the arrows left as the main characters.
- Hadi 1–5: all shown (P100; P101–P103/P107/P120; P131/P132; P105/P106; P110–P114/P141). The flags page lists each with its panel.
- VISUAL STORY (pp. 31–33) and WHY IT WORKS (pp. 34–35): present and complete, per beat with times, panels cited. Material progression is stated (lit arrows in the void, wireframe boats).
- Flags page (p. 36): plain lines, no markdown pipes. H1–H5, F1–F16, Gemini items and row 30145 each map to a panel.
- Transcript page (p. 37): B048 hinge plus B049–B056, word for word = TRANSCRIPT_LOCKED.md (B049.1 silent).
- Balloons: all 27 film panels checked against the locked text. 0 wording diffs, max 2 per panel, none covers the subject. TARGET panels have no balloons, by design.
- Banned drawn text: no count-digit "13" (only ids, dates and page counters), and no "road", "highway" or "transformer" anywhere drawn (checked by eye on all pages; source JSON/MD grep also clean).
- Every panel has a real visual, with no blanks or placeholders. No image is repeated (look-alikes pixel-diffed; the only reuse, P105 inside P126 frame 2, is small and stated).

## Observation (not scored OFF)
- The provenance footers of the film panels use the old staging clock. P11 and P14 both read "frame 340.8 s", P16 and P17 both read "349.0 s", and P12/P13 (B052.1, 339.0/339.8 s) sit before P11 (B052, 340.8 s). These are Blender v5 renders keyed to staging moments (v5work/shots_u05_v5.json), and the panel times shown are beat-local on the live clock, which are consistent. This is not a defect of the board, but a later version could label the footers "staging ref" to avoid confusion. Page 3 also calls the v5 panels "real current-film frames"; strictly they are matched re-renders.
