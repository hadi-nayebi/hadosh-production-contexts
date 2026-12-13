# TX-U14-LOCK report — row 12840, 2026-12-13 14:54 EST

## STATS
- Unit 14 locked beats staged: 11 (B106 1145.408941 → B107.4 ends 1199.819254, locked order B106 B106.1-B106.5 B107 B107.1-B107.4); narration+caption byte-exact vs plans/context/units/unit-14/TRANSCRIPT_LOCKED.md 11/11, audio+caption on black (no background), fragment b102-109.json, pause_after 0.20 JSON on every beat.
- Pre-lock B106/B107 wording replaced; retired B108/B109 removed from the runtime (files kept in history).
- Serialized behind 12560 TX-U13-LOCK: takes/ASR/pace prepared locally while U13 claimed; based on its queued tree (pristine root blob 9545a023, fragment 2d1c72d6 == U13 queued blobs); enqueued only after U13 landed (batch bc74e5d 14:43, stage state rem blobs match pristine).
- Retime tail +23.225396s via time_insert.py at 1176.593858 (--force, music-edit-spans flag); clock hold removed; caption local == global-60.829333; music_fill.py --write 10 edits, end 1199.819254, anchors err 0.0, one music track.
- Runtime cap: first build 1205.442 (20:05.442) = 2 new validator cap errors; in-band retakes (pace<=5.369) + pause_after 0.45->0.20 -> runtime 1199.819254 (19:59.819, margin 0.181s under Hadi 20:00 cap).
- Ravi TTS takes 11, pace 4.877-5.369 syl/s speech-only (-35 dB d=0.05), all in 4.8-5.4 band, never clone, never time-stretched; caption cards 11.
- ASR faster-whisper small.en MATCH 10/11; B107.1 words exact ("chat GPT" + "10 years", token split only, noted in clip why).
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing), 0 new.
- Identity render not attempted (load) — owed to review; caption timing verified mathematically.
- Enqueue 1797191638894-TX-U14-LOCK: 24 files, spool sha != base 24/24 (2 JSON based, 4 replaced B106/B107 wav/png, 18 new). gaps_closed=0 json_writes=2 plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 11 beats (skeleton; picture is later LAYER jobs). REF-U14 JSON+audio ok and landed receipt still owed.
- No live branch edit, no GitHub call by worker, no review clips; staging only via stage_writer.py enqueue with --base-from pristine.
- Pause 0.20 + pace near band top was forced by the 20:00 cap inside this unit; a global pause trim would let Unit 14 restore 0.45 pauses — parent/Hadi decision.
