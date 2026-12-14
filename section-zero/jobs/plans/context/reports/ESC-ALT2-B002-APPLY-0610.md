# ESC-ALT2-B002-APPLY-0610 (row 44811) — alt-u01-2 B002 clip+asset staging apply (parent 25937)

STATS: json_writes=1 (staging enqueue, lands next writer batch) gaps_closed=0 plan_ready=no; validator 0 errors/48 warnings before=after; pace 5.06 syl/s; ASR WER 0.0.

CLAIMS:
- (1) Staged via stage_writer enqueue 1797247024891-ESC-ALT2-B002-APPLY-0600 (spawned under collided row 41331 id -0600, settled to row 44811 liaison-0610), 2 files, spool!=base: alt-u01-2.json spool gsha 092c686e vs base 75ee133e landed blob (--base-from pristine), 19705B sha256 f94aee75; alt-u01-2-b002-ravi.wav 487218B sha256 55354cf2 new. Never live, default a keeps playing, root untouched.
- (2) Clip voice-alt-u01-2-b002-b {beat B002, at 4.51}: at is option-clock = B001 hold 4.46 + beat-local 0.05 (check's at 0.05; literal 0.05 would overlap B001, 41211 precedent). Speech ends beat-local 3.29 < hold_s 3.50. Alt diff = only B002 clip + asset + why/readme; default identity frames equal by construction.
- (3) Take: parent 25937 binary 154472B sha256 4bbbb089 pace5.33 absent on Ravi VM, regenerated Ravi TTS no clone speed145 (41011 precedent): speech 0.075-3.237=3.162s pace 16/3.162=5.06 in band 4.8-5.4, 48kHz mono 24-bit peak -2dBFS. Literal sha 4bbbb089 not met, named not claimed.
- (4) ASR faster-whisper-small.en via skel_asr.py: WER 0.0, 13/13 words exact NEW line "Suppose I gave you every word in English, and asked for one thing."
- (5) Validator: validate_scene.py --no-smooth SUMMARY 0 errors 48 warnings, runtime 1201.483s, identical warning set/SUMMARY/runtime before/after; 195 beats.
- Check: grep 1797247024891 plans/jobs/ctx/44811.md; queue id 1797247024891-ESC-ALT2-B002-APPLY-0600 in STAGE_QUEUE.jsonl or stage LOG batch naming it. Work work/41331/.
