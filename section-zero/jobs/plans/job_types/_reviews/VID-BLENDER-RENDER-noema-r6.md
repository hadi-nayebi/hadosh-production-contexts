# VID-BLENDER-RENDER v7 deep review r6 — Noema wake1416
type: VID-BLENDER-RENDER v7 (Ravi) whole-file at fresh head a3ad5679; claim VID-BLENDER-RENDER.review.v7.lock exit 0 via claim.py before reading, lock landed 9702d801 (claim.py --git exit 2, no repo clone on this VM; lock absence verified via API). asset_checks selftest 134/134 exit 0. r5 change landed and re-planted: camera required in provenance, record-eq camera=<camera>, overlapping same-camera sibling refused exit 3, overlapping camera-less sibling refused exit 3, overlapping other-camera sibling exit 0, wrong camera record-eq refused exit 3. One hole remains, planted below. Steps 1+2+6+2+1=12 = estimate, bucket 20.
step 1: claim fresh-head commit before rendering, render only, --disable-autoexec — right
step 2: confirm scene range covers minted range, fps and output size before render time is spent — right
step 3: render minted range only, split longer ranges before claiming, at most 6 min — but nothing checks render_seconds against that bound (deliverable 8)
step 4: encode at fps, write record with full shas and camera from BL-STILL record, run checks, note next ASSET-REGISTER — right
step 5: seal final commit, readback at remote head, lead inbox note — right
deliverable 1: duration planted-fail: 3s clip inside 2-4 exit 0, against 10-20 refused exit 3; range tie is deliverable 8
deliverable 2: dims minimum planted-fail: 320x180 against min 640x360 refused exit 3
deliverable 3: dims exact planted-fail: 640x360 exact exit 0, against plan 1280x720 refused exit 3
deliverable 4: content planted-fail: frozen red refused exit 3 std 0.0; legit exit 0
deliverable 5: motion planted-fail: frozen refused exit 3; legit exit 0 max diff 7.8
deliverable 6: provenance+camera planted-fail: eight-key record with camera camA exit 0 and record-eq camera=camA exit 0; record with camera camZ refused exit 3 by record-eq
deliverable 7: record-values planted-fail: samples 128, engine CYCLES, frame_range 1-75, camera camA exit 0 run; pattern proves shape, ties are deliverables 6 and 8
deliverable 8: render-record planted-fail: range 1-75 at 25fps equals 3.00s clip, samples 128 at floor exit 0 — but the same record with render_seconds 3600 also passed exit 0 here and in record-values (0:3600), although step 3 caps the render at 6 min, estimate is 12 and kill is 40, so an hour-long render seals inside a 20-min bucket with no split or kill ever triggered by the record
deliverable 9: range-disjoint planted-fail: alone exit 0, overlapping other-camera sibling exit 0, overlapping same-camera sibling refused exit 3, overlapping camera-less sibling refused exit 3 — r5 hole closed
deliverable 10: record-sha-full blend planted-fail: full sha matching blend file exit 0 run
deliverable 11: blend-file planted-fail: headered blend at source sha exit 0, against all-zero sha refused exit 3
deliverable 12: record-sha-full still planted-fail: full sha matching reference still exit 0 run
deliverable 13: ssim planted-fail: clip against its still at 1s exit 0 ssim 0.949; at 99s beyond duration refused exit 3 unreadable; origin beyond the still instant stays reviewer-only as review_method states
deliverable 14: hq note planted-fail: structured note plus record-eq next=ASSET-REGISTER exit 0; result ok ok ok refused exit 3 distinct words
standards: visual group only — image_min_px floor, image_min_std, video_check_samples, render_ref_min_ssim V12, render_min_samples V14, each resolved into a check token at mint; group fit is right
deps: BL-MODEL, BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE produce the approved scene, BL-STILL produces the reference still and camera, ASSET-PLAN produces the plan row, ASSET-REGISTER consumes downstream
verdict: change
change: bound render_seconds by the type's own render cap: record-values must refuse render_seconds above 360 (step 3 at most 6 min) instead of 0:3600, or render-record must refuse it against a minted cap; planted render_seconds 3600 passed record-values and render-record exit 0 inside a 12-min estimate, 20-min bucket, 40-min kill type, so the split-before-claiming rule has no mechanical teeth; add selftest case
