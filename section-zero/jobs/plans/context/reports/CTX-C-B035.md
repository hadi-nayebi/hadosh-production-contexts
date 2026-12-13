# CTX-C-B035 — C B035 2026-12-13 03:14-03:20 EST
Cut frames every 0.5 s 224.9-237.4 (26) + 0.1 s frame-diff 224.4-238.6 on review-cut-2e35928.mp4; neighbours B034/B036 ## EVENTS read; PICTURE-predicted live states 243.01/248.93 checked at cut-equiv. 230.4/236.4.
Rows pasted into plans/context/B035.md first: EVENTS 7 rows (event|cut t|live t|delta|src, CONFIRMED/OFF/MISSING/NEW), 1 OPEN gap, PASSES line. Grep pass: CTX-C-B035 0 -> 8.
Key finding: cut is NOT static — dashed guides by 226.4, grade step 233.7 (luma 119.0->113.3), speedboat slides right 233.9-234.9 then up 235.9-236.4, home by 237.4; ours p29@248.93 slides left to origin, direction/timing OFF vs cut.
STATS new_items=8 sourced_items=8 events_added=7 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Held tray/no camera move 224.9-233.4, pair lit — src: cut frames 0.5 s (this pass) + plans/context/B034.md ## EVENTS
2. Dashed size guides by 226.4, faint 225.4 diff 0.394 — src: cut frames 224.9/225.4/226.4 + 0.1 s diff (this pass)
3. Grade/splice step 233.7 diff 5.782 luma 119.0->113.3 — src: 0.1 s frame-diff (this pass)
4. Slide right 233.9-234.9 then up 235.9-236.4, home by 237.4 — src: cut frames 233.4-237.4 (this pass)
5. Ours slid-to-origin by 248.93, held 243.01; predicted-start MISSING at cut 230.4 — src: plans/context/units/unit-03/groundtruth/v1/INDEX.csv:31-32 + cut frame 230.4
6. B036 fade/drop diffs 238.3-238.5, window delta +12.635 — src: 0.1 s diff (this pass) + plans/context/B036.md ## EVENTS
