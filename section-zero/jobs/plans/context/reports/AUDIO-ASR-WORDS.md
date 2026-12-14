# AUDIO-ASR-WORDS report (row 24722, 2026-12-13 21:27–21:53 EST)

STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=1 duplicates=0 json_writes=4 plan_ready=no
CLAIMS:
1. B094.1 Ravi retake "And if small pieces like ness can add up, so can whole words."
   tts speed 140, 3.447 s, 14 syl pace 4.93 syl/s speech-only, ASR faster-whisper
   small.en word-exact; B094.3 retake "All of these ness steps point the same way.
   That's the direction boat borrowed to make boatness." tts speed 120, silences
   compressed only, 4.446 s, 21 syl pace 5.08 syl/s, small.en word-exact — src:
   ASR runs this run on work/24722/B094.1_ravi.wav + B094.3_ravi.wav (sha256
   6e802b7d / 2e061409), silencedetect -35 dB d=0.05.
2. base.en hears B094.1 "nests" / B094.3 "NES" at ness only, all other words exact;
   spliced genuine "ness" from B094 Ravi take in same slots ASRs identically on
   base.en, so it is an LM artefact, not pronunciation — src: ASR base+small runs
   this run (n1splice/o3splice), B094_ravi.wav exact both models.
3. B010 hadi "a four in this list" (locked and) and B032-05 hadi "Yeah, both are
   boats" (locked Yet) re-confirmed ASR small.en; Ravi takes exact. Decision:
   drop hadi variants (voices.hadi null + why_voice in b006-010/b031-035.json),
   MIXED falls back to Ravi until FINAL-RUN clone (no clone voice, Hadi
   2026-12-13 17:32); B010 four onset +0.057 s vs hadi, pulse within 0.2 s.
4. Enqueued staging sz-next queue 1797216786543-AUDIO-ASR-WORDS, 6 files
   (2 wav + 4 json), --base-from pristine eafe871 copy, spool sha != base sha
   all 6, spool == root; validator validate_scene.py --no-smooth on enqueue
   tree exit 0, 0 errors, 195 beats, MIXED fallback includes voice-10 — src:
   stage_writer enqueue/status + sha256sum spool vs pristine, this run.
   Live unchanged until Ravi promotes staging. B086 ear check and B094.1/.3
   onset-table regen still owed (named in AUDIO-BASE-100.md resolution).
