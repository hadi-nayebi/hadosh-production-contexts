# Unit 7 storyboard v3: brief for an independent fresh panel check

You did not build this PDF. Check it from the PDF and the transcript only. Do not edit the PDF or any panel.

## Inputs
- PDF: ~/workspace/section-zero/polish/plans/context/units/unit-07/out/u07_v3.pdf. 16 pages; pages 2–5 hold the 20 panels (P1–P20) as collage pages.
- Balloon boxes are listed (as panel fractions) in out/build_v3b.log lines "P<n>: ... box (x0, y0, x1, y1)".
- Locked transcript: ~/workspace/section-zero/polish/plans/context/units/unit-07/TRANSCRIPT_LOCKED.md (13 beats in order: B066, B067, B068, B068.1, B071, B076, B073, B075.1, B072, B078, B081, B082, B079).
- Previous independent check, for format: ~/workspace/section-zero/polish/plans/context/units/unit-07/fresh_check_v2d.md (a v2 check; do NOT copy its verdicts — v3 has new pictures).
- Hadi's annotated examples of right and wrong: ~/workspace/user/files/tempFileForShare_20261213-034502_10_n2nx.jpg (2D fan crossed out; his sketch shows a bundle of lines arriving and bending near a dotted-circle origin into 3D directions) and ~/workspace/user/files/tempFileForShare_20261213-034141_8_c6bn.jpg (thin flat diagram ✗; thick glowing 3D arrows in a dark void with a yellow origin glow ✓).

## Panel → beat map
P1–P2 B066 · P3–P4 B067 · P5–P6 B068 · P7–P8 B068.1 · P9 B071 · P10–P11 B076 · P12–P13 B073 · P14 B075.1 · P15 B072 · P16 B078 · P17–P18 B081 · P19 B082 · P20 B079.

## Rules (each panel passes all of them, or it is OFF)
1. Every house local space (P1–P8) shows exactly 13 home arrowheads from one local origin. Count visible heads (the visual_grounding count tool is fine). Extra marked elements do not count: P5's pale "material" arrow and P7's white double-headed split marker. The concept space (P16–P20) shows exactly 13 labelled directions; P20 adds faint thin "room for many more" arrows, which are allowed.
2. Hadi's 03:47 rules: no 2D fans; arrows are real 3D geometry (thick tubes with cone heads, perspective, depth); local spaces bend near the local origin into 3D directions; no flat planes, no shaded areas or haze, no axis lines; film style (dark void, glowing coloured arrows, soft origin halo).
3. Balloon text matches TRANSCRIPT_LOCKED.md word for word for that beat. The beat's lines may be split across the panels of the same beat.
4. At most 2 balloons per panel. Every balloon stays ≥6 px (at 300 dpi page pixels) clear of picture content (arrows, labels, props) and of the bezel.
5. No contradicting numbers: the timber cabin and stone cottage both read 48 sq m, 75 yr wherever numbers are printed (locked B067: "Same size, same age"). Stone manor 284 sq m, 135 yr.
6. Each panel image appears once; no duplicate panels.
7. Pages read in locked beat order (the large lead panel must not come later in the story than the panels after it on that page).
8a. FULLY VISIBLE HEADS (new strict rule for v3): every one of the 13 heads in each local space must be fully visible — not half-hidden behind or on top of another shaft or head. A head ~50% covered is OFF (v2 had this in P1–P6).
8b. Each local space (P1–P8) opens ALL ROUND the local origin in 3D, not mostly to one side like a wide fan. Arrows read as lit, shaded 3D tubes with shaded cone heads (highlights/shading visible), not flat emission-only lines.
8. Lettering: no italic or odd glyph fallbacks (check "th", "n").
9. Labels are not covered by balloons or doubled.

## Output
Write ~/workspace/section-zero/polish/plans/context/units/unit-07/fresh_check_v3.md:
- a header (checker, time, PDF sha256, method);
- a line `## Result: N CONFIRMED · M OFF · 0 MISSING`;
- a table with columns `| Panel | Beat | Verdict | Reason |`, Verdict exactly `CONFIRMED` or `**OFF**`, with head counts and the minimum balloon clearance per panel.

Report the counts and every OFF reason in your final message.
