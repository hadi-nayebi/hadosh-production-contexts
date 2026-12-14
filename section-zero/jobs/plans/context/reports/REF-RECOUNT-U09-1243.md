# REF-RECOUNT-U09-1243 producer report (row 50454, 2026-12-14 14:49 EST)
STATS: queue_claimed 1 queue_finished 1 gaps_closed=0 json_writes=0
CLAIMS: REF Unit 09 recount desc_v3.json + unit-09-storyboard-v4.pdf SHA a46f5d65, cells ok63/mismatch9/missing0 of 72, rows ok8/mismatch4; PDF/arrow mismatch P1/P6/P8/P13 fresh_check_v4_narration OFF, caption B086.1 22.3 CPS; beat/JSON/audio-words ok12/12; consolidation_check unit-09 0 defects.
consumer-check: grep -m1 "desc_v3.json + unit-09-storyboard-v4.pdf" plans/context/units/unit-09/REF.md; python3 plans/context/consolidation_check.py plans/context/units/unit-09 -> 0 defects.
