# AUDIO-B005-TRUNC report (row 24602, 2026-12-13 22:13 EST)

## STATS
- Blocker check: current staging head 2683952c; tree work/24722-root = staging rem on all 114 scene JSONs; validate_compartments 0 errors/0 warnings (stale work/24602-root still 1 error: variant alt-b094.1 fork/rejoin B094.1/B094.2 missing or unordered).
- Rebased diff (work/24602b-root vs pristine work/24602b-pristine): system/scenes/section-zero/b001-005.json voice-05 ravi {asset: ravi-b005, len: 3.18} -> "ravi-b005"; base blob cdbfa189 = staging rem, result blob fab5ee3e = prepared blob.
- B005_ravi.wav 48k mono24, 3.603125 s; speech above -35 dBFS 0.0745-3.5393 s; speech_beyond_cut 0.3593 s at len 3.18 -> 0.0000 at full take.
- Validators on rebased tree: validate_compartments 0 errors/0 warnings; validate_scene.py --no-smooth exit 0, SUMMARY 0 errors/47 warnings, no voice-05 line.
- Enqueued 1797217971956-AUDIO-B005-TRUNC (based 1); spool sha fab5ee3e != base cdbfa189 verified; json_writes=1 enqueued; no GitHub calls; live branch untouched.

## CLAIMS
- B005 Ravi speech no longer cut: full 3.603 s take plays, speech ends 3.539 s inside the window.
- Check: grep voice-05 in validate_scene --no-smooth output = no lines; STAGE_QUEUE entry 1797217971956-AUDIO-B005-TRUNC spool hash fab5ee3e vs base cdbfa189.
