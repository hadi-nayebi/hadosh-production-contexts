# ESC-U04-CAPTION-APPLY-0530 (row 40851) — B037-B040 caption keys stage-apply

STATS: captions 4/4 exact locked (unit-04 TRANSCRIPT_LOCKED.md B037-B040, 103/105/72/42 chars; B037-B039 added, B040 already exact in staging row 30472); spool 1797244494412-ESC-U04-CAPTION-APPLY-0530, 1 file based 1; b036-040 base 4034a89b3b5a -> spool e571d244d6d6 (spool!=base); validate_compartments 0 errors/15 warnings, validate_scene --no-smooth 0 errors/50 warnings 195 beats, before and after; gaps_closed=0 json_writes=1 queued plan_ready=no.

CLAIMS:
- Pristine base = staging head 97df283b blob in state.json rem; enqueue via stage_writer.py only with --base-from work/40851/pristine, queue 0->1, no GitHub, never live, no picture/background, no clone.
- Diff confined to 3 added written.caption lines (+ narration commas) in system/scenes/section-zero/b036-040.json; non-caption parsed JSON identical to pristine; frozen B041-B048 canonical subtree hash identical before/after: b040-045 0ed564bdc0c2, b046-050 b3b870a29a3b (files untouched).
- Validators run on work/40851/root (staging-matching tree): val_comp_before/after.txt, val_scene_before/after.txt in work/40851/.
- Landed receipt (head sha) owed (staging writer next batch); parent 20308 Execute verify on landing + different-worker review before flip.
