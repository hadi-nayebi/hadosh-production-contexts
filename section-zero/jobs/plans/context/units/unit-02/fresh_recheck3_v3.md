PANELS CONFIRMED 3/26
COLLAGE PAGES CONFIRMED 0/5
PANELS SEEN ONCE: yes

# Unit 2 v3: fresh strict re-check 3 (2026-12-13, independent worker)

Method: every panel compared with its frame (groundtruth/v1, v2 for p20a/p21a) using PIL crops at 3x–6x. Also ran pixel checks: the axis profile on rows 450–459 per column (comic vs frame), a scan for small blobs on plain felt away from object edges (panel outside the frame's local 5px range by >30), and a scan for halos in a 3–10 px ring around objects. All coordinates are 1280x720. Allowed styling (ink outlines, cel felt/wood, rim dashes) was not counted as a fault. Wood grain cracks inked in the top-left corner (~275–300, 50) show on most panels. I treated these as allowed wood cel styling.

Re-check of earlier reported faults: the axis on P3, P5, P10, P12, P13 and P14 is now pixel-identical to the frame (dL = 0 in every 20 px column from x 300 to 1100). The P5 '4' disc specks and the axis smudge are gone. The P13 yacht-pin diamond is gone, and 'anything' (945–1070, 350–375) is as sharp as in the frame. The P12/P13/P14 ruler specks are gone. New and remaining faults are below.

## Panels
- P1 (p01): CONFIRMED. Tray, book and keyboard match. The only differences are ink outlines and the rim dashes (bottom rim ink 414–780, 636 is allowed rim styling).
- P2 (p02): OFF. The axis is not the frame's solid line. The left end is smeared/blurred at x 296–330, y 450–460 (min luma 44–62 against 54–58 in the frame). The right end is faded and blurred at x 1040–1090, y 450–460 (60–67 against 54). Along its length the line is two-tone and broken: a black core with green dashes, e.g. 330–1040, y 452–457 (green channel +10 to +19 against the frame).
- P3 (p03): OFF. The axis is fixed, but there are grey diamond specks on the felt around the yacht at (600–700, 270–335). Examples: (647,332), (661,279), (637,277), (676,333). The yacht hull is posterized and blotchy, with portholes smeared into dashes at (600–690, 300–325). None of this is in the frame.
- P4 (p04): OFF. Axis: left end smeared at 296–330, y 450–462. Right end faded at 1040–1090 (61–66 against 54). The line is black with broken green dashes along 330–1040 (dL −26 to −46). The yacht pointer pin is drawn darker where it meets the axis (~602–612, 440–452).
- P5 (p05): OFF. The axis and the '4' disc are now clean. Grey specks along the bottom outline of the galleon hull at (965–1012, 395–400), e.g. (1005,339) bright. These are not in the frame.
- P6 (p06): OFF. The whole axis is black with broken green dashes instead of solid dark green: 330–1040, y 452–457 (dL −24 to −49). The left end is blurred (296–330) and the right end fades out (1040–1090). Numerals '2' and '4' are darker and flatter than the frame (450–780, 470–530).
- P7 (p07): OFF. This is the same image file as P6 (identical md5), so it has the same axis faults: black/dashed line at 330–1040, y 452–457, blurred left end 296–330, faded right end 1040–1090.
- P8 (p08): OFF. Axis: black core with green dashes along 330–1040 (dL −14 to −27, green +13 to +20). Left end blurred at 296–330, right end faded at 1040–1090. A black dot under the ruler hinge where it meets the axis (~570, 457), which the frame lacks.
- P9 (p09): OFF. Axis: two-tone/dashed at 330–1040 (green +20 to +32). Left end blurred at 296–330, right end faded at 1040–1090. Black dots on the axis at the ruler ends: (~659, 446) under the '4' pin and (~984, 446) under the '8' end. Bright halo glows around the galleon (901–977, 192–343) and the yacht (632–729, 255–308) that the frame lacks.
- P10 (p10): OFF. The axis is fixed. The canoe interior is posterized into blotches at (470–560, 300–330). Grey specks around the yacht at (640–720, 270–335), e.g. (709,331). Specks around the galleon hull bottom at (830–900, 255–280), and a bright blob at (847,184) on the galleon. None are in the frame.
- P11 (p11): OFF. Axis: black/dashed at 330–1040 (dL −13 to −28). Left end blurred at 296–330, right end faded at 1040–1090. Black dots at the ruler/axis meeting points (~658, 446) and (~984, 446). Halo glows around the galleon (467–540, 189–267), the yacht (630–731, 260–307) and the canoe (916–995, 275–286). Specks at (651,333), (959,338), (642,332).
- P12 (p12): OFF. The axis and ruler are fixed. Grey specks/diamonds around the yacht (620–700, 270–345), e.g. (647,332), (676,334). Specks under the galleon hull (400–520, 340–350). A white notch/flecks beside the clamp stem at (~970–1000, 188–200), e.g. (997,193). The clamp bar's left end carries an extra dark ink band at (~880–948, 250–258). The frame has none of these.
- P13 (p13): OFF. The axis, ruler, yacht pin and 'anything' are fixed. Grey specks under the galleon hull at (445–480, 338–345), e.g. (456,340), (476,340). Grey diamond specks on and around the yacht at (620–700, 270–335), e.g. (661,279), (637,277).
- P14 (p14): CONFIRMED. The axis is identical to the frame (dL 0 across the line), and the ruler and '4' pin match. The felt/wood differences are allowed cel styling only.
- P15 (p15): CONFIRMED. Empty tray. Only the felt cel softening differs.
- P16 (p16): OFF. Halo glows around the galleon (846–888, 220–354) and the yacht (619–728, 280–314). Specks around the yacht at (667,275), (693,277), (745,333), (693,335), (648,331). Bright specks on the galleon at (962,218), (959,247), (945,255), (960,260).
- P17 (p17): OFF. Halo around the galleon (846–935, 157–353) and the yacht (619–775, 259–315). Bright flecks above the yacht at (699,277) and (667,275), up to +173 luma. Specks at (962,218), (960,260), (944,353).
- P18 (p18): OFF. Halo around the galleon (845–935, 159–356) and the yacht (619–781, 259–316). Bright flecks at (698,277) and (667,275). A pale smear band under the 'galleon' and 'canoe' tags at (905–992, 350–361) and (404–448, 349–357). Specks on the galleon at (958,247), (963,204), (962,218), (960,260).
- P19 (p19): OFF. Halo around the galleon (845–934, 160–345) and the yacht (619–780, 258–316). Flecks at (672,275), (692,276). Specks on the galleon at (958,247), (960,260), (949,216).
- P20 (p20a): OFF. Halo around the galleon (845–938, 156–347) and the yacht (621–780, 258–315). Specks at (750,332), (995,338), (690,336), (698,277), (668,275), (954,245), (863,253).
- P21 (p20): OFF. Dark flecks over the yacht's upper deck at (669,275) and (689,277), not in the frame. The yacht hull halo at (626–728, 294–315).
- P22 (p21a): OFF. The '4' disc (509–626, 357–406) is a darker, flat green and lacks the frame's lighter textured disc (dk 46). Bright patches beside the disc and tag at (589,398), (613,374), (568,403). Halos around the yacht (582–727, 270–344) and the galleon (845–888, 220–356). Specks at (959,245), (672,275).
- P23 (p22): OFF. Dark flecks on the yacht deck at (667,275) and (688,277), not in the frame. Halo under the yacht hull at (646–707, 302–315).
- P24 (p23): OFF. Halo around the galleon (845–936, 156–355) and the yacht (621–781, 258–316). Specks at (751,332), (685,336), (995,338), (669,275), (689,276), (951,354), (917,353).
- P25 (p24): OFF. Specks at (751,332), (997,337), (685,336), (696,277), (667,275). Halos around the yacht (621–725, 278–314) and the galleon (845–919, 175–351). The galleon slider clip is drawn as a doubled outline at (~830–870, 560–590), compared with the frame's single clip.
- P26 (p25): OFF. Halo around the galleon (845–937, 157–354) and the yacht (620–780, 258–315). Flecks at (698,277), (667,275), (685,335), (648,331). The galleon slider clip outline is doubled at (~830–870, 560–590), as in P25.

## Collage pages (balloon text was checked against MAP at 150 dpi; every balloon matches MAP word for word; ≤2 balloons per panel everywhere; no balloon covers the boats, tags, axis or rail)
- Page 2 (collage-02, P1–P5): OFF. Panels P2, P3, P4 and P5 are OFF. Text and balloons are fine. The P4 tag strip sits inside the art just under the balloon, at collage px ~(65–230, 343). It is clear of the objects.
- Page 3 (collage-03, P6–P10): OFF. All five panels are OFF. Text is fine. P6 and P7 use the identical image (allowed, because the two frames are identical).
- Page 4 (collage-04, P11–P15): OFF. P11, P12 and P13 are OFF. Text is fine. P11 has both MAP sentences in one balloon, which is allowed. The tag strips on the small P11/P12 panels are only just readable at 150 dpi.
- Page 5 (collage-05, P16–P20): OFF. All five panels are OFF. Text is fine.
- Page 6 (collage-06, P21–P26): OFF. All six panels are OFF. Text is fine. P23 uses two balloons, top and bottom, and both are clear of the picture. The P24/P25/P26 tag strips sit at the bottom edge of the art and do not touch the objects.

## Panel coverage
Each of P1–P26 appears exactly once: page 2 = P1–P5, page 3 = P6–P10, page 4 = P11–P15, page 5 = P16–P20, page 6 = P21–P26.

## Fix pattern (two causes cover almost every OFF)
1. The axis in P2, P4, P6, P7, P8, P9 and P11 is still the cel version: black core with green dashes, blurred left end at x 296–330, faded right end at x 1040–1090, and black dots at the ruler ends (~658/984, 446). The same fix that made P3, P5, P10, P12, P13 and P14 pixel-identical has not been applied to these panels.
2. The boat stylization adds grey diamond specks around the yacht (~620–750, 270–340), specks and pale halos around the galleon (~845–1000, 155–360), and posterized blotches inside the canoe and yacht hulls. This affects P3, P5, P9–P13 and P16–P26. Pasting the frame's boat pixels back inside each boat's outline, as was done for the axis, would clear these faults.
