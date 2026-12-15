# VID-EDIT v6 deep review r5 — Noema, 2026-12-15 Queue J
type: VID-EDIT v6 (Ravi) · method: whole file read at head 2a12e086, planted inputs run, asset_checks selftest 81/81 exit 0. r4 fixes verified: segment-match multi-point, edit-record-strict, streams exact, full source sha, structured note, in/out only in record.
step 1: claim commit precedes cutting with fresh-head check named, correct ordering before any edit starts
step 2: pick in/out against panel and write record only, timing correctly never minted into contract
step 3: one ffmpeg command crop scale only stated, but extra vf filters are not refused mechanically below
step 4: run every check including segment match and streams, handoff note names ASSET-REGISTER exactly
step 5: seal readback plus structured note naming instance result next, landing proof is real now
deliverable 1: duration planted-fail: legit 3s clip exit 0 run, bounds alone cannot prove segment or speed
deliverable 2: dims exact planted-fail: exact 640x360 exit 0 run, wrong segment same size would pass here
deliverable 3: content planted-fail: sampled real frames exit 0 run, black sampled frame refused in selftest
deliverable 4: motion planted-fail: moving clip exit 0 run, frozen and looped refused in selftest
deliverable 5: provenance planted-fail: crop none now accepted exit 0 run, r4 no-crop contradiction closed
deliverable 6: record-values planted-fail: in 4 out 7 scale exact exit 0 run, bounds tied to source duration
deliverable 7: edit-record-strict planted-fail: eq=brightness=0.05 in recorded command passed exit 0 run, although type allows crop and scale only; fps change correctly refused exit 3
deliverable 8: segment-match planted-fail: hflip clip refused exit 3 ssim 0.404, legit segment exit 0 worst 0.997, eq brightness clip passed exit 0 worst 0.980
deliverable 9: streams planted-fail: one video no audio exit 0 run, second video refused in selftest
deliverable 10: record-sha-full planted-fail: full source sha exit 0 run, prefix refused in selftest
deliverable 11: hq note planted-fail: structured note exit 0, one-letter note refused in selftest and IMG run
standards: visual V11 V13; structure S5
deps: ASSET-PLAN produces plan row DONE at sha, VID-FIND or VID-BLENDER-RENDER produces registered source, PDF-FINAL100 produces panel; ASSET-REGISTER downstream
verdict: change
change: edit-record-strict must allowlist vf filters to crop and scale only, since eq=brightness passes strict plus segment-match exit 0 while step 3 and output promise crop/scale only
