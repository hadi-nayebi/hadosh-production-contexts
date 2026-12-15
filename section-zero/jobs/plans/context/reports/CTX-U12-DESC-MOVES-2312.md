# CTX-U12-DESC-MOVES-2312 · row 65903 · 2026-12-14 23:43 EST

STATS: plans/context/units/unit-12/desc_v2.json panels 17; empty `moves`
0/17 before and after (all 17 already carried sourced moves text with
`src: units/unit-12/TRANSCRIPT_LOCKED.md:<line>`); empty `keepout` 17/17 -> 0/17.
jobstats-flagged panels (not moves or not keepout, jobstats.py:200) 17 -> 0.
Keepout boxes per panel: [7,2,5,3,2,6,3,3,5,5,7,7,3,6,2,5,3].
Diff vs pre-edit copy: 0 deleted lines, additions only (no moves text changed).
JOBSTATS_NO_REGEN=1 jobstats.py --offline: unit_desc_empty_moves: 3,
ids [unit-05/desc_v7.json:48/53, unit-10/desc_v2.json:25/25,
unit-14/desc_v4.json:13/13] — unit-12/desc_v2.json no longer listed.

CLAIMS:
- The row's "empty moves 17/17" was a mislabel: the flag was missing
  `keepout` on all 17 panels, not empty `moves` (measured 0/17 empty moves
  before any edit).
- Each panel's keepout was measured from its own image
  (plans/context/units/unit-12/panels_v2/p01..p17.jpg): bright picture
  content (mean luminance >45) on an 8x5 grid (0.125 x 0.2 cells, cell kept
  when >0.3% content, horizontal runs merged), with the panel's baked
  balloon_boxes (+1% margin) excluded first. No motion invented; no moves
  text rewritten.
- No staging/live/scene-JSON edits; text commit only via jobcommit.
