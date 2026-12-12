# SKEL-FIX-B066 report
start 00:06 end 00:17 EST 2026-12-12. Local prep package work/skelfix-b066/ (LANDING.md there), stage-enqueued only, zero direct GitHub calls, never live.
Gap B065->B066 2.155418 -> 0.650000 s (B065 speech end 432.564394 row 5321, B066 onset 433.214394; B066 start 434.309 -> 432.803582, clip [433.053582, 439.333457], end 441.039 unchanged; alt-b066 fork re-pinned 434.309 -> 432.803582, rejoin 441.039 unchanged). B066 speech end 439.268415.
Pace: existing take unchanged, 5.17 syl/s at -35 dB PASS, 4.85 at -40 dB disclosed; manual 28 syl; ASR tiny.en exact word match (small.en OOM under load); JSON only, never time-stretched, no clone. Realcheck 4.3 was pauses>=0.2 method.
✅ Fixed: SKEL-FIX-B065 enqueue 1797052449727 queued sha==base no-op copies (its wt held old files) → this enqueue carries B065's actual new b061-065/alt-b064/B065_ravi.wav on the same bases so the B065 fix lands (queue entry 1797052631132, based 5/5).
Files: b061-065 blob 27794f45 (base 4dca28d4), b066-071 e02f25e9 (base 218ce8d6), alt-b066 cfed9328 (base 9fad1d08), alt-b064 1e5a69ab (base 7d0d047f, B065 carry), B065 wav 749cd5c4 (base 4a1be7ba, B065 carry); queue+rem re-read at enqueue. Validator 0 errors 38 warnings 124 beats. Enqueue id 1797052631132-SKEL-FIX-B066 (5 files, based 5).
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no
CLAIMS:
1. Gap 0.650000 s, onset 433.214394, B066 speech end 439.268415 — src: work/skelfix-b066/LANDING.md (433.214394 - 432.564394)
2. Pace 5.17 syl/s -35 dB / 4.85 -40 dB, 28 syl, take unchanged — src: work/skelfix-b066/LANDING.md silencedetect d=0.05 on B066_old.wav
3. Leaf diff 3+6 leaves + alt fork/readme — src: work/skelfix-b066/*-before.json vs *-new.json
4. ASR exact word match — src: work/skelfix-b066/asr.txt (faster-whisper tiny.en)
5. Validator 0 errors 38 warnings; enqueue 1797052631132-SKEL-FIX-B066 based 5/5; B065 no-op enqueue carried — src: work/skelfix-b066/validate.out; STAGE_QUEUE.jsonl
