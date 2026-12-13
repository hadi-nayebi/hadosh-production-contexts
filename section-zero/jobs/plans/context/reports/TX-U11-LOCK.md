# TX-U11-LOCK report — row 11822, 2026-12-13 13:31 EST

## STATS
- Unit 11 locked beats staged: 16 (B095 856.90394 → B098.3 ends 940.39115, locked order B095 B095.1-B095.5 B096 B096.1 B097 B097.1-B097.3 B098 B098.1-B098.3); narration byte-exact vs plans/context/units/unit-11/TRANSCRIPT_LOCKED.md 15/15 spoken, audio+caption on black, fragment b095-099.json; silent B095 4.0s; B099 preserved shifted (Unit 12 anchor).
- No road/thirteen/transformer in Unit 11 default narration; pre-lock alt groups alt-b095/alt-b097 un-included from root variants (files kept, revertible); alt-b099/alt-b105 fork/rejoin shifted.
- Retime B099+ +52.780918s via time_insert.py at 887.610232 (--force, music-edit-spans flag); film clock hold removed + later node local times shifted (b102-109 8 nodes, B099 2 nodes; caption local == clock(onset), diff ~1e-13); music anchor B095->B095.1 (B095 silent, revertible); music_fill.py --write 10 edits anchors err 0.0; runtime 992.943s, beats 146->158.
- Ravi TTS takes 15, pace 4.894-5.362 syl/s speech-only (-35 dB d=0.05), all in 4.8-5.4 band, never clone, never time-stretched; caption cards 16.
- ASR faster-whisper small.en word-for-word MATCH 15/15 (B095.2 first take dropped 'Each', regenerated s112 pace 5.010 MATCH).
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing in local mirror), 0 new.
- Identity render x2 attempted once (heavy lane ticket 614, 4 ahead, queue timeout 170s under LAYER render load) — owed to review; caption timing verified mathematically.
- Enqueue 1797186483410-TX-U11-LOCK: 36 files, spool sha != base 10/10 based, 26 new wav/png, equal 0. gaps_closed=0 json_writes=5 plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 16 beats (skeleton; picture is later LAYER jobs per Unit 11 PDF row 11832). B099/B102 stay as Unit 12 anchors per plans/context/BEAT_IDS.md (not retired).
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from pristine (pristine = TX-U10-LOCK wt after its enqueue landed batch 61a449d 13:16, queue 0; enqueue base guard passed against current head).
