# Unit 7 storyboard v1 — INDEPENDENT fresh picture check
Checker: fresh subagent (did not build the PDF), 2026-12-13 ~03:40 EST.
PDF: ~/workspace/your_files/section-zero/unit-07-storyboard-v1.pdf, sha256 8f4103524bd18d782cf1117a37d8c16e77c44fb0af9cf57e2dd358a5fc58cd43, 15 pages, 20 panels (pages 2–5). Not edited.
Method: pages rendered from the embedded 300 dpi page images, every panel cropped and viewed. Arrowheads counted with the visual-grounding counter, which counts *visible* heads. Balloon text compared word for word with TRANSCRIPT_LOCKED.md. Clearance is approximate, measured by eye at 300 dpi.

## Result: 13 CONFIRMED · 7 OFF · 0 MISSING
Every panel has an actual visual: no black, void, placeholder or proposal-only panels. All balloon text is exact, with at most 2 balloons per panel. Most balloons sit about 8 px or more from the bezel.
The OFF panels are concentrated in the house local-space beats (B067, B068, B068.1): the 13-arrow rule fails, plus one label is covered.

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | CONFIRMED | Film frame, 13 arrows, cabin 48 m²/75 yr + manor, balloon exact. Minor: the balloon top grazes the lowest arrowhead. |
| P2 | B066 | CONFIRMED | Film frame, 13 arrows, age/floor-area axes, balloon exact. Same frame as P1, 3.3 s later, with axis labels added (near-duplicate base). |
| P3 | B067 | **OFF** | Only **11** arrowheads visible; a local space must show 13 (the cottage and cabin tips overlap and others are lost). Two balloons exact. |
| P4 | B067 | **OFF** | **12** arrowheads visible. A ghost/doubled text artifact sits under the "timber cabin" label (residue of a second label). "?" chip OK, balloon exact. |
| P5 | B068 | **OFF** | Tilted plane: only **8** distinct arrowheads readable (crowded and overlapping). The "age" label's leader points at the origin beside the rising *material* arrow, so the in-plane age axis reads ambiguously. Balloon exact. |
| P6 | B068 | **OFF** | The balloon **covers the "wood" label** (lower half hidden). 13 coloured arrows, balloon exact. |
| P7 | B068.1 | **OFF** | **12** arrowheads visible (TRANSCRIPT visual note: 13 arrows at the local origin). The cabin/cottage split works: white double arrow, cabin up and cottage down. Balloon exact. |
| P8 | B068.1 | **OFF** | **12** arrowheads visible (wood 4 / brick 4 / stone 4) on three stacked material layers; 13 needed. Balloon exact. |
| P9 | B071 | CONFIRMED | House shaft with converging local cluster; houseboat, boatness and dashed step. The house cluster touches the balloon's left edge (minor). |
| P10 | B076 | CONFIRMED | Material-coloured bundles near the house tip; "differences don't vanish". The origin is off-frame (close-up). |
| P11 | B076 | CONFIRMED | Wood, brick and stone dashed steps carried to the origin; balloon exact. |
| P12 | B073 | CONFIRMED | Houseboat step toward house; two balloons exact. Same base as P9/P11/P13–P15 with overlays (near-duplicate base). |
| P13 | B073 | CONFIRMED | Patrol, sport and transport dashed steps labelled; balloon exact. |
| P14 | B075.1 | CONFIRMED | Same as P13 plus "home"; balloon exact (near-duplicate of P13). |
| P15 | B072 | CONFIRMED | Both clusters on one glowing origin; balloon exact. Collage issue: on page 4, P15 is the large lead panel, so it reads **before** P11–P14 although B072 comes after B075.1. Page 3 shows the same pattern, with P8 as the large panel. |
| P16 | B078 | CONFIRMED | 13 labelled directions (wood, brick, house, home, boat, patrol, sport, transport, speed, age, size, floor area, stone). |
| P17 | B081 | CONFIRMED | Wood and stone lean toward "nature"; two balloons exact. |
| P18 | B081 | CONFIRMED | "Things people make" and "how we describe" family labels; two balloons exact. |
| P19 | B082 | CONFIRMED | "Things people do" added (four families); two balloons exact. |
| P20 | B079 | CONFIRMED | 13 labelled directions plus faint extra arrows ("room for many more"); two balloons exact. |

Cross-panel notes, not counted as OFF:
- Near-duplicate bases: P1/P2 and P9/P11–P15 (one scene with added overlays). These are progressive builds, not identical copies, but Hadi has questioned repeats before. Consider varying the camera or crop.
- Lettering glitch: the font renders "th" (and sometimes "n") in a different, italic-looking glyph (e.g. "these", "them", "things", "nature"). This is cosmetic.
- No doubled arrows were found apart from the intended overlapping cabin/cottage pair (P3/P4) and the boat cluster shafts.

## Data issue (B067 cabin vs cottage)
- The locked transcript **does** say it: B067 "A timber cabin and a stone cottage land close together. Same size, same age. What would tell them apart?" (TRANSCRIPT_LOCKED.md, B067 row).
- The source data contradicts it. ChatGPT intake home_space.py, mirrored in newvis_u07.py HOMES, has timber cabin 48 m²/75 yr and stone cottage 65 m²/143 yr. That is not the same size or age; the cottage is nearly twice as old.
- The PDF does not put both at 55/82. newvis_u07.py:97 moves only the cottage to a PROPOSED (55, 82); the cabin stays 48/75. So P3/P4/P7 show them close, not identical, and no numbers are printed on those panels. P1/P2 film frames print "timber cabin / 48 sq m, 75 yr".
- Which is correct: the **locked line governs**. Hadi locked it, and changes are ALT-only unless he asks. The data must be changed to fit it, via a data ATOM on the intake/seeded home row. The cottage should be set to roughly the cabin's values (about 48–50 m², about 75 yr), so that "same size, same age" is actually true. The 55/82 placeholder is only "close", and any printed numbers would show the mismatch. Until that ATOM lands, the current film/intake data (65/143) is wrong for this line.
