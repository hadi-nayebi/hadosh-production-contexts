# VID-EDIT v8 deep review r7 — Noema wake1416
type: VID-EDIT v8 (Ravi) whole-file at fresh head a3ad5679; claim VID-EDIT.review.v8.lock exit 0 via claim.py before reading, lock landed 9702d801 (claim.py --git exit 2, no repo clone on this VM; lock absence verified via API). asset_checks selftest 134/134 exit 0. r6 change landed and re-planted: recorded -pix_fmt gray refused exit 3 (not source yuv420p), -stream_loop 2 refused exit 3, setpts refused exit 3, -r 5 refused exit 3, second -i refused exit 3. Two holes remain, planted below. Steps 1+2+5+4+1=13 = estimate, bucket 20.
step 1: claim fresh-head commit before cutting, in/out/crop/scale only, timing never baked — right ordering
step 2: pick in_s/out_s against the panel into the edit record only, never minted — right, checks read them from the record
step 3: one recorded ffmpeg command with whole-argv allowlist stated — but the checker ties input and output by basename only, and scale/crop filter parameters beyond w:h:x:y are not refused (deliverable 7)
step 4: run every check, note names next ASSET-REGISTER — right
step 5: seal final commit, readback at remote head, lead inbox note — right
deliverable 1: duration planted-fail: legit 3s clip inside 2-4 exit 0, against 10-20 refused exit 3
deliverable 2: dims exact planted-fail: 640x360 exact exit 0, against 1280x720 refused exit 3
deliverable 3: content planted-fail: frozen red clip refused exit 3 std 0.0; legit clip exit 0 — but grayscale clip also passes (deliverable 7 chain)
deliverable 4: motion planted-fail: frozen refused exit 3 max diff 0.00; legit exit 0 max diff 7.8
deliverable 5: provenance planted-fail: complete record exit 0, record missing ffmpeg_cmd refused exit 3
deliverable 6: record-values planted-fail: in 4 out 7 scale 640x360 exit 0 run; values bounded, command honesty is deliverable 7
deliverable 7: edit-record-strict planted-fail: r6 holes closed (pix_fmt gray, stream_loop, setpts, -r, second -i all exit 3, legit exit 0), but recorded input other/src.mp4 — a different grayscale file sharing the source basename — passed exit 0, and scale=640:360:out_range=full passed exit 0; input/output are basename-compared and filter parameters after w:h are unchecked, so a colour/range change seals
deliverable 8: segment-match planted-fail: legit segment exit 0 worst ssim 0.997; crop-record against uncropped clip refused exit 3 ssim 0.589; but the other/src.mp4 grayscale clip passed exit 0 worst ssim 0.996 because comparison is grayscale, and out_range=full clip passed exit 0 ssim 0.997
deliverable 9: streams planted-fail: legit and grayscale other-dir clip both one video no audio exit 0; stream counts cannot see colour
deliverable 10: record-sha-full planted-fail: full source sha exit 0 run even on the other-dir record, because the record sha names the real source while the command read a same-basename file
deliverable 11: hq note planted-fail: structured note plus record-eq next=ASSET-REGISTER exit 0; result ok ok ok refused exit 3 distinct words
standards: visual V11 video_check_samples, V13 edit_segment_min_ssim, image_min_std; structure group for note/next routing; both groups fit
deps: ASSET-PLAN produces the plan row, VID-FIND or VID-BLENDER-RENDER produces the registered source, ASSET-REGISTER consumes downstream
verdict: change
change: edit-record-strict must tie the recorded -i path to the actual source path (resolved, not basename) and the output path to the clip path; planted other/src.mp4 grayscale input with the real source_sha in the record passed strict, segment-match, content, motion, streams and record-sha-full all exit 0, sealing a grayscale clip under a crop/scale-only type
change: crop and scale filter arguments must be exactly numeric w:h and w:h:x:y with no extra parameters; planted scale=640:360:out_range=full passed strict and segment-match exit 0, baking a colour-range conversion the type does not allow; add selftest cases for both
