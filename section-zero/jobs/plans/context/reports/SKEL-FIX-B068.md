# SKEL-FIX-B068 (row 5324) — done-unreviewed, stage-enqueued 1797053310408-SKEL-FIX-B068
Gap B067->B068 2.550210 -> 0.650000 s (B067 speech end 444.249686 row 5323, onset 444.899686; B068 start 446.369 -> 444.649686, clip [444.899686, 448.170103], end 451.9 unchanged; B068 speech end 448.170103). Pace 3.55 -> 4.97 syl/s -35 dB PASS / 4.89 -40 dB, 16 syl manual, new Ravi TTS take --speed 150 same words, ASR tiny.en cpu_threads=1 exact words; never time-stretched, no clone. alt-b068 fork re-pinned 446.369 -> 444.649686, rejoin 451.9 unchanged. Blobs b066-071 128c205b (base f9e6a412), alt-b068 a6cb0ec2 (base b801431b), B068_ravi.wav 96449d6f (base cbd232ce); hash-check spool!=base 3/3 before+after enqueue, based 3/3. Validator 0 errors/38 warnings, cumulative root 27 ALT includes + gainKeys intact (not enqueued). Package work/skelfix-b068/LANDING.md. Zero GitHub; never live. Next: SKEL-FIX-B071 from B068 speech end 448.170103.
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Gap 2.550210 -> 0.650000, onset 444.899686 — src: work/skelfix-b068/LANDING.md; row 5323 RESULT B067 speech end 444.249686
2. Pace 3.55 -> 4.97 syl/s -35 dB, 16 syl, new take speed 150 — src: work/skelfix-b068/measure.py output in LANDING.md
3. ASR exact words — src: work/skelfix-b068/asr.txt
4. alt-b068 fork 444.649686, rejoin 451.9 unchanged — src: work/skelfix-b068/alt-b068-new.json variants.alt-b068
5. Enqueue 1797053310408-SKEL-FIX-B068 based 3/3, spool!=base 3/3, validator 0 errors — src: stage_writer.py output; work/skelfix-b068/validate.out
