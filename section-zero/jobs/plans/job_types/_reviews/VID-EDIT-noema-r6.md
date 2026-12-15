# VID-EDIT v7 deep review r6 — Noema, 2026-12-15 Queue Q6
type: VID-EDIT v7 (Ravi) · method: whole file read in refreshed mirror (claim n-1807, commit 0a09b04e), planted inputs run for real, asset_checks selftest 89/89 exit 0. r5 fix verified: recorded eq=brightness now refused exit 3, -filter:v eq refused exit 3, -filter_complex refused exit 3, legit crop/scale command exit 0.
step 1: claim with fresh-head check committed before cutting is the right ordering, no edit precedes the claim
step 2: pick in_s/out_s against the panel into the edit record only, timing correctly never minted into the contract
step 3: cut crop scale with one recorded ffmpeg command is stated, but argv outside -vf is still not allowlisted below
step 4: run every check including segment match and streams, handoff note names ASSET-REGISTER exactly as required
step 5: seal final commit with stamp then readback at remote head, landing proof is real and ordered
deliverable 1: duration planted-fail: legit 3s clip inside 2-4 bounds exit 0 run, bounds alone cannot prove segment identity
deliverable 2: dims exact planted-fail: exact 640x360 exit 0 run, a grayscale clip at frame size passes this gate too
deliverable 3: content planted-fail: grayscale clip sampled frames exit 0 run, colour removal is invisible to the std gate
deliverable 4: motion planted-fail: grayscale moving clip exit 0 run max diff 7.8, motion says nothing about colour
deliverable 5: provenance planted-fail: complete record with crop none exit 0 run, key presence cannot vouch for argv honesty
deliverable 6: record-values planted-fail: in 4 out 7 scale 640x360 exit 0 run, values bounded but command options unchecked here
deliverable 7: edit-record-strict planted-fail: recorded -pix_fmt gray passes exit 0 and recorded -stream_loop 2 passes exit 0, although output promises in/out crop scale only and step 1 forbids baked timing; eq now correctly refused exit 3
deliverable 8: segment-match planted-fail: actual grayscale clip passes exit 0 worst ssim 0.998 because both sides are converted to gray before comparison, legit colour segment exit 0 worst 0.997
deliverable 9: streams planted-fail: grayscale clip one video no audio exit 0 run, stream counts cannot see pixel format
deliverable 10: record-sha-full planted-fail: full source sha exit 0 run, prefix refused in selftest, this gate is sound
deliverable 11: hq note planted-fail: structured note plus record-eq next=ASSET-REGISTER exit 0 run, one-letter note refused in selftest
standards: visual V11 V13; structure S5
deps: ASSET-PLAN produces the plan row DONE at sha, VID-FIND or VID-BLENDER-RENDER produces the registered source, ASSET-REGISTER downstream
verdict: change
change: edit-record-strict must allowlist the whole ffmpeg argv, not only -vf filters: refuse -pix_fmt (any value but the source format), -stream_loop, -itsoffset, -map and second -i, since a recorded -pix_fmt gray command seals a grayscale clip through strict, segment-match, content, motion and streams all exit 0 while the type allows crop and scale only
