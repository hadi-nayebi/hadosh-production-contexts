# ESC-CUE-LIVE-1150 (row 49593) — 2026-12-14 14:37 EST

## STATS
- Live head cac05d6c46e1083665b9bea9f463fe4d35fe839e (parent 1922d0af, 1 file, root blob 32459c08->e6c5ece2, readback at cac05d6c blob e6c5ece2).
- Curated diff vs base: exactly 26 cue values, non-cue identical; 6 unreviewed extras at base values.
- live_promote PASS incl load_tree: player load OK duration 1209.917045 pulses 17.

## CLAIMS
- The 26 reviewed B016-B020 cues are live (check: readback root at cac05d6c, size-more 87.237133, era-earlier 96.257133, recap-one 110.053133, closing-build 121.134483).
- No unreviewed cue went live (check: closing-cut 120.466667, screen-step 22.349533 still old live values in readback; extras review row 53769 dl16:30).
- Stall cause: curated port parked 12:02 claiming live had moved past base 1922d0af; live head was still 1922d0af at 14:34, so the re-base step never existed and five re-owns executed nothing.
- scene_load.js compartments detection fixed (live root story `units` misread as compartments doc, row 51645 change 14:18; unchanged live tree failed load gate too). Compartments sample still enters compartments mode.
- Frames/stills not run; analytic cue-vs-ASR max |offset| 0.257s both modes (row 49553) stands. Different-worker review owes verdict.
