# CTX-U13-DESC-MOVES-2312 (row 65943) — producer report 2026-12-14 23:43 EST

## STATS
- Target: plans/context/units/unit-13/desc_v1.json, 18 panels.
- Before: empty moves 0/18; empty keepout 18/18; jobstats
  unit_desc_empty_moves counted unit-13/desc_v1.json:18/18.
- After: empty moves 0/18; empty keepout 0/18; jobstats-empty 0/18;
  keepout/balloon-box overlaps 0.
- Keepout boxes per panel: [3,2,3,5,5,3,4,4,6,7,7,6,5,8,5,1,5,7].
- jobstats run 2026-12-14 ~23:42 EST: unit_desc_empty_moves=4, ids
  [unit-05/desc_v7.json:48/53, unit-10/desc_v2.json:25/25,
  unit-12/desc_v2.json:17/17, unit-14/desc_v4.json:13/13];
  unit-13 no longer listed.

## CLAIMS
- Panel `moves` were already filled 18/18 before this job, each with
  camera/asset/position/motion text and
  src=units/unit-13/TRANSCRIPT_LOCKED.md:14-30; no motion was invented
  or changed by this job.
- The 18/18 flag came from missing `keepout`: jobstats.py counts a
  panel empty when `not moves or not keepout`.
- keepout was measured, not hand-written: new
  plans/context/units/unit-13/keepouts_v1.py (Unit 11 pattern) uses the
  same content mask v1work/panels_u13.py used to place balloons
  (luminance>60 or edge>50, density-blurred>0.06; panel 16 BG_TEXTURE
  luminance>225), masks out balloon_boxes from panels_v1.json, and
  asserts moves 18/18, keepout 18/18, 0 keepout/balloon overlaps.
- desc_v1.json now also carries balloon_boxes, keepout_src per panel,
  and keepout_method. No GitHub calls, no staging/live edits.
