# TX-U07-LOCK report — row 10628, 2026-12-13 09:53 EST

## STATS
- Unit 7 locked beats staged: 13 (B066 500.189 → B079 ends 579.005, flipped order B066 B067 B068 B068.1 B071 B076 B073 B075.1 B072 B078 B081 B082 B079); narration exact vs plans/context/units/unit-07/TRANSCRIPT_LOCKED.md 13/13.
- Retired from runtime: B074 B075 B077 B082.3 (B069/B070 already absent); retained B079.1 B080 B082.1 B082.2 B082.4 end 611.895; delta -16.273s, time_insert.py + music_fill.py 9 edits; runtime 848.145s.
- Ravi TTS takes 13, pace 4.811-5.286 syl/s speech-only, never clone, never time-stretched; caption cards 13.
- ASR exact 12/13; B073 ASR drops possessive apostrophes only after 7 takes.
- Validator 1 error before and after (pre-existing B061 contiguity), 0 new. Identity render x2 B068.1 frame md5 f7086aa71cbf065a77dadcffca4a2648 both.
- Rebase: prior enqueue refused; b076-080.json moved in 09:29 batch 43058c8 (LAYER-B077-3-R camera data/tracks on b077-void only, a retired node); base refreshed to current head 43058c89, other 61 file bases still current.
- Enqueue 1797173614492-TX-U07-LOCK: 62 files, spool sha != base 58, new 4 (B068.1/B075.1 wav+png), equal 0. gaps_closed=0 json_writes=1 (enqueued, awaiting stage writer batch) plan_ready=no.

## CLAIMS
- Staging JSON unit matches TRANSCRIPT_LOCKED.md wording/order for all 13 lines (audio + caption on black skeleton; picture nodes shifted with beats, not stretched).
- No live branch edit, no GitHub call by worker; staging only via stage_writer.py enqueue with --base-from rebased pristine.
