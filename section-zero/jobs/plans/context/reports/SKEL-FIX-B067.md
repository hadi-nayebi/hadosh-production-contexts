# SKEL-FIX-B067 (row 5323) — done-unreviewed, stage-enqueued 1797052922716-SKEL-FIX-B067
Gap B066->B067 2.213918 -> 0.650000 s (B066 speech end 439.268415 row 5322, onset 439.918415; B067 start 441.039 -> 439.475082, clip [439.725082, 444.605415], end 446.369 unchanged; B067 speech end 444.249686). Pace existing take unchanged 5.37 syl/s -35 dB PASS / 5.12 -40 dB, 19 syl manual, ASR tiny.en cpu_threads=1 exact match; JSON only, never time-stretched, no clone. alt-b066 rejoin re-pinned 441.039 -> 439.475082, fork unchanged. Blobs b066-071 f9e6a412 (base e02f25e9), alt-b066 bd62dfa5 (base cfed9328); queue+rem re-read at enqueue, based 2/2. Validator 0 errors/38 warnings. Package work/skelfix-b067/LANDING.md. Zero GitHub; never live. Next: SKEL-FIX-B068 from B067 speech end 444.249686.
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Gap 2.213918 -> 0.650000, onset 439.918415 — src: work/skelfix-b067/LANDING.md; row 5322 RESULT B066 speech end 439.268415
2. Pace 5.37 syl/s -35 dB, 19 syl, take unchanged — src: work/skelfix-b067/measure.py output in LANDING.md
3. ASR exact words — src: work/skelfix-b067/asr.txt
4. alt-b066 rejoin 439.475082 — src: work/skelfix-b067/alt-b066-new.json variants.alt-b066.rejoin
5. Enqueue 1797052922716-SKEL-FIX-B067 based 2/2, validator 0 errors — src: stage_writer.py output; work/skelfix-b067/validate.out
