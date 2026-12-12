# SKEL-FIX-B065 report
start 23:55 end 00:15 EST 2026-12-11/12. Local prep package work/skelfix-b065/ (LANDING.md there), stage-enqueued only, zero direct GitHub calls, never live. Waited for chain B062->B063->B064 (speech ends 410.340457 -> 418.018561 -> 425.421269) before building timing; take/ASR prepped meanwhile.
Gap B064->B065 3.280273 -> 0.650000 s (B064 speech end 425.421269, B065 onset 426.071269). B065 start 428.289 -> 425.821269, clip [426.071269, 432.564394], end 434.309 unchanged; alt-b064 rejoin re-pinned 428.289 -> 425.821269. B065 speech end 432.564394 for SKEL-FIX-B066 chain.
Pace: old take 6.12 syl/s at -35 dB FAIL (6.00 at -40) -> new Ravi TTS take speed 104, same words, 6.493125 s, -20.60 LUFS: 5.09 syl/s -35 dB PASS, 4.82 at -40 dB disclosed; manual 28 syl; ASR words match exactly; never time-stretched, no clone.
Files: b061-065.json blob b0974069 (base 4dca28d4), alt-b064.json blob 1e5a69ab (base 7d0d047f), B065_ravi.wav blob 749cd5c4 sha256 94acb185... (base 4a1be7ba); queue empty + rem matched pristine at enqueue. Validator 0 errors 38 warnings 124 beats. Enqueue id 1797052449727-SKEL-FIX-B065 (3 files, based 3).
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Gap 0.650000 s — src: work/skelfix-b065/LANDING.md (426.071269 - 425.421269)
2. Pace new 5.09 / old 6.12 syl/s at -35 dB, 28 syl — src: work/skelfix-b065/LANDING.md silencedetect d=0.05
3. Leaf diff b061-065 + alt-b064 only — src: work/skelfix-b065/*-before.json vs *-new.json
4. ASR word match — src: work/skelfix-b065/asr.txt faster-whisper small.en on B065_new.wav
5. Validator 0 errors 38 warnings; enqueue 1797052449727-SKEL-FIX-B065 — src: work/skelfix-b065/validate.out; stage_writer.py enqueue output
