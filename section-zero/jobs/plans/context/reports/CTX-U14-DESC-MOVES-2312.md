# CTX-U14-DESC-MOVES-2312 · row 65983 · 2026-12-14 23:48 EST

STATS: plans/context/units/unit-14/desc_v4.json panels 13; empty
`moves` 0/13 before and after (all 13 already carried sourced moves
text, src units/unit-14/TRANSCRIPT_LOCKED.md); empty `keepout`
13/13 -> 0/13. jobstats-flagged panels (not moves or not keepout,
plans/context/jobstats.py) 13 -> 0. Full jobstats run after the fix:
unit_desc_empty_moves=1, ids
['unit-05/desc_v7.json:moves0+keepout48/53'] — unit-14/desc_v4.json
no longer listed. Keepout boxes per panel
[6,5,5,5,5,4,5,5,5,5,5,4,5], 0 keepout/balloon-box overlaps
(asserted in keepouts_v4.py).

CLAIMS:
- The row's "empty moves 13/13" was a mislabel (jobstats.py comment
  CTXREV-2343-1214 names rows 65983/66023): measured before any edit,
  moves filled 13/13, keepout missing 13/13. No moves text rewritten;
  no motion invented; every pre-existing panel field verified equal
  before/after (only keepout, keepout_src, keepout_method added).
- Keepout measured by new plans/context/units/unit-14/keepouts_v4.py,
  Unit 9/11 pattern (content mask luminance >60 or edge >50,
  density-blurred >0.06, 8x5 grid, cell >2% content, horizontal runs
  merged), from the panels_v5 images desc_v4 pairs with
  (build_pdf_u14_v5.py), each panel's own balloon_boxes from
  desc_v4.json masked out (+0.01 pad).
- No staging/live/scene-JSON edits; text commit only via jobcommit.
