# TX-U09-LOCK report — row 11236, 2026-12-13 12:22 EST

## STATS
- Unit 9 locked beats staged: 12 (B083 664.991358 → B086.6 ends 743.988731: B083 B083.1 B084 B085 B085.1 silent 3.0s B086 B086.1-B086.6); narration byte-exact vs plans/context/units/unit-09/TRANSCRIPT_LOCKED.md 11/11 spoken, audio+caption on black, fragments b083-086a.json + b086b-087.json.
- Pre-lock wording removed from default (B083 question opening, house/casa step, token-space line; no transformer, no spoken thirteen).
- Retime B087+ / alt-b087+ +28.773621s via time_insert.py at 715.21511; film clock hold removed + 51 later node local times shifted so captions advance through new beats (caption local == clock(onset), diff 2e-6); alt fork/rejoin re-pinned B084/B086/B086.2/B086.4; music_fill.py --write 9 edits anchors err 0.0; runtime 930.015s, beats 136->139.
- Ravi TTS takes 11, pace 4.918-5.219 syl/s speech-only (-35 dB d=0.05), all in 4.8-5.4 band, never clone, never time-stretched; caption cards 12.
- ASR faster-whisper small.en word-for-word MATCH 9/11; B086.4 only 'chat bots' split; B086 foreign words phonetic TTS input (bah-toh/boat/foo-neh/gah-yeg), ASR heard 'Bato, boat, fune, ga-yeg' — ear check owed.
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing in local mirror), 0 new.
- Identity render x2 attempted 3x fast lane, timed out under load (115s cap) — owed to review; caption timing verified mathematically.
- Enqueue 1797182400839-TX-U09-LOCK: 47 files, spool sha != base 32/32 based, 15 new wav/png, equal 0. gaps_closed=0 json_writes=24 plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 12 beats (skeleton; picture is later LAYER jobs per Unit 9 PDF).
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from pristine (pristine verified vs stage state rem: 2461 match, 2 differ outside this range b061-065/b072-075a, 22 missing-local).
- Flag: TX-U08-LOCK captions for beats after its old_end (B079.6+) have node local times inside its film-clock hold, so they likely play late; review should check identity frames at B082.8.
