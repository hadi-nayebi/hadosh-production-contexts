# ESC-STAGE-B025-2215 producer report (row 30392, 2026-12-13 22:54 EST)
STATS: new_items=1 sourced_items=3 gaps_closed=1 json_writes=1 reviews_cleared=0
CLAIMS:
1. Staging B025 clip voice-025 asset line-b025 (clone drops 'And') -> ravi-b025, gain 0.8727->0.7236, fades 0.01/0.02 linear; voices.hadi_held=line-b025 kept, at=0.385 unchanged. Enqueued stage_writer 1797220472324-ESC-STAGE-B025-2215 base blob 655e7c11 (staging rem at head b1d2f3a) spool blob 097bcf1c != base; queue=1, not yet landed.
2. validate_compartments.py on edited tree: 0 errors, 0 warnings, 195 beats (baseline also 0).
3. ASR faster-whisper small.en of staged ravi-b025 take == locked text WER 0, 26/26 words incl. leading 'And'; onsets plans/context/audio/onsets/B025.json regenerated (beat 160.46115-167.92815, clip at 0.385, shift 0.055, w01 onset 0.44).
