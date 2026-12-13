# TX-U08-LOCK report — row 11021, 2026-12-13 10:59 EST

## STATS
- Unit 8 locked beats staged: 15 (B079.1 579.004815 → B082.8 ends 664.991358: B079.1-B079.6 B080 B080.1 B082.1 B082.2 B082.4 silent 2.0s B082.5 B082.6 B082.7 silent 3.0s B082.8); narration exact vs plans/context/units/unit-08/TRANSCRIPT_LOCKED.md 13/13 spoken, audio+caption on black.
- Pre-lock wording removed from default (tips-cover-a-ball, training-text line, sail-to-sailed, thin-it-out/thirteen); B082.3 already retired by TX-U07-LOCK.
- Retime B083+ / alt-b084+ +53.096002s via time_insert.py; music_fill.py --write 9 edits (B087 cue tail_join=true, same fix as B049/B095 anchors); runtime 901.241s.
- Ravi TTS takes 13, pace 4.836-5.263 syl/s speech-only (-35 dB d=0.05), never clone, never time-stretched; caption cards 15.
- ASR exact 13/13 selected takes (faster-whisper small.en; B079.3 "Chat GPT" split only).
- Validator 2 errors before = 2 after (pre-existing B061 contiguity + B075.1 caption missing in local mirror), 0 new.
- Identity render x2 attempted, timed out under load (warm queue >5 min, cold 110s) — owed to review.
- Enqueue 1797177561089-TX-U08-LOCK: 56 files, spool sha != base 30/30 based, 26 new wav/png, equal 0. gaps_closed=0 json_writes=30 plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 15 beats (skeleton; picture is later LAYER jobs per Unit 8 PDF).
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from pristine.
