W32 / U6-32 done: one warm glow pulse on the little step arrow (shaft + head) on "direction" F1545, Units 1-5 mechanism (u6lib.add_glow, as Unit 5 W06 lit arrowheads on "direction.").
What the viewer sees: as Hadi says "that direction", the step arrow flares from cream to bright white with a warm halo, holds a fifth of a second, and settles back before "come from?".
Lands full at F1545 (+0), holds to F1551, rest again F1559; keys only F1539-1559, so nothing reaches F1560 or the F1614-1624 cut. Colour RGB only: no alpha, transform or scale change, no blink.
Peak parameter is 3.0, not the usual 0.3-0.6: the step is already near-white cream, so 0.6 was invisible at 640 px. Extra red above 1 only feeds the bloom; the core goes to white (0 clipped px at rest, 1465 white px at peak, i.e. the line itself).
Contrast line vs background: 15.4:1 at rest -> 16.4:1 at peak; halo box +7.3 levels. Never less visible than rest. Eye check at 640 px: visible but tasteful (view640_rest_vs_peak3.png).
Code: other objects' curve signature identical; fresh copy gives identical result; re-run refused by guard; F1539/1559/1560 pixel-identical to Cut 16.
Render range for coordinator: F1540-1558. Time ~3.7 min vs 10 min estimate.
