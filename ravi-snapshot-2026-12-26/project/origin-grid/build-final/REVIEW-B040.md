# REVIEW — B040 photo re-exposure (v2 → v3), Unit 4 faded grid

Reviewer: review worker, Dec 23 2026 ~21:50 EST. Nothing changed, no Blender. One mp4 frame decode each (ffmpeg -threads 2).
Inputs: old `unit5-ravi-v2/photos/B040-exposure-v2.png`, new `origin-grid/build-final/B040-exposure-v3.png` (byte-identical copy already at `unit5-ravi-v2/photos/B040-exposure-v3.png`), film `unit4-ravi-v2/deliver/Unit-04-Ravi-v3.mp4` frame 697 (0-based, `select=eq(n,697)`).
Evidence and scripts: `review-B040/` (landmarks, cards.json, diff maps, crops, *.py).

## Verdict: PASS with 1 FLAG (grid lines on the right still visible where they leave the photo edge)

| # | Check | Result |
|---|---|---|
| 1 | Framing unchanged | PASS |
| 2 | Cards/labels/arrows = live U4 v3 f697 | PASS |
| 3 | Grid dissolves, no hard end | PASS inside the frame / FLAG at right photo edge |
| 4 | Nothing else changed | PASS |
| 5 | Card colours | PASS |

## 1. Framing — PASS
`landmarks.py` old vs new (`review-B040/landmarks-v2-v3.png/.json`):
- Viewfinder corners identical: TL (78,49), TR (1201,60), BL (78,657), BR (1201,659); scale 1.000 × 1.000.
- "02" badge box identical: (127,41)–(192,84).
- Origin dot centroid identical: (637.4, 356.7).
- Background phase shift 0,0 px (left bg, right bg, full frame). Max landmark shift 0 px.
- Sign "LANGUAGE MODELS" and the rest of the background: zero changed pixels outside card/grid regions (see 4).

## 2. Match to the live Unit 4 v3 film, f697 — PASS
Frame 697 has the shutter-flash bars (rows 0–19 and 700–719, ~244 grey); those rows are excluded.
- Grade/blur: median |new − film| over rows 30–690 = 1 level. The PNG carries no extra blur or grade relative to the film frame.
- Card boxes (cream-fill mask, x,y,w,h), new vs film:

| card | new v3 | film f697 | old v2 |
|---|---|---|---|
| speedboat | 719,108,181,38 | 719,108,181,37 | 726,107,167,39 |
| longship | 407,118,165,37 | 407,118,165,37 | 429,121,116,30 |
| carrack | 847,169,148,36 | 847,169,148,36 | 867,172,108,30 |
| kayak | 335,194,125,37 | 335,194,125,37 | 352,198,91,30 |
| galleon | 937,254,143,36 | 937,254,143,36 | 957,257,103,30 |
| canoe | 280,259,124,37 | 280,259,124,37 | 296,263,91,30 |
| yacht | 979,321,122,37 | 979,321,122,37 | 995,325,90,30 |
| coracle | 238,378,142,37 | 238,378,142,37 | 257,382,104,29 |
| hovercraft | 917,398,187,36 | 917,398,187,36 | 944,401,134,30 |
| trireme | 732,422,149,38 | 732,422,149,38 | 752,426,109,30 |
| runabout | 181,451,169,38 | 181,452,169,37 | 205,455,121,30 |
| cutter | 762,482,131,37 | 762,482,131,37 | 780,486,95,30 |
| houseboat | 633,543,183,37 | 630,543,186,41* | 640,542,169,39 |

  All 12 boat cards within 1 px. *Houseboat mask in the film merges with a neighbouring stroke; the diff map shows 0 changed pixels on the houseboat card (new vs film), and `crop-cards-right-2x.png` shows them identical.
- Arrows, tip dots, leader lines: the new-vs-film diff map (`diffmap-new-vs-film697.png`, threshold 40) has only 642 px in 6 regions, all on grid lines (below). No arrow or card pixel differs.
- Confirms the known point: old v2 had the pre-resize cards (e.g. runabout 121×30 → 169×38), so old v2 did not match the live v3 scene; v3 does.

## 3. Grid — PASS inside the frame, FLAG at the right edge
Measured per grid row (rows y 345…412), line contrast over local background, and |new − film| where the film has no line (`prof.py`). Crops: `crop-grid-right-4x.png` (4× nearest), `crop-grid-left-4x.png` (4× nearest), `crop-grid-lowcentre-3x.png` (3× nearest), `crop-grid-rightedge-6x.png` (6× nearest, plus the same crop at brightness ×4).
- Film f697 (v3, pre-fade): lines stop abruptly, e.g. row 352 at 70 → 0 levels between x≈1200 and 1240; row 368 at ~20 → 0 by x 1080. That is the old hard end.
- New v3: every line tapers smoothly, no step. Row 368, right side: 67, 62, 56, 47, 36, 25 at x 1040…1240 (step 40). Row 412: 56 → 10. No sample-to-sample drop larger than ~4 levels per 8 px.
- Width kept: line FWHM = 1 px at x 1150, 1250 and 1275 (same as inner lines). PASS.
- Outer lines dim more: at x 1150 inner row 368 peaks 50 levels, outer rows 345 / 412 peak 23 / 29. PASS.
- Left side: lines fade into the bright window; |new − film| falls to the noise floor (~3 levels) by x ≈ 16–24. Dissolves at the frame edge. PASS (marginal, at the edge).
- FLAG — right edge: rows 368 / 377 / 388 still carry 14 / 17 / 15 levels above a background of 2 at x = 1272–1279, so they run off the right photo edge still faintly visible (rows 399 / 412: 9 / 4). They do not end sharply inside the picture; they are clipped by the photo's border, at about 30–40% of their x 1040 strength. On the near-black right background this is faintly visible at 1:1 (see the as-is half of `crop-grid-rightedge-6x.png`). Whether that is acceptable is a judgment: the photo border is a frame, not a line end, but Hadi's wording is "dissolve to nothing". It is what the v4 scene's camera sees, so if it should change, the fade distance on the right (+X) of the v4 grid must shorten (or fade sooner) and B040 be re-exposed; not a photo-only fix. Worth checking the same right-edge behaviour in the live Unit 4 v4 render around f697.

## 4. Nothing else changed — PASS
Old vs new diff (`diffmap-old-vs-new.png`, threshold 24 on max RGB): 54,517 px in 24 regions.
- 12 large regions = the 13 cards and their leader dots (largest: yacht+hovercraft block 907,314 355×133; runabout 174,434; longship 400,111; trireme 695,405; canoe/coracle grid band 140,351; carrack 839,161; galleon 929,247; kayak 328,187; canoe 273,252; cutter 755,476; houseboat 625,535; speedboat 711,101).
- 12 small regions (15–160 px each, max difference 29–79) = grid line tails (e.g. 1133,383; 600,406; 195,328; 79,341; 527,412; 881,408).
- Zero changed pixels at the badge, corners, origin, sign, shelves, window, table, arrows.

## 5. Card colours — PASS
New vs film, per card (median RGB): fill (209,194,165) vs (209,192,164); ink (28,20,12) vs (29–30,17–18,5–7); border (113,104,91) vs (108–116,95–103,78–90). All 13 cards. Dark ink on cream, contrast about 10:1. Grey borders, same as the live scene; differences are within mp4 chroma noise (≤6 levels).

## For the Unit 5 photo-02 underline refit
Use the v3 card boxes above. Runabout 181,451,169×38; yacht 979,321,122×37; galleon 937,254,143×36; cutter 762,482,131×37; speedboat 719,108,181×38 (photo pixel coordinates, before the Unit 5 print transform).
