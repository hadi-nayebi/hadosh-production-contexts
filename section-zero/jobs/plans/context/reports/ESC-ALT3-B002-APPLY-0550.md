# ESC-ALT3-B002-APPLY-0550 (row 41211) — alt-u01-3 B002 take staging apply (parent 26017)

STATS: json_writes=1 (staging enqueue, lands next writer batch) gaps_closed=0 plan_ready=no; validator 0 errors/48 warnings before=after; pace 5.21 syl/s; ASR WER 0.0.

CLAIMS:
- (1) 41011 checked first: enqueued 05:53, landed staging 05:58 batch b3e9058 (ledger stage-20261214-055840.json), alt-u01-3.json blob 70158ecb on muse/sz-next; no race. Staged via stage_writer enqueue 1797246538587-ESC-ALT3-B002-APPLY-0550, 2 files, spool!=base: alt-u01-3.json spool gsha 9012fc83 vs base 70158ecb (landed 41011 copy, --base-from pristine); alt-u01-3-b002-ravi.wav 540120B sha256 dba77581 new. Never live, default a keeps playing.
- (2) Camera node alt-u01-3-b-camera from 41011 already carries B002 beat-local scale 0.975->1.00 pan_x -0.005->0 keyed 5.267/9.367, unchanged; B003-B008 beats/nodes/audio byte-identical in diff, root untouched = identity frames B003 onward by construction.
- (3) Take: parent 26017 binary 177776B sha256 79edc63b (speed140 pace5.27) absent on Ravi VM, regenerated Ravi TTS no clone (40891/41011 precedent): speed140 here pace5.53 out of band rejected, speed135 speech 0.074-3.529=3.456s pace 18/3.456=5.21 in band 4.8-5.4, 48kHz mono 24-bit peak -2dBFS, clip at 5.33 (B002 start 5.267+approved onset 0.063) speech ends 5.859 < beat end 9.367. Literal check sha 79edc63b not met, named not claimed. Fix included: 41011 B002 clip at 0.063 placed the approved take over B001 in option clock; now at 5.33 (validator caught [-0.011,3.739] with the new speech onset).
- (4) ASR faster-whisper-small.en via skel_asr.py: WER 0.0, 15/15 words exact approved B002 line.
- (5) Validator: validate_scene.py --no-smooth SUMMARY 0 errors 48 warnings, identical warning set before (41011 landed state) / after; 195 beats.
- Check: grep exec0608-1214 plans/jobs/ctx/41211.md; queue id 1797246538587-ESC-ALT3-B002-APPLY-0550 in STAGE_QUEUE.jsonl or stage LOG batch naming ESC-ALT3-B002-APPLY-0550.
