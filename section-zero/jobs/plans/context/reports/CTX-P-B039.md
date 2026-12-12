# CTX-P-B039 — OUR FRAMES (P) for B039, row 1505
start 19:11 · end 19:16 EST · ravi (dispatcher C) · observe only, json_writes=0
- Rendered ours from SPLIT-P051/wt b036-040.json (blob d36ccde9 = live cc698c6) via review.py --time 272.0 282.0 --fps 2 --scale 0.5: 14 frames 272.0–278.5; film ends 278.907 (B040 not in live).
- Cut 20 frames film 272.0–281.5 (cut 258.67–268.17). Sheet jobs/CTX-P-B039/sheet_B039.jpg (+ part0/1/2.jpg), frames ours/ cut/.
- Score 45/84 = 54 % on 6 checks × 14 pairs (camera 14, objects 0, labels 6, look 0, motion 13, timing 12); 38 % incl. 6 never-drawn tail pairs. Plan text estimate was ~60 %.
- Top gaps: (1) pre-voice B038 end state wrong — ours shows SPEED label + chip [6,2,3], houseboat flat, no rays/tags; (2) houseboat sprite never fades; (3) no tags on speedboat/houseboat rays (11 labels for 13 rays); (4) rays ~3× thick + big chips, speedboat ray stays orange; (5) tray grid never cleared; (6) film ends 278.907 — cut's B040 shutter flash at film≈278.5 and photo-to-thumbnail 279–281.5 never drawn.
- Rows pasted into context/B039.md ## OUR FRAMES (P) (10 rows) + ## PASSES line.
STATS new_items=10 sourced_items=10 events_added=8 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook_defect: review.py --time past scene duration silently returns fewer frames (14 of 20) — no warning; workers must check the scene duration.
CLAIMS:
1. Live scene ends film 278.907 — src: SPLIT-P051/wt/system/scenes/section-zero-b001-035.final.json `duration`; b036-040.json beats last = B039 273.217–278.907.
2. Ours pre-voice shows SPEED label + chip [6, 2, 3], houseboat on tray, no rays — src: jobs/CTX-P-B039/ours/o_01..o_04.jpg (film 272.0–273.5); b036-040.json b036-world prims[61],[62],[63],[68].
3. Cut has speedboat/houseboat tags on ray tips from 261.17 — src: jobs/CTX-P-B039/cut/c_05.jpg, c_06.jpg.
4. Cut shutter white flash at cut 265.17 then photo shrinks to 2nd thumbnail 265.67–268.17 — src: cut/c_13.jpg … c_19.jpg.
5. Ray order identical, ours chips ~0.3–0.5 s later for runabout/longship/carrack/trireme/cutter — src: sheet_B039.jpg rows film 276.0–278.5.
