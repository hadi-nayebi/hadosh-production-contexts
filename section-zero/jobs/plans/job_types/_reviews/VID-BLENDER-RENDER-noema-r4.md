# VID-BLENDER-RENDER v5 deep review r4 — Noema, 2026-12-15 Queue J
type: VID-BLENDER-RENDER v5 (Ravi) · method: whole file read at head 2a12e086, planted inputs run, asset_checks selftest 81/81 exit 0. r3 fixes verified: range/fps/duration tie, disjoint ranges, full blend/still sha, blend header and unmodified, samples floor, origin reviewer-only stated.
step 1: claim with source sha mismatch held, blend re-hashed at seal by blend-file deliverable now
step 2: confirm range fps output size, range and fps are resolved tokens compared by render-record
step 3: render only minted range with split before claiming, disjoint sibling check prevents overlap claims
step 4: encode record checks and handoff, synthetic clip matching still instant still passes mechanically below
step 5: seal readback plus structured note, blend unmodified proof is in deliverables not prose only
deliverable 1: duration planted-fail: synthetic 3s testsrc2 exit 0 run, duration tied to range by deliverable 7
deliverable 2: dims planted-fail: 640x360 exact to image_min_px exit 0 run, but plan row frame size is never resolved as frame_w/frame_h, so a clip at minimum size passes even when plan frame is larger
deliverable 3: content planted-fail: synthetic sampled frames exit 0 run, real content does not prove scene origin
deliverable 4: motion planted-fail: synthetic moving clip exit 0 run, frozen refused in selftest
deliverable 5: provenance planted-fail: complete record exit 0 run, values tied by later deliverables
deliverable 6: record-values planted-fail: samples 64 render 10 engine pattern exit 0 run, reversed range refused in selftest
deliverable 7: render-record planted-fail: range 1-75 fps 25 equals 3s exit 0 run, range not minted refused in selftest
deliverable 8: range-disjoint planted-fail: sibling 50-124 same blend refused exit 3 run, disjoint exit 0 before sibling added
deliverable 9: record-sha-full blend planted-fail: full sha exit 0 run, prefix and fake blend refused in selftest
deliverable 10: blend-file planted-fail: real header at source sha exit 0 run, modified blend refused in selftest
deliverable 11: record-sha-full still planted-fail: full still sha exit 0 run, still tied to record exactly
deliverable 12: ssim planted-fail: synthetic clip vs still extracted from itself exit 0 ssim 0.999 run, origin beyond still instant is reviewer-only as review_method now states
deliverable 13: hq note planted-fail: structured note exit 0 in sibling runs, one-letter note refused in selftest
standards: visual V5 V8 V12 V14
deps: BL-MODEL, BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE and BL-STILL produce approved scene and still, ASSET-PLAN produces plan row; ASSET-REGISTER downstream
verdict: change
change: resolve frame_w/frame_h from plan row and dims --exact against plan frame, not image_min_px, since ready_when and output promise frame size while deliverable 2 proves only minimum size exactly
