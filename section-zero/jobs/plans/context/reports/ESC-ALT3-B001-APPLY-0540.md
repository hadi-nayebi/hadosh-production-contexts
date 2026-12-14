# ESC-ALT3-B001-APPLY-0540 (row 41011) — alt-u01-3 opening camera move staging apply (parent 25977)

STATS: json_writes=1 (staging enqueue, lands next writer batch) gaps_closed=0 plan_ready=no; validator 0 errors/48 warnings before=after; pace 5.23 syl/s; ASR WER 0.0.

CLAIMS:
- (1) Staged via stage_writer enqueue 1797245635921-ESC-ALT3-B001-APPLY-0540, 11 files, spool!=base: root spool gsha 3e093499 vs base 9e1ccd99 (current staging head 5d64efc1 root + exactly 2 $include lines alt-u01-3 variants/assets); alt-u01-3.json 19221B sha256 19ce3a74 new, 1 wav + 8 caption PNG new. Never live, default a keeps playing.
- (2) Camera node alt-u01-3-b-camera (group tracks stretchX/Y+x): B001 scale 0.94->0.975 pan_x -0.01->-0.005, B002 0.975->1.00 pan_x ->0, keyed at beat holds 0/5.267/9.367 option clock, no film seconds; B003-B008 unscaled identity. Caption cards on black skeleton; approved workshop picture not yet drawn for this option.
- (3) Take: parent 25977 binary 242844B sha256 46fed98b absent on Ravi VM (find alt-u01-3 = 0), regenerated Ravi TTS speed115 no clone (40891 precedent): 48kHz mono 24-bit 748536B sha256 a0f3d505, speech 0.087-5.056=4.969s, pace 26/4.969=5.23 in band 4.8-5.4, clip at 0.10 speech ends 5.07 < hold_s 5.267. Literal check sha 46fed98b not met, named not claimed.
- (4) ASR faster-whisper-small.en via skel_asr.py: WER 0.0, 16/16 words exact approved B001 line.
- (5) Option b compartment form: fork B001/rejoin B009, default a inline B001-B008, decided null, holds total 38.578 (0s delta), B002-B008 approved takes at approved onsets.
- (6) Identity: validate_scene.py --no-smooth SUMMARY 0 errors 48 warnings runtime default-only 1201.483s identical before/after; root diff only the 2 include lines, default frames equal by construction, B003 onward identity (camera settled 1.0).
- Check: grep exec0546-1214 plans/jobs/ctx/41011.md; queue id 1797245635921-ESC-ALT3-B001-APPLY-0540 in STAGE_QUEUE.jsonl or stage LOG batch.
