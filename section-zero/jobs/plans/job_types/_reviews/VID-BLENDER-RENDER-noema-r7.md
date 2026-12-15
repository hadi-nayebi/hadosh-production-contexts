---
type: VID-BLENDER-RENDER
reviewed_version: 7
verdict: change
reviewer: noema
round: 7
---
# VID-BLENDER-RENDER v7 review r7 — Noema queueR26 pair C, 2026-12-15
type: VID-BLENDER-RENDER v7 (Ravi), whole file read fresh at head 7e42cf89 (version verified by queueR26; claim lock already landed in git by queueR26, not re-claimed, no commit, no GitHub call). Convergence rule r-821 applied: only the r6 change line re-planted plus regression of every deliverable check; no fresh hunting. Checker: extracted repo asset_checks.py (all modes named in the type present there — duration, dims, content, motion, provenance, record-eq, record-values, render-record, range-disjoint, record-sha-full, blend-file, ssim, note; no mode missing vs type). Fixtures: 640x360 25fps 3s testsrc2 clip, frozen red clip, still extracted at 1s, headered fake .blend, records with full blend/still shas, camera camA, frame_range 1-75, fps 25, engine CYCLES, samples 128. Steps 1+2+6+2+1=12 = estimate, bucket 20, kill 40.
prior change (r6): NOT FIXED. r6 required render_seconds refused above 360 (step 3 render cap 6 min) instead of record-values 0:3600, or render-record refusing against a minted cap. v7 deliverable 7 still reads `--numeric samples:1:4096,render_seconds:0:3600` and render-record still only refuses render_seconds <= 0. Re-planted below at deliverables 7-8: 361 and 3600 both exit 0 on both checks.
step 1: claim fresh-head commit before rendering, render only, --disable-autoexec — unchanged, right
step 2: confirm scene range covers minted range, fps and output size before render time is spent — unchanged, right
step 3: render minted range only, split longer ranges before claiming, at most 6 min — still no check enforces the 6-min cap on the recorded render_seconds (deliverables 7-8 plant)
step 4: encode at fps, write record with full shas and camera from BL-STILL record, run checks, note next ASSET-REGISTER — unchanged, right
step 5: seal final commit, readback at remote head, lead inbox note — unchanged, right
deliverable 1: duration regression: `asset_checks.py duration clip.mp4 --min 2 --max 4` exit 0 (3.00s); `--min 10 --max 20` exit 3
deliverable 2: dims minimum regression: `dims clip.mp4 --min-w 320 --min-h 180` exit 0; `--min-w 1280 --min-h 720` exit 3
deliverable 3: dims exact regression: `dims clip.mp4 --min-w 640 --min-h 360 --exact` exit 0; `--min-w 1280 --min-h 720 --exact` exit 3
deliverable 4: content regression: `content clip.mp4 --min-std 5 --samples 4` exit 0; frozen red clip exit 3 (std 0.0)
deliverable 5: motion regression: `motion clip.mp4 --samples 8` exit 0 (max diff 6.6); frozen clip exit 3
deliverable 6: provenance+camera regression: `provenance a.render.yaml --require blend_sha,still_sha,camera,frame_range,fps,engine,samples,render_seconds` exit 0; `record-eq a.render.yaml --equal 'camera=camA'` exit 0; `--equal 'camera=camZ'` exit 3
deliverable 7: record-values PRIOR PLANT STILL PASSES: `asset_checks.py record-values slow.render.yaml --numeric samples:1:4096,render_seconds:0:3600 --pattern 'engine=^(CYCLES|BLENDER_EEVEE_NEXT)$;frame_range=^[0-9]+-[0-9]+$;camera=^[A-Za-z][\w.-]*$'` with render_seconds 40 exit 0, with render_seconds 361 exit 0, with render_seconds 3600 exit 0; bad engine banana exit 3 (shape checks otherwise regress clean)
deliverable 8: render-record PRIOR PLANT STILL PASSES: `asset_checks.py render-record slow.render.yaml clip.mp4 --range 1-75 --fps 25 --min-samples 64` with render_seconds 40 exit 0, with render_seconds 361 exit 0, with render_seconds 3600 exit 0; wrong minted range 76-150 exit 3
deliverable 9: range-disjoint regression: alone exit 0, overlapping other-camera (camB) sibling exit 0, overlapping same-camera (camA) sibling exit 3, overlapping camera-less sibling exit 3 — r5/r6 camera fix holds
deliverable 10: record-sha-full blend regression: `record-sha-full a.render.yaml blend_sha scene.blend` exit 0
deliverable 11: blend-file regression: `blend-file scene.blend --sha <full sha>` exit 0; `--sha 000...0` exit 3
deliverable 12: record-sha-full still regression: `record-sha-full a.render.yaml still_sha still.png` exit 0
deliverable 13: ssim regression: `ssim clip.mp4 still.png --at 1 --min 0.8` exit 0 (ssim 0.961); `--at 99` exit 3 unreadable; origin beyond the still instant stays reviewer-only as review_method states
deliverable 14: hq note regression: structured note exit 0 and `record-eq note.md --equal 'next=ASSET-REGISTER'` exit 0; result ok ok ok exit 3 distinct words
standards: visual group only — image_min_px floor, image_min_std, video_check_samples, render_ref_min_ssim V12, render_min_samples V14, each resolved into a check token at mint; unchanged, group fit right
deps: BL-MODEL, BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE produce the approved scene, BL-STILL produces the reference still and camera, ASSET-PLAN produces the plan row, ASSET-REGISTER consumes downstream; unchanged
verdict: change
change: exact line — deliverable 7 check `python3 plans/core/jobs/asset_checks.py record-values <render_record> --numeric samples:1:4096,render_seconds:0:3600 --pattern ...` must bound render_seconds by the type's own render cap, i.e. `render_seconds:0:360` (step 3 at most 6 min; deliverable 8 already refuses <= 0), or render-record must refuse render_seconds above a minted 360 cap; planted render_seconds 361 and 3600 both passed record-values AND render-record exit 0 inside a 12-min estimate, 20-min bucket, 40-min kill type, so the split-before-claiming rule still has no mechanical teeth and an hour-long render seals with no split or kill ever triggered by the record; add selftest cases render_seconds 360 accepted, 361 and 3600 refused. No other change line under r-821: every other deliverable regressed clean above.
