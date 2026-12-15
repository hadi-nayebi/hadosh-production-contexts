# CTX-U06-DESC-MOVES-2312 · row 65823 · 2026-12-14 23:46 EST

STATS: plans/context/units/unit-06/desc_v5.json panels 20; empty `moves`
0/20 before and after (all 20 already carried sourced moves text,
105-438 chars each); empty `keepout` 16/20 -> 0/20.
jobstats-flagged panels (not moves or not keepout, jobstats.py) 16 -> 0.
jobstats.py --json (full): unit_desc_empty_moves=4, ids
[unit-05/desc_v7.json:48/53, unit-10/desc_v2.json:25/25,
unit-12/desc_v2.json:17/17, unit-14/desc_v4.json:13/13] —
unit-06/desc_v5.json no longer listed.
Balloon placement (build_pdf_u06_v5.py place_zones on panels_v5 images):
OK 20/20, keep-outs + frame content clear.

CLAIMS:
- The row's "empty moves 16/20" was a mislabel: the flag was missing
  `keepout` on 16 panels (only P8/P9/P19/P20 kept theirs), not empty
  `moves` (measured 0/20 empty moves before any edit). No moves text
  rewritten; no motion invented.
- Keepout restored verbatim from desc_v4.json same panel (beat +
  balloon_text asserted identical) for P1-P7 and P14-P18.
- P10/P12/P13: the v4 keepout measured FAIL in place_zones on the v5
  panels ("no clear balloon spot", full PDF build to /tmp died at P10),
  so keepout was set to the actual v5 subject bbox viewed in
  panels_v5/p10.jpg, p12.jpg, p13.jpg: P10/P12 [[0.16,0.06,0.74,0.94]]
  (purpose bundles centre), P13 [[0.16,0.06,0.68,0.94],
  [0.56,0.08,0.95,0.36]] (bundles + wire ships top-right). Placement
  then passes all 20 panels.
- No staging/live/scene-JSON edits; text commit only via jobcommit.
  Side effect: the /tmp PDF test build regenerated
  unit-06/out/lettered_v5/p01-p09.jpg locally (uncommitted; next PDF
  build regenerates all).
