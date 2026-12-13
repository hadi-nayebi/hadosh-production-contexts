# TX-U10-LOCK report — row 11762, 2026-12-13 13:13 EST

## STATS
- Unit 10 locked beats staged: 25 (B087 743.988731 → B094.1 ends 856.90394, locked order B087 B087.1-B087.4 B090 B090.1 B091 B091.1-B091.5 B094 B094.3 B094.2 B088 B088.1-B088.7 B094.1); narration byte-exact vs plans/context/units/unit-10/TRANSCRIPT_LOCKED.md 22/22 spoken, audio+caption on black, fragments b086b-087.json + b088-092b.json + b093-094d.json + b094e-094j.json; silent B087 4.0s B091.5 2.0s B094.2 2.0s; B090.1 take 5.004s fills the ride (beat 5.454s).
- Retired B089 B092 B092.1 B092.2 B093 B094.4-B094.10 removed from runtime; no road/thirteen/transformer in default narration; pre-lock alt groups alt-b087/b089/b092a/b093/b094a/b094e/b094g/b094i un-included from root variants (files kept, revertible).
- Retime B095+ +10.147478s via time_insert.py at 846.756462; film clock hold removed + 19 later node local times shifted (caption local == clock(onset), diff ~1e-13); alt-b095/b097/b099/b105 fork/rejoin shifted; music anchor B087->B087.1 (B087 silent, revertible), gainKeys ride moved to cue 748.2387; music_fill.py --write 9 edits anchors err 0.0; runtime 940.162s, beats 139->146.
- Ravi TTS takes 22, pace 4.845-5.329 syl/s speech-only (-35 dB d=0.05), all in 4.8-5.4 band, never clone, never time-stretched; caption cards 25.
- ASR faster-whisper small.en word-for-word MATCH 17/22; B091.1/B091.2 only houseness/boatness hyphen-split; B090/B094.3/B094.1 'ness' heard NES/nest/nests (alternate takes same) — ear check owed.
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing in local mirror), 0 new.
- Identity render x2 attempted 3x (fast lane killed 120s x2, heavy queue timeout 240s under load) — owed to review; caption timing verified mathematically.
- Enqueue 1797185578407-TX-U10-LOCK: 58 files, spool sha != base 16/16 based, 42 new wav/png, equal 0. gaps_closed=0 json_writes=11 plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 25 beats (skeleton; picture is later LAYER jobs per Unit 10 PDF row 11772). B088.5 'about fifty' is the locked wording; final number must match the built picture's dimension count.
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from pristine (pristine = TX-U09-LOCK wt verified vs stage state rem: 2476 match, 2 differ outside this range b061-065/b072-075a, 22 missing-local; enqueue base guard passed against current head).
