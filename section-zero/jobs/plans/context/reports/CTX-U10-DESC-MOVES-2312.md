# CTX-U10-DESC-MOVES-2312 (row 65863) — producer report 2026-12-14 23:43 EST

## STATS
- Target: plans/context/units/unit-10/desc_v2.json, 25 panels.
- Before: empty moves 0/25; empty keepout 25/25; jobstats
  unit_desc_empty_moves counted unit-10/desc_v2.json:25/25.
- After: empty moves 0/25; empty keepout 0/25; jobstats-empty 0/25;
  keepout/balloon-box overlaps 0.
- Keepout boxes per panel: [6,5,6,8,5,7,6,7,7,8,7,5,7,5,5,6,5,7,8,7,6,7,6,7,6].
- jobstats run 2026-12-14 ~23:43 EST: unit_desc_empty_moves=2, ids
  [unit-05/desc_v7.json:48/53, unit-14/desc_v4.json:13/13];
  unit-10 no longer listed.

## CLAIMS
- Panel `moves` were already filled 25/25 before this job, each with
  camera/asset/position/motion text and
  src=units/unit-10/TRANSCRIPT_LOCKED.md:9-33; no motion was invented
  or changed by this job (moves-list sha256 6975132d... before = after).
- The 25/25 flag came from missing `keepout`: jobstats.py counts a
  panel empty when `not moves or not keepout` (also
  unit-10/desc_check_0443.md: keepout NO 25/25).
- keepout was measured, not hand-written: new
  plans/context/units/unit-10/keepouts_v2.py (Unit 9/11 pattern) uses
  the same content mask panels_u10_v2.py used to place balloons
  (luminance>60 or edge>50, density-blurred>0.08), masks out
  balloon_boxes from panels_v2.json, and asserts moves 25/25,
  keepout 25/25, 0 keepout/balloon overlaps.
- desc_v2.json now also carries balloon_boxes, keepout_src per panel,
  and keepout_method. No GitHub calls, no staging/live edits.
