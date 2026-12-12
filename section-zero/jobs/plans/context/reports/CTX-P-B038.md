# CTX-P-B038 — OUR FRAMES (P) for B038, row 1504 (dispatcher C) — start 19:10, end 19:21 EST
- Rendered ours film 264.0–275.5 at 2 fps from fragment blob d36ccde9 (cc698c6) via warm review.py server (jobs/SPLIT-P051/wt/system); cut at film − 13.82. Fills the B038 BEFORE that PLAN-VERT-B036-B039 could not render (cold timeout).
- P-score 49/144 = 34 % (camera 24, grid 0, speedboat height 19, houseboat 0, arrows 2, chip 4) — matches the plan's text-derived ≤35 %.
- New finding: speedboat lift renders ending ≈265.0–265.5 film, ~2 s earlier than the STABLE row (265.515→267.515): `points` seem to play on film clock while prim opacity (chip swap 267.315–267.515) plays on node clock. OPEN, re-check before J5 retime.
- Gaps confirmed on pixels: flat grid (no lift), houseboat on tray (no 2-stage drop), chip inverted ([6,2,0]→[6,2,3] where cut has no chip), no boat tags, no brown/teal boat arrows, no foot line + ring (cut 250.68–255.18), no right-angle bracket (cut 257.18–260.68), boats fade ~1.5 s earlier than cut at hand-off. Cut defect not to copy: speedboat clipped by frame top.
- Files: context/B038.md (## OUR FRAMES (P), 13 rows + PASSES line), jobs/CTX-P-B038/sheet_B038_a.jpg, sheet_B038_b.jpg, b038_ours.mp4, p/ c/ o/ frames.

STATS new_items=13 sourced_items=13 events_added=10 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

CLAIMS:
1. Ours shows a flat grid on the tray in every frame 264.0–275.5 — src: jobs/CTX-P-B038/sheet_B038_a.jpg, sheet_B038_b.jpg
2. Chip swaps [6,2,0]→[6,2,3] between film 267.0 and 267.5 — src: jobs/CTX-P-B038/p/07.png, p/08.png; b036-040.json prims[67],[68].tracks.opacity
3. Speedboat is ~30 % up at film 264.0 and at full height by 265.0, earlier than node-clock reading of spaces.b036.points.sb [263.3819→265.3819] — src: p/01.png–p/03.png
4. Cut orange foot ring visible cut 250.68–254.68, gone 255.68 — src: review-cut-2e35928.mp4 (c/02.png–c/12.png)
5. Cut right-angle bracket visible 257.18–260.68; ours none — src: c/15.png–c/22.png vs o/15.png–o/22.png
playbook defect: plan §5 claims 2 fps warm render ≈25 s; measured 1.55 s/frame + 32 s scene load = 117 s for 24 frames under a concurrent render.
