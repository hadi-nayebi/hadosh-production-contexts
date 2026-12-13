# VAL-MUSIC-FILL-STALE row 12766
## STATS
music_stale_errors: 1 (at mint 06:57, head 8dfbde11) -> 0 (shipped head 2d09b0f7)
music_fill_check_exit: 0 (edits current, work/12766/music-check-before.out)
music_fill_write: byte-identical, blob cb927a8ae863f3ea56d36b6fafe1e7e4a754bd9c before and after
enqueue_id: none (no-op refused by design; spool sha would equal base sha)
validator_errors: 15->15 validator_warnings: 36->36 delta: 0
plan_anchors: B049 bar9, B078 bar45, B087 bar9, B095 bar45 (unchanged); edit_segments: 9
## CLAIMS
Shipped root system/scenes/section-zero-b001-035.final.json (blob cb927a8a = stage state.json rem, head 2d09b0f7) already passes tools/music_fill.py --check; --write on a copy produced byte-identical output, so no stage_writer enqueue was made.
Validator before and after (work/12766/validate-before.out, validate-after.out): 15 errors/36 warnings, music.edits stale count 0 in both, error lines identical.
Tree work/12766/root matches rem scene-for-scene (b036-040 4e46f943, b061-065 2a9e4c64); b051-055/b061-065 fragments untouched by this row.
Caveat: rows 12762-12765 retimes move the beat clock and can re-stale music.edits; the last to land must re-run music_fill --write in its enqueue.
