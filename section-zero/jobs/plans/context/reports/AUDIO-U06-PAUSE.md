# AUDIO-U06-PAUSE — Unit 06 (B057–B065) ear check, row 19233, 2026-12-13 16:31 EST

## STATS
- takes_checked: 10 (sha256-exact to live_v97 unit-06.json assets)
- asr_exact: 10/10 (faster-whisper small.en, word-for-word vs plans/context/units/unit-06/TRANSCRIPT_LOCKED.md)
- pace_in_band_4.8_5.4: 10/10 (5.086, 5.226, 5.374, 5.281, 4.935, 5.218, 5.203, 5.363, 4.998, 5.210 syl/s speech-only, -35 dB d=0.05)
- loudness_defects: 3 (B059.1 -24.60, B060 -23.23, B065 -22.33 LUFS vs neighbours -20.4..-20.8)
- retakes_enqueued: 3 (stage_writer id 1797197489994-19233, spool blob != base blob on all 3, queued not landed)
- json_timing_edits: 0 (Hadi 2026-12-13 15:58-16:00 compartments gate; proposals only)

## CLAIMS
- B059.1 new take speed 135: 1.793708 s, pace 5.253, -20.60 LUFS, ASR exact, sha256 5d94c9988b092a5a9e9b45d48a2991731cc7e608efc7d19f6201ea8ef4dd5866.
- B060 new take speed 107: 8.116875 s, pace 5.156, -20.59 LUFS, ASR exact, sha256 6992142e4a8682221bb3546d081dd65cda9cd5b66cd6433a666cf32f46db440b.
- B065 new take speed 97: 7.197333 s, pace 4.938, -20.72 LUFS, ASR exact, sha256 b67e8c033c6fbec95d19c931b540fecb5f8812a2c4393703165dc318c7e80710.
- Speech gaps measured: all 0.650 s except B059.1->B060 2.000 (slot roll, confirm) and B061->B062 0.969 (propose 0.650 beat-local + trim B061 0.519 s trail).
- Layout proposals for compartment form are in plans/jobs/ctx/19233.md; evidence work/19233/check.json + retake.json.
