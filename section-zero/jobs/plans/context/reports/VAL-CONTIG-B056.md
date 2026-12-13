# VAL-CONTIG-B056 row 12762
## STATS
b055_end_post_12761: 373.743401 b056_start_before: 373.147879 overlap_s: 0.595522
delta_s: +0.595522 shifted_values: 1665 (beat_edges 12, time_values 46, track_keys 1607)
b056_after: 373.743401-380.600026 b060_end_after: 412.574900
validator_errors: 15->14 validator_warnings: 36->36 new_errors: 0
music_fill_check_exit: 0 (edits current, work/12762/music-check.out; root not enqueued)
enqueue_id: 1797165235927-VAL-CONTIG-B056 files: 4 spool_ne_base: 4/4
still_390px: work/12762/png/b056_start_373.743401_390px.png + b056_start+1s_374.743401_390px.png
## CLAIMS
Measured on current staging (head 6edc9dd3; b036-040 d25ce5fd, b061-065 2a9e4c64, b056-060 fc7637ec all = stage state.json rem) with row 12761's b051-055 overlay bcac4fd8: B055 end 373.743401 vs B056 start 373.147879, overlap 0.595522s remained, so the fragment was retimed, not a no-op.
b056-060.json whole-fragment +0.595522s via work/12762/shift.py (beats, audio windows voice-b056 373.993401-380.339734 through voice-b060 404.075713-412.348921, node/caption times, track keys); B056 start 373.743401 == B055 end.
Alt pins pointing at this fragment re-pinned (alt-b055 rejoin 373.743401, alt-b056 fork 373.743401 / rejoin 380.600026, alt-b060 fork 403.825713) so the retime creates no new validator errors; alt-b055 fork and alt-b060 rejoin untouched (rows 12765/12763).
Validator work/12762/validate-before.out 15 errors/36 warnings -> validate-after.out 14/36; error diff is the B056 contiguity line removed only (B061 line magnitude changed to overlap 6.599322, row 12763).
music_fill.py --check exit 0, edits current (anchors B049/B078/B087/B095 err 0.0); root JSON not enqueued because --write would be a spool==base no-op.
Enqueue 1797165235927-VAL-CONTIG-B056, base-from pristine work/12762/pristine, spool sha != base sha 4/4 (b056-060 fc7637ec->3733f137, alt-b055 a6383abf->eb0f9de0, alt-b056 0f683c5e->8df6181c, alt-b060 fec43164->9455edb8).
Caveat: row 12761 b051-055 (-4.501416s) was still claimed and not landed on staging at enqueue (rem b051-055 1614f8b0, B055 end 378.244817); B056 contiguity on staging holds once 12761 lands.
