# TX-U12-LOCK report — row 12810, 2026-12-13 13:54 EST

## STATS
- Unit 12 locked beats staged: 16 (B099 940.39115 → B102.3 ends 1041.62565, locked order B099 B099.1-B099.3 B100 B100.1-B100.4 B101 B101.1 B101.2 B102 B102.1-B102.3); narration byte-exact vs plans/context/units/unit-12/TRANSCRIPT_LOCKED.md 16/16, audio+caption on black, fragments b095-099.json (B099-B101.2) + b102-109.json (B102-B102.3, preserved B105-B109 shifted).
- Pre-lock B099/B102 wording gone from default; alt-b099 un-included from root variants (file kept, revertible); alt-b105 fork/rejoin shifted.
- Retime B105+ +84.56748s via time_insert.py at 957.05817 (--force, music-edit-spans flag); film clock hold removed + B105-B109 node local times shifted (caption local == clock(onset) verified 16/16); music_fill.py --write 10 edits anchors err 0.0; runtime 1077.511s (past 17:00 reserve line while pre-lock B105-B109 preserved for Unit 13/14 rows), beats 158->172.
- Ravi TTS takes 16, pace 4.979-5.362 syl/s speech-only (-35 dB d=0.05), all in 4.8-5.4 band, never clone, never time-stretched; caption cards 16.
- ASR faster-whisper small.en word-for-word MATCH 16/16 (first run hit 280s timeout at 12/16 MATCH, remaining 4 MATCH in second run).
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing in local mirror), 0 new.
- Identity render x2 attempted once (review.py B099, 170s cap) timed out under load — owed to review; caption timing verified mathematically.
- Enqueue 1797188081844-TX-U12-LOCK: 36 files, spool sha != base 8/8 based, 28 new wav/png, equal 0. gaps_closed=0 json_writes=4 plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 16 beats (skeleton; picture is later LAYER jobs). REF-U12 JSON+audio ok and landed receipt still owed (waiting_for in row 12810).
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from pristine (pristine = TX-U11-LOCK wt after its enqueue landed batch cf841c0 13:32; intervening 13:52 batch touched only b040-045.json, no overlap; enqueue base guard passed).
