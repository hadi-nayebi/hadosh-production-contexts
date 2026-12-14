# Unit 5 storyboard v7: independent FRESH CHECK, round 2
Checked 2026-12-14 04:56 EST by a new worker. I did not build this PDF and did not do the round-1 check. Nothing was rebuilt or edited.

- PDF: unit-05-storyboard-v7.pdf
- sha256 computed: `cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d` (matches the expected value). 37 pages, no text layer.
- Method:
  - Rendered all 37 pages at 50 dpi in /tmp/fresh7b. /tmp then filled up (tmpfs at 100%), so the 100 dpi copy of every page went to ~/.cache/fresh7b. Every page was read by eye at 100 dpi.
  - Looked closer at 150 dpi: P120 and P121 captions, P105 caption, and the balloons on P13, P22, P23, P24 and P25.
  - Measured pixel rows at 250 dpi: the P120 caption against the blue border, and the P121 frame-3 caption.
  - Checked balloon text by machine against TRANSCRIPT_LOCKED.md plus the unit-04 B048 hinge, then compared the drawn balloons by eye with that text.
  - Compared every panel source image by md5 and by a 160×90 mean pixel difference.
  - Compared staging frames (groundtruth/v1/nocap 10194, 10224, 10470, 10488) with the panels that carry those labels.
  - Approved bar: looked at unit-01-APPROVED-v9 p4 and unit-04-APPROVED-v7 p5.

**I applied VISUAL_GRAMMAR_STANDARD.md to every panel:**
- one continuous camera move per idea, at one speed;
- objects turn into their abstraction on screen, with no flips;
- recurring markers keep one look;
- pull back for scale, then push in for detail;
- words land with their picture;
- material progression (stickers, then 3D, then glass, then wireframe inside the computer).

Every film (v5) panel that breaks the grammar states why, and names the TARGET panel that replaces it. So no panel is OFF on grammar. I also applied VISUAL_NARRATION_STANDARD.md, Hadi items 1–5 (HADI_FEEDBACK_20261213-2141.md), Gemini V4 items 1–3, the balloon rules and the banned drawn words.

## Verdict
**53 of 53 panels CONFIRMED, 0 OFF. All page-level checks pass. done = 1.0.**

## Round-1 fix verification
- (a) **P131 (page 24, bottom, TARGET): FIXED.** The in-panel caption now reads: B055 "Here in concept space, it stands for what these boats share": one wire diagram per boat arrow streams right→left across the top while the shaft holds.
  - This matches the panel window, B055 2.4–6.0 s, and P22 (2.6–7.8 s).
  - "This middle arrow is their average" no longer appears in P131. It stays only on P21 and P134 (0.1–2.4 s), which is correct.
- (b) **P120 (page 11, top, TARGET): FIXED.** The bottom caption "camera fitted to the print (lens 169 mm): origin on the printed origin, every printed tip on our tip (fit_p120.json)" sits in its own band.
  - It is clear of the frame-3 and frame-4 boxes.
  - At 250 dpi the lowest glyph row (descenders, the underscore in fit_p120) is row 54 and the blue border starts at row 63. That is a 8 px gap at 250 dpi, about 0.8 mm. Nothing is clipped.

## Per-panel results (PDF order)
- P1 B048 film: CONFIRMED. Both balloons match the Unit 4 B048 lock word for word ("Let's step inside the computer…" / "…and look at our map another way."). 2 balloons, clear of the dot. The description (push into the screen, one dot) matches.
- P100 B048→B049 TARGET (Hadi 1): CONFIRMED. Four moments of one move (push → dot → dot opens into print → print near full). One ease curve is drawn, "no hold on the dot, no pop", and the fault in the cut is named.
- P104 B048→B049 TARGET (Gemini 2): CONFIRMED. Both kept prints are in the void: B033 tray print forward, B040 speed print dimmed upper right. Stripping is handed on to P101–P103/P107/P120, as stated.
- P2 B049 film: CONFIRMED. "Remember this photograph?" is exact. 12 printed tags counted plus the unlabelled cutter dot, as the description says.
- P3 B049 film: CONFIRMED. The v5 flip is stated as the rejected behaviour and superseded by P101/P102 (stated reason). Balloon exact.
- P101 B049 TARGET (Hadi 2): CONFIRMED. Lit tubes trace the printed lines, cream tags sit on top, no head covers a word, one colour per boat.
- P102 B049 TARGET (Hadi 2): CONFIRMED. Background faded to about 25%, arrows registered, same camera, no flip.
- P4 B049 film: CONFIRMED. Balloon exact. The layout mismatch (F1) is stated and replaced by P102→P103.
- P103 B049.1 TARGET (Hadi 2, F3): CONFIRMED. Print gone, arrows in place, top-down.
- P107 B049.1 TARGET (F2/F3): CONFIRMED. Low oblique view, 12 dimmed tags ride their tips, the cutter stays untagged.
- P5 B049.1 film: CONFIRMED. Silent beat, correctly no balloon. Weakness stated (F3).
- P6 B050 film: CONFIRMED. Balloon exact. F4 stated.
- P108 B050 TARGET (F4/F5): CONFIRMED. Low level camera, axis grows from the origin, one lift in 3 frames, ghosts only on the 3 fastest and 3 slowest (named).
- P7 B050 film: CONFIRMED. One balloon, exact. F5 stated.
- P120 B050 TARGET (Hadi 2, speed print): CONFIRMED, and the round-1 caption fix is verified. Camera fitted to the print in 4 steps: print, arrows on arrows, fade, arrows only, no flip.
- P8 B051 film: CONFIRMED. Balloon exact. F6 stated.
- P121 B051 TARGET (F6/F4): CONFIRMED. One orbit in 3 frames, tracked tags on their tips, frame 3 with three dim lit axes and labels. The frame-3 caption "≈2.2 s: 3/4 view, 3 dim lit axes" is fully legible at 250 dpi (comma intact) but has only 1 px of clearance above the border (observation 2).
- P9 B051 film: CONFIRMED. 2 balloons, exact, clear of the arrows. F4/F6 stated.
- P122 B052 TARGET (F7): CONFIRMED. One swing from three-quarter to head-on, same colours.
- P10 B052 film: CONFIRMED. Balloon exact. F7 stated.
- P124 B052 TARGET (F8): CONFIRMED. Print-frame ghost around the head-on fan, then the frame widens and tilts and the warm-white fourth direction leaves its plane.
- P11 B052 film: CONFIRMED. 2 balloons, exact. Held head-on frame with faint recede rings (it matches staging frame 10224). F8 stated.
- P12 B052.1 film: CONFIRMED. "Look closer." exact. Slow push-in, head-on. F9 stated.
- P13 B052.1 film: CONFIRMED. Balloon exact, clear of the white arrowhead (150 dpi crop). F10 stated.
- P123 B052.1 TARGET (F9/F10): CONFIRMED. About 39° off axis, cones show their sides, shafts fade, no meeting point, no glow.
- P14 B052.1 film: CONFIRMED. 2 balloons, exact. Pull back to the far origin on the left (scale reveal).
- P105 B053 TARGET (Hadi 4): CONFIRMED. Zoom WAY out, one needle, origin on the left. Caption "~3%" agrees with the description (3.2%) and is under VISUAL_REQUIREMENTS' <5%.
- P15 B053 film: CONFIRMED. Balloon exact. The 10% spread is stated, replaced by P105/P106.
- P106 B053 TARGET (Hadi 4): CONFIRMED. Push back in at the tips, separation readable.
- P16 B053.1 film: CONFIRMED. 2 balloons, exact. F12 stated.
- P110 B053.1 TARGET (Hadi 5a): CONFIRMED. Far straight bundle, no marker. A separate render from P105 (mean difference 3.96).
- P111 B053.1 TARGET (Hadi 5b): CONFIRMED. A ghosted marker splits off the far origin and glides up the shaft. Straight behind it, fan starting ahead.
- P17 B053.1 film: CONFIRMED. Balloon exact. The missing marker is stated (Hadi 5).
- P112 B053.1 TARGET (Hadi 5c): CONFIRMED. Camera on the marker, short arrows fan, dashed straight run behind. Drawn text says "3 local directions"; no count-digit 13.
- P18 B053.1 film: CONFIRMED. Balloon exact. Superseded by P113 (stated).
- P113 B053.1 TARGET (Hadi 5d): CONFIRMED. Marker sliding home, same far shot as P110 by design (F11). The images differ (mean difference 1.34, marker position).
- P19 B054 film: CONFIRMED. Balloon exact. F13 stated.
- P126 B054 TARGET (F13/F11): CONFIRMED. First-print ghost behind the tips, then the same far side shot. The P105 reuse is small and stated.
- P20 B054 film: CONFIRMED. Balloon exact. F11 stated.
- P21 B055 film: CONFIRMED. Balloon exact. F14 stated.
- P134 B055 TARGET (F14): CONFIRMED. The average grows out of the origin in 3 frames; coloured arrows ease to 60%.
- P131 B055 TARGET (Hadi 3): CONFIRMED, and the round-1 quote fix is verified. Full wire set across the top band (carrack and speedboat included); the shaft holds.
- P22 B055 film: CONFIRMED. 2 balloons, exact, clear of the arrows (crop). The missing stream is stated.
- P132 B055 TARGET (Hadi 3, Gemini 3): CONFIRMED. "boatness" lands top-centre under the last wire boat (yacht), with a dashed leader to the average tip.
- P23 B055 film: CONFIRMED. 2 balloons, exact, clear (crop). The "a made-up word" note is drawn.
- P24 B055 film: CONFIRMED. One balloon, exact. It sits just right of the arrowheads without covering them (crop). F15 stated.
- P133 B055 TARGET (F15): CONFIRMED. kind·ness / dark·ness / boat·ness column, ·ness aligned, with a leader.
- P25 B055 film: CONFIRMED. 2 balloons, exact. Tags not covered (crop). F16 stated.
- P135 B055 TARGET (F16, Gemini 3): CONFIRMED. Steady glow, one pulse ring, "reveal 1 of 4", B091.2 recall named.
- P26 B056 film: CONFIRMED. Balloon exact. Hadi 5e gap stated.
- P114 B056 TARGET (Hadi 5e): CONFIRMED. The same ghosted marker reappears as the only glow, about 38° off axis, settling toward P141. The look required for Unit 10 B088.3 is named.
- P27 B056 film: CONFIRMED. Balloon exact.
- P141 B056 TARGET (F13): CONFIRMED. Second-print ghost at about 20% under the opened fan.

## Page-level checks (all pass)
- **Page 1:**
  - "Consolidated: 99%" = 85 done + fresh check 14. The checklist adds up: 15+10+15+10+15+10+5+5 = 85, the → line is 14, and Hadi approval shows 0.0/1, still open.
  - The cover note shows "STAMPED (Hadi 2026-12-14 04:05: "passes 80")".
  - Content ends about 78% down the page. No overflow.
- **Pages 2–3, Visual Choreography & Intent (Gemini 1):**
  - The section opens the PDF and shows the 80% core (camera path in 12 steps, spatial reveals, recurring motifs, what persists) against the 20% freedom.
  - The shared-pack core paragraph on page 2 matches VISUAL_REQUIREMENTS.md line 160 (§ Unit choreography → Unit 5) clause for clause.
  - Boatness is named reveal 1 of 4 (Gemini 3).
- **Gemini 2:** P104 plus P101–P103/P107 (B033 print) and P120 (B040 print): both prints recalled, backgrounds stripped, arrows left as the main characters.
- **Hadi 1–5:** all shown in TARGET panels: P100; P101–P103/P107/P120; P131/P132; P105/P106; P110–P114/P141.
- **Visual narration standard:**
  - Every panel has a written description beside it.
  - VISUAL STORY (pp. 31–33) runs per beat with times, camera, assets and frame positions.
  - WHY IT WORKS (pp. 34–35) is present.
  - Description density is at or above the approved Unit 1 v9 and Unit 4 v7 pages I looked at.
- **Flags page (p. 36):** plain lines, no markdown pipes. H1–H5, F1–F16, Gemini items and row 30145 each map to a panel.
- **Transcript page (p. 37):** B048 hinge plus B049–B056, word for word with the lock (B049.1 silent).
- **Balloons:**
  - All 11 voiced beats: the concatenated balloon text matches the lock exactly (machine compare, normalised).
  - The drawn balloons match that text (read by eye).
  - At most 2 per panel; none covers the subject.
  - The 26 TARGET panels have no balloons, by design.
- **Banned drawn text:**
  - No count-digit "13" drawn. Only ids such as P13/F13, dates and page counters; counts are spelled "thirteen" or the text says "3 local directions".
  - No "road", "highway" or "transformer" on any page.
- **Images:**
  - 53/53 panels carry a real visual.
  - md5: 0 duplicate source images.
  - The closest pair is P110/P113 (mean difference 1.34). They are the same far shot by design (F11) and differ in marker position, as described.
  - P126 frame 2 reuses P105 small, and says so.

## OFF list
None.

## Observations (not defects; recorded for the builder)
1. **Staging-time labels repeat across different pictures.**
   - P11 and P14 are both labelled "staging ref frame 340.8 s". P16 and P17 are both labelled "349.0 s".
   - The staging frames at 340.8 s (10224) and 349.0 s (10470) show the head-on fan and the side view with wire boats.
   - P14 and P17 (and P13, P16, P18) are re-rendered panels for the new beats B052.1/B053.1, which have no staging slot.
   - "How to read" (p. 3) says v5 panels are "matched re-renders on the staging clock", and each description matches its picture. So I do not call this OFF.
   - A label such as "re-render for new beat (borrowed staging time)" would remove the ambiguity.
2. **P121 frame-3 caption clearance.** "≈2.2 s: 3/4 view, 3 dim lit axes" has 1 px of clearance above the blue border at 250 dpi. It is legible and not clipped. Raising it a few px would match the other captions.
3. **Environment:** /tmp (tmpfs, 512 MB) is 100% full, which made my first 100 dpi render fail. I deleted nothing I had not made myself.
