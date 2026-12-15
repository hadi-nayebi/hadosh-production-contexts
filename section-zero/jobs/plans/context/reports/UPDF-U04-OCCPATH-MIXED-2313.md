# UPDF-U04-OCCPATH-MIXED-2313 · row 66063 · 2026-12-14 23:47 EST

STATS: plans/context/units/unit-04/desc_v7.json panels 18; occ_path present
18/18 before and after, basename(occ_path)==img 6/18 -> 18/18, occ_path file
exists 18/18 after. consolidation_check.py plans/context/units/unit-04:
0 mixed-occ defects (sole remaining defect unrelated B059.md:786 future stamp).

CLAIMS:
- Every panel occ_path now points at the real panel image
  panels_v7/<img> (absolute path), replacing stale groundtruth/v1 paths
  (P1-P16, several shared p10/p14) and comic_v4 paths (P17-P18).
- Hadi-approved Unit 4 PDF v7 NOT rebuilt; approved/built status unchanged.
- VERSION-CHANGE NEED: balloons re-place only on the next PDF build, which
  must be a new version (v8), with balloon-over-content 0 mask px inside
  balloon rect and a producer-excluded fresh check on that build.
- No GitHub, no staging/live edits; text commit only via jobcommit.
