# REF-RECOUNT-U12-1243 producer report (row 50534, 2026-12-14 14:49 EST)
STATS: queue_claimed 1 queue_finished 1 gaps_closed=0 json_writes=0
CLAIMS: REF Unit 12 recount desc_v2.json + unit-12-storyboard-v2.pdf SHA 03c543a1, cells ok64/missing32 of 96, rows missing16; PDF/arrow missing (PDF v2 behind v4 panels, fresh_check_v4 producer-only); beat/JSON/audio-words/caption ok16/16; consolidation_check 5 defects keepout+consolidation v0 builder-owed.
consumer-check: grep -m1 "desc_v2.json + unit-12-storyboard-v2.pdf" plans/context/units/unit-12/REF.md.
