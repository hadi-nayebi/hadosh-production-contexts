# SKEL-FIX-B064 report
start 00:04 end 00:12 EST 2026-12-12. Local prep package work/skelfix-b064/ (LANDING.md there), stage-enqueued only, zero direct GitHub calls, never live. Row 5610 created O_EXCL (max local 5609, queued claims <=5602).
Gap B063->B064 -> 0.650000 s (B063 speech end 418.018561, B064 onset 418.668561; was 4.655835). B064 start 422.199 -> 418.418561, clip [418.668561, 425.421269], end/B065 start 428.289 unchanged; alt-b064 fork re-pinned 422.199 -> 418.418561, rejoin unchanged. B064 speech end 425.421269 for SKEL-FIX-B065 chain.
Pace: old take 6.13 syl/s at -35 dB FAIL -> new Ravi TTS take speed 94, same words, 6.752708 s, -20.76 LUFS: 5.00 syl/s -35 dB PASS, 4.87 at -40 dB disclosed; manual 28 syl; ASR words match; never time-stretched, no clone.
Files: b061-065.json blob 4dca28d4 (base d342c424), alt-b064.json blob 7d0d047f (base 20222f39), B064_ravi.wav blob 8a8a835b sha256 d10b034f... (base 97aaf505); queue re-read before enqueue (only unrelated B094j), rem matched pristine. Validator 0 errors 38 warnings 124 beats. Enqueue id 1797052362199-SKEL-FIX-B064 (3 files, based 3).
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Gap 0.650000 s — src: work/skelfix-b064/LANDING.md (418.668561 - 418.018561)
2. Pace new 5.00 / old 6.13 syl/s at -35 dB, 28 syl — src: work/skelfix-b064/LANDING.md silencedetect d=0.05
3. Leaf diff b061-065 + alt-b064 only — src: work/skelfix-b064/*-before.json vs *-new.json
4. ASR word match — src: faster-whisper small.en on work/skelfix-b064/B064_new.wav
5. Validator 0 errors 38 warnings; enqueue 1797052362199-SKEL-FIX-B064 — src: work/skelfix-b064/validate.out; STAGE_QUEUE.jsonl
