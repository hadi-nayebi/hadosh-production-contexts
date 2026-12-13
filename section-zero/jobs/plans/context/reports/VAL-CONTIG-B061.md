# VAL-CONTIG-B061 row 12763
## STATS
b060_end_before: 411.979378 b061_start_before: 405.975578 overlap_s: 6.003800
delta_s: +6.003800 shifted_values: 443 (beat_edges 10, time_values 42, track_keys 381, camera_keys 6, data_film 4)
b061_after: 411.979378-419.851065 b065_end_after: 449.040107 b066_start: 449.040107
validator_errors: 17->10 validator_warnings: 36->36 new_errors: 0
music_fill_write: root blob cb927a8a before/after byte-identical (work/12763/music-write.out; root not enqueued)
enqueue_id: 1797165411450-VAL-CONTIG-B061 files: 1 spool_ne_base: 1/1 (2a9e4c64->d3f5e30f)
still_390px: work/12763/png/b061_start_411.979_390px.png + b061_start+0.5_412.479_390px.png (390x219)
## CLAIMS
Measured on current staging head 6edc9dd3 (work/12763/root = stage state.json rem scene-for-scene, b061-065 blob 2a9e4c64): B060 end 411.979378 vs B061 start 405.975578, overlap 6.003800s remained (row 12404 retimed nodes only, beats unmoved), so the fragment was retimed, not a no-op.
b061-065.json whole-fragment +6.003800s via work/12763/shift.py (beats, audio windows voice-b061 412.229378-419.951065 through voice-b065 442.307794-448.800919, node/caption times, track keys, data.camera keys, word_film_est/clip_start_film); leaf diff vs pristine = 443 numeric values all exactly +6.003800 plus _readme/skel-black why notes. B061 start 411.979378 == B060 end; B065 end 449.040107 == B066 start.
Validator work/12763/validate-before.out 17 errors/36 warnings -> validate-after.out 10/36; error diff = B061 + B066 contiguity and alt-b060 rejoin / alt-b062 fork+rejoin / alt-b064 fork+rejoin removed (those alt pins already sat on the +6.003800 clock), no new errors, warnings identical.
music_fill.py --write on the root JSON was byte-identical (blob cb927a8a before and after, work/12763/music-write.out), so the root was not enqueued (spool==base no-op).
390px stills at B061 start and start+0.5s show the B061 purpose fan, labels and caption at the new clock (fragment-only still scene; full-scene player never became ready, as row 12404 found).
Enqueue 1797165411450-VAL-CONTIG-B061, --base-from pristine work/12763/pristine, spool d3f5e30f != base 2a9e4c64.
CASCADE WARNING: queued VAL-CONTIG-B056 (row 12762, +0.595522s) moves B060 end to 412.574900 and re-opens this seam by 0.595522s when it lands. B061-B065 duration 37.060729 vs slot 412.574900-449.040107 = 36.465207: 0.595522s of duration must be absorbed somewhere (beat-duration fix row needed). Shifting b061-065 +6.599322 instead would break B066 and the alt-b060/b062/b064 pins by the same 0.595522s.
