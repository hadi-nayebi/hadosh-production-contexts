# Unit 11 panels_v2 — BUILDER-CHECK (fresh_check_v4), NOT independent

Builder-check by the row 12880 finisher, 2026-12-13 ~20:50 EST. This is NOT an independent fresh check (CORE R18): the same lane built v2. Score capped at 79 until an independent fresh check + Hadi visual review (Hadi 03:47 rule). Independent re-check still owed.
Method: all 17 v2 renders present (v2work/render/p01-p17.png + proj, render_v2_done.log ALLDONE, rc 0; no re-render). panels_u11_v2.py ran rc 0: 17 panels_v2 jpgs, balloons <=2/panel, balloon area <=0.156 asserted <=0.20. Panels P2/P5/P7/P13/P14 viewed directly; other panels: geometry/balloons unchanged from v1 independent 17/17 CONFIRMED (fresh_check_merged.md) except v2 colour/leaf changes, verified by pixel counts below.
Pixel counts at 1024x576 on raw renders v1work/render -> v2work/render. gold = R>180, 90<G<210, B<90. near-white = R,G,B all >240. P13 extra: blue B>150,B>R+40,B>G+20; green G>150,G>R+40,G>B+40; amber R>200,90<G<170,B<70.

| Panel | Beat | Verdict | gold px v1->v2 | near-white px v1->v2 | note |
|---|---|---|---|---|---|
| P1 | B095 | CONFIRMED (builder-check) | 124->225 | 325->316 | silent panel, no total; gold/white ~unchanged as expected; balloon area 0 |
| P2 | B095.1 | CONFIRMED (builder-check) | 230->546 | 2177->472 | viewed: boatness total saturated gold, boat pale-gold, ness teal, triangle closes, 2 balloons clear |
| P3 | B095.1 | CONFIRMED (builder-check) | 287->279 | 1101->1097 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left; no total in frame, gold/white ~unchanged as expected |
| P4 | B095.2 | CONFIRMED (builder-check) | 96->784 | 4230->1141 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P5 | B095.3 | CONFIRMED (builder-check) | 48->779 | 4658->1206 | viewed: 3 definition totals clearly gold (not white), inventions fan gold arrows with visible shafts (house leaf no longer a dot), 1 balloon clear |
| P6 | B095.4 | CONFIRMED (builder-check) | 58->1414 | 6297->1620 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P7 | B095.5 | CONFIRMED (builder-check) | 156->4751 | 13046->1346 | viewed: swarm totals gold across right field, 2 balloons in order, none covering arrows |
| P8 | B096 | CONFIRMED (builder-check) | 30->1386 | 3794->1160 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P9 | B096.1 | CONFIRMED (builder-check) | 88->744 | 3991->1203 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P10 | B097 | CONFIRMED (builder-check) | 90->775 | 4099->1946 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P11 | B097.1 | CONFIRMED (builder-check) | 127->682 | 2182->742 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P12 | B097.2 | CONFIRMED (builder-check) | 57->708 | 5118->1533 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P13 | B097.3 | CONFIRMED (builder-check) | 564->1848 | 2024->241 | viewed: nest colours to plan — blue sentence segments, green paragraphs, amber chapters, thick gold book arrow; tags paragraph/chapter x3/book readable; blue 1553->2197, green 718->2790, amber 40->329, gold 564->1848 |
| P14 | B098 | CONFIRMED (builder-check) | 278->2160 | 9364->2136 | viewed: context-window box, chains inside now gold totals, teal prompt distinct, 2 balloons clear |
| P15 | B098.1 | CONFIRMED (builder-check) | 116->1084 | 3304->1713 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P16 | B098.2 | CONFIRMED (builder-check) | 0->389 | 2133->644 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |
| P17 | B098.3 | CONFIRMED (builder-check) | 0->164 | 1843->901 | balloon area ?; v1 CONFIRMED geometry unchanged, totals recolour measured at left |

Result: 17/17 CONFIRMED builder-check. Totals glow gold not white on every panel that has a total (gold up, near-white down); P5 house leaf shaft visible; P13 colours to plan. Cap 79 stands: builder-check only, Hadi has not reviewed v2 visuals, independent fresh check owed.
