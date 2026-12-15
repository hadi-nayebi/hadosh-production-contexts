# UPDF-U07-DESC-KEEPOUT-2243 · row 64974 · CTXREV-2243-1214 · 2026-12-14 22:55 EST

STATS: desc_v7.json keepout restored 20/20 panels (19–36 boxes/panel, 567 total);
consolidation_check unit-07 before: 1 defect (desc_v7.json 20/20 panels missing
keepout) → after: 0 defects; transcript_check unit-07: 0 defects before and after
(26 sentences, 20 panels). Diff vs pre-edit desc_v7: only the 20 keepout lines
changed (40 diff lines); balloons/balloon_text/moves/all other fields verified
identical by JSON comparison. No PDF rebuilt, no scene JSON/assets touched.

CLAIMS:
- desc_v6.json keepout is also [] on all 20 panels, so there was nothing to carry
  forward; desc_v1 boxes are stale (identical placeholder boxes repeated P9–P15,
  pre-v2 redraw) and were NOT reused.
- Source per panel (all 20, incl. changed P1–P4/P6/P7/P11 and P9/P10/P15): the
  actual v7 panel image plans/context/units/unit-07/panels_v7off/pNN.jpg (the
  builder's panel dir; occ_path in desc_v7 points there for 10 panels, the other
  10 builder occupancy fell back to groundtruth/v1/nocap_p — keepout here is
  measured from the real v7 panel for all 20).
- Method (same occupancy definition as build_pdf_u07.py place_zones/occupancy,
  at 642x361 = 0.4x storyboard 1606x903): grayscale edge mask |diff|>24,
  dilated by 17px box (≈ builder MaxFilter grow=41 at storyboard size), then
  18 horizontal bands; per band, occupied x-intervals (gaps ≤10px merged)
  become normalized [x0,y0,x1,y1] keepout boxes; vertically adjacent identical
  intervals merged; coords rounded to 3 decimals.
- Balloon-zone clip: band boxes are clipped around the shipped balloon rect
  (measured by diffing out/lettered/pNN.jpg vs panels_v7off/pNN.jpg, expanded
  0.012 normalized) so the verified v7 balloon placement remains valid under
  the new keepout (band quantization otherwise overlaps balloon corners).
  Slivers <0.004 dropped.
- Named finding (not fixed here): mask pixels inside the shipped balloon rect
  are near-zero for 18 panels but P3=1278 and P8=4498 (at 642x361) — those two
  balloons cover real panel content because builder occupancy for panels
  without occ_path used stale groundtruth nocap frames. Owed: occ_path for
  P3/P8 (and the other 8 fallback panels) + balloon re-place on next PDF build;
  the clip above means keepout does not flag P3/P8 content under the balloon.
- Checker note: consolidation_check reported "version v6" before and
  "version v7" after (consolidation_v7 landed from another worker meanwhile);
  keepout defect count 1→0 is this row's change.
