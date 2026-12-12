# CTX-P-B037 — OUR frames every 0.5 s vs cut (row 1503), 19:10–19:15 EST
Render: live b036-040.json blob d36ccde9 (branch head cc698c6), local copy jobs/SPLIT-P051/wt/system/scenes/section-zero/b036-040.json; warm review.py `--time 258.122 267.122 --fps 2 --scale 0.5 --no-audio --no-overlay` (18 frames, 74 s wall) → jobs/CTX-P-B037/b037_ours_ext.mp4. Cut review-cut-2e35928.mp4 at film − 14.082. Sheets: jobs/CTX-P-B037/contact_sheet_P.jpg, sheetA/B/C.jpg, pairs/p_01..18.jpg.
Added to context/B037.md: ## OUR FRAMES (P) — 11 raw rows (score, camera, look, grid, speedboat, clock-mismatch, houseboat, arrows, labels, chip, motion); 1 OPEN gap (point-track clock); 1 PASSES line.
Parity (plan §5 six checks, 12 pairs): 24/72 = 33 % (camera 12, grid 1, speedboat 2, houseboat 2, arrows 0, chip 7).
New finding: our player draws point tracks (sb, axTop) with no −2.1333 shift while opacity tracks use film − 2.1333 → speedboat lift drawn ≈263.4→265.4, not 265.515→267.515 as STABLE says; axis pops in full-length.
Checked to film 266.622 (2.6 s past "below." 264.005): grid lift, houseboat split, brown/teal arrows, tags never drawn.

STATS new_items=11 sourced_items=11 events_added=9 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(gaps_closed = completeness "frames" row for B037; playbook_defect = CLOCK.md single-offset rule does not hold for space point tracks in render.)

CLAIMS:
1. Camera pose identical cut vs ours in all 18 pairs, no move — src: jobs/CTX-P-B037/sheetA.jpg, sheetB.jpg, sheetC.jpg.
2. Our flat grid (prims 28–48) stays on the tray through film 266.622; cut grid gone/lifted from cut 244.54 — src: sheetA rows +0.5…+2.5; b036-040.json nodes.film[0].prims[28].tracks.opacity.
3. Our speedboat rises between film 263.622 and 264.122 and is at top by 265.122, although point `sb` keys are node 263.3819→265.3819 — src: sheetB row +5.5, sheetC rows +6.0/+7.0; b036-040.json spaces.b036.points.sb.
4. Our chip stays [6,2,0] to film 266.622 (crossfade key node 265.1819 = film 267.315); cut flips to [6,2,2] at cut 247.54 and [6,2,3] at 248.04 — src: sheetB rows +3.5/+4.0; prims[67,68].tracks.opacity.
5. Our houseboat never leaves the tray; cut houseboat floats at grid height then drops below by cut 249.54–250.04 — src: sheetB row +5.5, sheetC row +6.0; prims[63] at hbBase.
