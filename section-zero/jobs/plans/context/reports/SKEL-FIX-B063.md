# SKEL-FIX-B063 report
start 23:49 end 00:02 EST 2026-12-11/12. Local prep package work/skelfix-b063/ (LANDING.md there), stage-enqueued only, zero direct GitHub calls, never live.
Gap B062->B063 -> 0.650000 s (B062 speech end 410.340457, B063 onset 410.990457; was 5.411710 after B062 fix, 0.826 at realcheck). B063 start 415.319 -> 410.740457, clip [410.990457, 418.018561], end 422.199 unchanged; alt-b062 rejoin re-pinned 415.319 -> 410.740457.
Pace: old take 5.53 syl/s at -35 dB FAIL -> new Ravi TTS take speed 100, same words, 7.028104 s, -20.7 LUFS: 5.18 syl/s -35 dB PASS, 5.01 at -40 dB disclosed; manual 29 syl; ASR words match; never time-stretched, no clone.
Files: b061-065.json blob d342c424 (base 16de8b92), alt-b062.json blob 7dcac428 (base f6dac7ec), B063_ravi.wav blob c43a5324 sha256 ff0679ef... (base fa300232); queue empty + rem matched at enqueue. Validator 0 errors 38 warnings 124 beats. Enqueue id 1797051676505-SKEL-FIX-B063 (3 files, based 3).
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Gap 0.650000 s — src: work/skelfix-b063/LANDING.md (410.990457 - 410.340457)
2. Pace new 5.18 / old 5.53 syl/s at -35 dB, 29 syl — src: work/skelfix-b063/LANDING.md silencedetect d=0.05
3. Leaf diff 9 leaves b061-065 + 2 alt-b062 — src: work/skelfix-b063/*-before.json vs *-new.json
4. ASR word match — src: faster-whisper small.en on work/skelfix-b063/B063_new.wav
5. Validator 0 errors 38 warnings; enqueue 1797051676505-SKEL-FIX-B063 — src: work/skelfix-b063/validate.out; STAGE_QUEUE.jsonl
