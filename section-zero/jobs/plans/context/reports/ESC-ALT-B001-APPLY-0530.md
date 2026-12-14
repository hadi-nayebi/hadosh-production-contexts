# ESC-ALT-B001-APPLY-0530 (row 40891) — alt-u01-2 question-first B001 staging apply (parent 25897)

STATS: json_writes=1 (staging enqueue, lands next writer batch) gaps_closed=0 plan_ready=no; validator 0 errors/48 warnings before=after; pace 5.10 syl/s; ASR WER 0.0.

CLAIMS:
- (1) Staged via stage_writer enqueue 1797244882083-ESC-ALT-B001-APPLY-0530, 11 files, spool!=base: root spool 9e1ccd99 vs base 3aa610f4 (current staging root + exactly 2 $include lines alt-u01-2 variants/assets); alt-u01-2.json 18571B sha256 9ff9ab72 new, 1 wav + 8 caption PNG new. Never live; row 25937 untouched.
- (2) Take: row 25897 binary 194156B sha256 c58b7226 absent on Ravi VM (find alt-u01-2 = 0), regenerated Ravi TTS speed120 no clone (30839 precedent): 48kHz mono 24-bit 596262B sha256 0b1a5680, speech 0.070-3.991=3.921s, pace 20/3.921=5.10 in band 4.8-5.4, clip at 0.10 ends 4.09 < hold_s 4.46. Literal check sha c58b7226 not met, named not claimed.
- (3) ASR faster-whisper-small.en via skel_asr.py: WER 0.0, 13/13 words exact for the B001 line.
- (4) Option b compartment form: fork B001/rejoin B009, default a inline, decided null, hold_s total 37.171, caption cards on black, workshop-reveal design note only; B002 clip omitted (take owed 25937, never parallel), B003-B008 approved takes shifted -1.407s.
- (5) Identity: validate_scene.py --no-smooth SUMMARY 0 errors 48 warnings runtime default-only 1201.483s identical before/after; root diff only the 2 include lines, default frames equal by construction (fork-1 n/a).
- Check: grep exec0541-1214 plans/jobs/ctx/40891.md; queue id 1797244882083-ESC-ALT-B001-APPLY-0530 in STAGE_QUEUE.jsonl or stage LOG batch.
