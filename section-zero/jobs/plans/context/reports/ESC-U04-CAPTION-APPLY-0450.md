# ESC-U04-CAPTION-APPLY-0450 (row 40371) — B041-B048 caption keys stage-apply

STATS: captions 8/8 exact locked (unit-04/REF.md exec0441-1214 lines 40-47); spool 1797242827652-ESC-U04-CAPTION-APPLY-0450, 2 files based 2; b040-045 base 83fb1ed62adf -> spool 19708c2694ed, b046-050 base 108df1a864fe -> spool 7330b4081be4 (spool!=base both); validate_compartments 0 errors/15 warnings, validate_scene --no-smooth 0 errors/50 warnings 195 beats, before and after; gaps_closed=0 json_writes=2 queued plan_ready=no.

CLAIMS:
- Pristine bases = staging head 54e536bb blobs in state.json rem; enqueue via stage_writer.py only with --base-from work/40371/pristine, queue 0->1, no GitHub, never live, no picture/background, no clone, 20308 untouched.
- Diff confined to 8 added written.caption lines (+ narration commas) in b040-045/b046-050; frozen-subtree canonical hash with caption keys removed identical before/after: b040-045 deee5601dcd9, b046-050 9e94d11d6221.
- Validators run on work/40371/root2 (staging-matching tree, validator blobs = staging): val2_comp_before/after.txt, val2_scene_before/after.txt in work/40371/; default smooth check crashes pre-existing in scene_motion.py on this tree, --no-smooth used and named.
- Landed receipt owed (staging writer next batch); parent 40051 Execute verify dl 2026-12-14 05:20 EST + different-worker review before flip.
