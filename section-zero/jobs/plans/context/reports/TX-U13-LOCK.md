# TX-U13-LOCK report — row 12560, 2026-12-13 14:39 EST

## STATS
- Unit 13 locked beats staged: 17 (B103 1041.62565 → B104.6 ends 1145.408941, locked order B103 B103.1-B103.9 B104 B104.1-B104.6); narration+caption byte-exact vs plans/context/units/unit-13/TRANSCRIPT_LOCKED.md 17/17, audio+caption on black, fragment b102-109.json; pause_after JSON values on every beat (B103 2.0 s silent blank hold voice-to-voice measured exactly 2.0, others 0.45).
- Retired pre-lock B105 removed from runtime; alt-b105 un-included from root variants+assets (file kept, revertible); B106-B109 preserved shifted for TX-U14-LOCK.
- Retime B106+ +99.083228s via time_insert.py at 1046.325713 (--force, music-edit-spans flag); clock hold removed + B106-B109 node local times shifted (caption local == onset-60.829333, diff <=2.3e-13); music_fill.py --write 10 edits anchors err 0.0; runtime 1176.594s (19:36, under 20:00 cap; reserve gone while pre-lock B106-B109 preserved), beats 172->188.
- Ravi TTS takes 17, pace 4.851-5.339 syl/s speech-only (-35 dB d=0.05), all in 4.8-5.4 band, never clone, never time-stretched; caption cards 17.
- ASR faster-whisper small.en word-for-word MATCH 16/17; B103.4 heard "gas" for "guess" across 4 takes (speeds 100/104/106/112, gess spelling, comma variant) — kept s104 pace 5.085, ear check owed to review.
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing in local mirror), 0 new.
- Identity render x2 not attempted this run (load avg ~10) — owed to review; caption timing verified mathematically.
- Enqueue 1797190767224-TX-U13-LOCK: 36 files, spool sha != base 2/2 based (root e81552653d->9545a0239c, b102-109 cfefcc8835->2d1c72d6f7), 34 new wav/png, equal 0. gaps_closed=0 json_writes=2 queued plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 17 beats (skeleton; picture is later LAYER jobs). REF-U13 JSON+audio ok and landed receipt still owed (waiting_for in row 12560, dl 2026-12-13 15:30 EST).
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from pristine (pristine root = queued SKEL-FIX-MUSIC-240 copy, landed 14:17 batch 30d5898; fragment from TX-U12-LOCK landed tree batch 003fb5c; enqueue base guard passed).
