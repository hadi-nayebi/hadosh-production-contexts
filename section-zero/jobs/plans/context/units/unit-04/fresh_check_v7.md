# Unit 4 — fresh visual check v7 (P17, P18 v4 panels + lettered page 2)

- Checked: 2026-12-13 02:02 EST (07:02 UTC), independent fresh checker (subagent), no images edited.
- Files looked at (/tmp/u4fc/): A_p16_v3_approved_panel.jpg, B_p17_v4_panel.jpg, C_our_frame_B046_304.7s.jpg, D_our_frame_B047_310.1s.jpg, E_our_frame_B045_298.4s.jpg, F_p18_v4_panel.jpg, H_cut_300.8.jpg, H_cut_303.4.jpg, H_cut_305.2.jpg, I_lettered_page-2.jpg (plus zoom crops of B and I made in /tmp). G_our_frame_B048 and H_cut_302.2/304.6/305.8 were listed but not opened; the requirements for those were judged from the other files.

## P17 (B047), verdict: OFF

What passes:
- Composition: tray, flower, all 13 tags, houseboat/cutter tags, book and card line up with C/D/E and P16 to within a few pixels. The left shift and shrink from the earlier version are fixed.
- Comic look matches P16. There are 6 dashed orange trial arrows fanning between the axes, and the lower ones fade. No extra objects.

What fails:
1. **There aren't three perpendicular axes.** At the origin (about x 632, y 580 in a 1280×720 panel) only two teal arrows show: one up and one to the right. The horizontal line just runs left to the foot of the flower stem (about x 500). Below the origin there's a short teal stub with no arrowhead. There is no third, depth axis on the tray. The tick square at the stem foot makes the flower's own stem read as an "axis", so the panel shows two parallel verticals and one horizontal, not three axes at mutual right angles.
2. **The axes don't meet at a tray corner.** They meet in the middle of the tray.
3. **A ground-truth element is missing.** The handwritten tray label "[ size, history, speed ]" is in C, D and E (and in P16 with "?") but not in P17. Under the composition-match rule it should stay.

Fix: draw a clear third teal axis with an arrowhead going into depth along the tray surface, at true right angles to the other two. Put the corner on the tray, with one tick square for each pair of axes. Don't hang the tick off the flower stem. Restore the "[ size, history, speed ]" label where it sits in C, D and E.

## P18 (B048), verdict: CONFIRMED

- It is a near 1:1 match to H_cut_303.4: tray corner at lower left, teal arrow ends with galleon/carrack tags at upper left in the same places, the small cream retro computer with wood-grain case and keyboard at right, a dark screen with one tiny dot, and a blurred room with stool, shelf and vases.
- There's no black glowing circle, void, portal or any other invented object.
- The comic linework and colour match P16.
- Horizontal motion streaks across the background read as the camera panning toward the computer, which matches the cut's move (300.8 → 303.4 → 305.2 push-in). They are motion marks, not objects.
- Minor style note, acceptable: the tags are opaque cream with outlines, where the cut's are semi-transparent.

## Balloon check (I_lettered_page-2), verdict: FAIL on P17 reading order; text and clearance pass

- Text: P17 is "Where could its arrow go? There's no direction…" + "…left in this room that's perpendicular to all three." and joins exactly to the B047 line. P18 reads "Let's step inside the computer and look at our map another way.", exact.
- Clearance: no balloon covers or touches drawn content. The P17 right balloon sits only about 4–6 page px from the galleon tag (right edge) and carrack tag (top). The P17 left balloon sits about 3 px below the runabout tag and about 8 px from the kayak tag. The P18 balloon is about 7 px right of the galleon tag. All are tight but clear.
- **Reading order is the problem.** In P17 the first half of B047 is in the top-right balloon and the continuation is in the left balloon. Comics are read left to right, so a reader's eye goes to the left balloon first and reads "…left in this room that's perpendicular to all three." before the question. The ellipses help but nothing links the two balloons. Fix: put the first half on the left and the continuation on the right, or join them with a visible connector.
