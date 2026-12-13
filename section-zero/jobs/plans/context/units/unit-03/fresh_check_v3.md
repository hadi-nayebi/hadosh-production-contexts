# Unit 3 storyboard v3 — fresh check
checker = fresh worker (did not build these images) · time: Sun Dec 13 00:18:38 EST 2026
Method: images read one or two at a time (frame, then panel); pixel diff + colour sampling to back up visual reads; balloon/label overlaps checked on zoomed crops. No image or build file edited.

## Task A — panels_v2b vs groundtruth/v1
| Panel | Verdict | Notes |
|---|---|---|
| p14 | CONFIRMED | kayak teal (matches frame), canoe brown, dinghy, galleon, yacht, 3 brown arrows, green dashed drop lines + dots all match. Mean diff 10.1/765. |
| p15 | CONFIRMED | same as p14 with kayak/canoe moved up; kayak teal as in frame. |
| p16 | CONFIRMED | two dark arrows to kayak/canoe, three faded arrows, kayak teal; matches. |
| p19 | CONFIRMED | brown ellipse round kayak+canoe, dashed brown projection lines, dark arrow to yacht, kayak teal; matches. |
| p21 | CONFIRMED | 12 tags all cream in frame AND panel (frame has no greyed tags); green kayak/canoe bars, brown arrows, dots match. |
| p22 | CONFIRMED | green canoe↔hovercraft bar, kayak arrow, all tags cream as in frame; no greyed/invented tags. |
| p23 | CONFIRMED | groundtruth p23 is byte-identical to p22 (md5 2d9e2434…; static frame 218.57 vs 219.97 s) and panel p23 is byte-identical to panel p22 (md5 31ef42db…), so same verdict. |
| p31 | OFF | Axis lines and axis labels recoloured: frame axes are faint grey-green (darkest ≈ RGB 119,129,107) and "History"/"Size" labels grey-brown (≈123,116,93 / 126,120,101); panel axes are saturated dark green (≈71,96,69) and both labels green (≈93,104,78 / 93,110,84). Slanted tan line, base green segment, arrowheads, boats and [6, 2] tag match. |

## Task B — collage pages (/tmp/u03chk)
Panel placement (each exactly once, 33/33, no repeats, none missing):
- pg-02: P1, P2, P3, P4, P5, P6
- pg-03: P7, P8, P9, P9a, P10a, P10
- pg-04: P11, P12, P13, P14, P15
- pg-05: P16, P17, P18, P19, P20
- pg-06: P21, P22, P23, P24, P25
- pg-07: P26, P27, P28, P29, P30, P31

All balloon words match TRANSCRIPT_LOCKED.md exactly (P1 "You guessed it right." = the hinge-in line listed in the file). Every panel has ≤2 balloons.

| Page | Verdict | Notes |
|---|---|---|
| pg-02 | CONFIRMED | words exact; P6 lower balloon sits on grid between labels, covers nothing. |
| pg-03 | OFF | P7: lower balloon ("Picture one with a modern design, about as big as the galleon.") clips the descenders of the "Longer history" label (bottom of "g" and "y" cut by the balloon edge). Words, counts, tags otherwise fine. |
| pg-04 | CONFIRMED | P14 lower balloon sits just above "Longer history", not covering. |
| pg-05 | CONFIRMED | P17 / P19 balloons clear of labels on zoom. |
| pg-06 | CONFIRMED | P21 lower balloon just above "Longer history"; P25 balloon clear of carrack tag. |
| pg-07 | OFF | P28 and P30 number/time tags are cut off by the red status badges: P28 reads "P28 · B035 · spoken 237.26–2…" and P30 reads "P30 · B035.1…" (time/frame illegible). |

Timeline page pg-08 (not one of the six, noted only): P30 "spoken 249.90–252.90 s, frame 249.7 s" puts the frame before the spoken start and overlaps P31 (spoken 250.22–251.08); likely because the B035.1 slot is proposed (+3 s shift). The panel labels 29/30/31 are crowded at the right end but readable.

Panels: 7/8 confirmed · Collage pages: 4/6 confirmed
