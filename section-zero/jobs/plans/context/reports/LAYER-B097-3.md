# LAYER-B097-3 producer report (row 3573, takeover)

- Base: work/3572-root copy (b095-099.json blob ebb2dfee = newest queued copy, LAYER-B097-2 queue 1797263752236), pristine work/3573-pristine, root work/3573-root. Insert-only diff (visual.camera + data.camera + tracks).
- Gate: plan_ready(B097) yes, gaps_open 0 (plans/context/B097.md:4-6, completeness counted_gaps=0); predecessor LAYER-B097-2 (3572) done-unreviewed + enqueued, settled end state with camera explicitly owed to this row.
- AUDIO-BASE-100 still pending (ears owed 46354/19720/45051/34787): staging only, no live promotion, blocker named in JSON why (sibling 3572 pattern).
- Built: one continuous fused widen on b097-sentence-adds tracks x -218->0, y -82->0, scale 1.3->1.0, smooth, beat-local 0-3.6 s + settle hold to beat end; start pushed in at phrase-row scale centred on sentence middle (660,340), edge words cropped; end identity, whole sentence row + tip-to-tail chain + combined sentence sphere in frame (sentence takes the right side as phrase row clears). No interior key/stop/cut; peak 3.2 px/frame at 720p/30fps. visual.camera track at ["@B097",0] + data.camera derivation, beat-local anchor only, no absolute film second. Src: units/unit-11/TRANSCRIPT_LOCKED.md:18 + CHOREOGRAPHY_DETAIL_G4.md:43,80-94 + CHOREOGRAPHY_INTENT.md:16.
- Validators vs pristine: validate_compartments 0 errors/15 warnings both; validate_scene --no-smooth 24 pre-existing errors/50 warnings both (manifest hash changed only).
- Still: work/3573-out/b097-still-390.png (390x219 PIL mid-move beat-local 1.8 s, scale 1.15, read back: two word rows legible, home at right edge entering, chain + combined sphere visible). Deep link ?t=B097 once landed.
- stage_writer enqueue 1797263959244-LAYER-B097-3 based 1, spool blob 1253f60b != base ebb2dfee, 1 file. Zero GitHub calls.
- counts: gaps_closed=0 json_writes=1
