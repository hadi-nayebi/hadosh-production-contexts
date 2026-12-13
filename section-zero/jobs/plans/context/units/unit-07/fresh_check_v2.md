# Unit 7 storyboard v2: independent fresh panel check
Checker: a fresh subagent that did not build the PDF, 2026-12-13 07:23 EST.
PDF: ~/workspace/section-zero/polish/plans/context/units/unit-07/out/u07_v2.pdf, sha256 ff853335dba3067381d4a8abba545b1c6d4d21d18fb76d50c8bb4401b5d28994. The file has 16 pages (the brief says 15). The 20 panels sit on pages 2–5, 5 per page: one large lead panel plus 4 small panels. The PDF was not edited.

Method:
- **Rendering:** I extracted the embedded 300 dpi page images (3508×2480) for pages 2–5. I found the panels from their dark rectangles, cropped all 20 and viewed every one.
- **Arrowheads:** counted with the visual_grounding counter (format count). Dense clusters were re-checked by eye on zoomed crops (P7, P8).
- **Balloon text:** compared word for word with TRANSCRIPT_LOCKED.md.
- **Clearance:** measured by code at 300 dpi page pixels. I took the gap from the balloon's outer dark outline to the nearest bright picture pixel (arrow, label or prop). Every close case was confirmed on a 6× zoom.
- **Bezel:** small-panel balloons have their cream fill 10 px from the panel edge and an outline of about 4–5 px. That leaves about 6 px, which is at the limit but not counted OFF. Large-panel balloons are about 16 px from the bezel.
- **Hadi's 3D rules:** judged against his two annotated images (034502 "No fan"; 034141 style ✗/✓).

## Result: 1 CONFIRMED · 19 OFF · 0 MISSING
The main failure is rule 4. In 16 of the 20 panels, at least one balloon touches or nearly touches an arrowhead or a direction label (0–5 px, rule is ≥6 px). The house local spaces also fail rule 1 in P1, P2, P4 and P8, which show only 12 visible heads.

All balloon text matches the locked transcript exactly: 20 of 20 panels, in beat order, with at most 2 balloons per panel. Page lead panels are in story order (P1, P6, P11, P16). The house numbers are consistent: cabin and cottage 48 sq m / 75 yr ("both"), stone manor 284 sq m / 135 yr. No panel is an identical duplicate. The lettering has no italic or odd "th"/"n" glyphs.

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | **OFF** | **12** home arrowheads visible (rule 1 needs 13). Style: all 13 home arrows are one flat beige with no colour or glow, and they spread to one side like a fan (rule 2 risk). Text exact. Min clearance about 20 px. Manor 284/135 and cabin 48/75 correct. |
| P2 | B066 | **OFF** | **12** arrowheads visible (rule 1). Same flat beige half-fan as P1. Text exact. Min clearance about 20 px. |
| P3 | B067 | **OFF** | A beige arrowhead points into the "A timber cabin…" balloon about **5 px** from its outline (rule 4, needs ≥6). 13 heads. Both balloons exact; the left balloon is clear by 16 px. "both: 48 sq m, 75 yr" correct. Flat beige style as P1. |
| P4 | B067 | **OFF** | **12** arrowheads visible (rule 1). An arrowhead touches the "What would tell them apart?" balloon (about **1 px**, rule 4). Text exact. |
| P5 | B068 | **OFF** | An arrowhead tip is about **1–2 px** from the balloon (rule 4). 13 home heads plus the pale "material" arrow (14 counted). Text exact (first B068 sentence). |
| P6 | B068 | CONFIRMED | 13 coloured arrowheads (counter = 13), with the wood/brick/stone legend. Text exact (second B068 sentence). Min clearance about 62 px, bezel about 16 px. Note: the arrows still spread across one half-plane with flat fill. They do bend at the origin and the end-on cone heads show 3D geometry, so I did not count it as a 2D fan. |
| P7 | B068.1 | **OFF** | An arrowhead touches the bottom of the "Now the cabin and the cottage pull apart." balloon (about **1 px**, rule 4). Heads: 13 on the zoom check (the counter found 12 plus the 2 heads of the white split marker). Text exact. |
| P8 | B068.1 | **OFF** | **12** arrowheads visible (wood 4 / brick 5 / stone 3; the stone tips overlap). A pink arrowhead is about **1 px** from the balloon (rule 4). Text exact. |
| P9 | B071 | **OFF** | The thin heads of the converging house cluster touch the balloon's left scallop (about **0–1 px**, rule 4). Text exact. |
| P10 | B076 | **OFF** | The "brick" label touches the balloon (about **2 px**, rules 4 and 9). Text exact. |
| P11 | B076 | **OFF** | The "brick" label at the house tip touches the balloon (about **1–2 px**, rules 4 and 9). The wood, brick and stone labels each appear twice, at the house tip and on the copies at the origin (doubled labels, rule 9). Text exact. |
| P12 | B073 | **OFF** | The "brick" label is about **2–3 px** from the "The boat map left steps too." balloon (rules 4 and 9). Both balloons exact; the left balloon is clear by 20 px. |
| P13 | B073 | **OFF** | The "brick" label is about **2 px** from the balloon (rules 4 and 9). Text exact. |
| P14 | B075.1 | **OFF** | The "brick" label is about **2 px** from the balloon (rules 4 and 9). Text exact. The visual is near-identical to P13; only the balloon changes. |
| P15 | B072 | **OFF** | The "brick" label is about **2 px** from the balloon (rules 4 and 9). Text exact. |
| P16 | B078 | **OFF** | The "stone" label sits about **3 px** under the balloon (rules 4 and 9). 13 heads and 13 labels (counter). Text exact. Minor: the age shaft crosses the "speed" label. |
| P17 | B081 | **OFF** | The "house" label is about **1–2 px** from the "Wood and stone come from nature." balloon (rules 4 and 9). 13 labelled directions. Both balloons exact; the left balloon is clear by 54 px. |
| P18 | B081 | **OFF** | The "stone" label is about **3 px** above the "Size, age, and speed…" balloon (rules 4 and 9). 13 labelled directions. Both balloons exact. |
| P19 | B082 | **OFF** | The "stone" label is about **3 px** above the "They're things people do." balloon (rules 4 and 9). 13 labelled directions. Both balloons exact. |
| P20 | B079 | **OFF** | The "stone" label is about **3 px** above the left balloon, and the "patrol" label and arrowhead are about **3 px** above the right balloon (rules 4 and 9). 13 labelled directions plus faint "room for many more" arrows (allowed). Both balloons exact. |

Cross-panel notes, not counted as OFF:
- **Style, P1–P5:** the house local space is a single flat beige with no glow. It spreads across one half-plane, which is closer to Hadi's crossed-out fan than to his ✓ example. P6–P8 add colour, but the fill is still flat. P9–P20 are in the film style: coloured arrows, origin halo, dark void.
- **Near-duplicate bases:** P12–P15 share one scene with added overlays, and P14 is nearly identical to P13.
- **Missing caption chip:** P18 and P19 have no red caption chip inside the picture; P20's chip is at the top.
- **Fix suggestion:** most OFFs go away if each balloon is moved or shrunk by about 6–10 px, away from the nearest label or arrowhead (often "brick" or "stone"), and the 13th head is made visible in P1, P2, P4 and P8.
