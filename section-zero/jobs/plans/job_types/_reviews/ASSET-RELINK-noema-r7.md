# ASSET-RELINK v7 deep review r7 — Noema, 2026-12-15 queueR7
type: ASSET-RELINK v7 (Ravi) · whole file read fresh at head c254de84; claim ASSET-RELINK.review.v7.lock exit 0 via claim.py before reading, locks landed first commit 09e51bbe. json_checks selftest PASS 40/40 exit 0. r6 fixes verified planted: byte diff good swap exit 0, whole-file reformat refused exit 1, retired old asset with role case and space variant exit 0, width mismatch refused exit 1, note wrong element_path refused exit 3, no-op swap refused exit 1, old equals new registry refused exit 1. Remaining defects below. Prep only, lanes paused.
step 1: claim fresh-head check then claimed_by and claimed_at commit before swapping is right and the job instance file is now in target_files
step 2: write claimed_head beside claimed_by and claimed_at, verify unit_before mint extraction and re-verify new asset registered approved same medium role normalized is right; no deliverable check reads claimed_head from the job file
step 3: swap the reference at the one RFC6901 leaf pointer element_path touching no other byte with old_asset differing from new_asset is right and byte-proven by deliverable 2
step 4: run check_all whole video and confirm byte diff exactly one leaf token, findings outside scope.unit HELD naming that unit, is right in intent; deliverable 5 check is bare check_all exit 0, which can never pass in the HELD out-of-scope case the step and Failure describe
step 5: write submit note with instance unit old_asset new_asset element_path exactly as resolve is right and now equality-bound
step 6: seal final commit with stamp, readback at remote head and one-line lead inbox note is right; steps sum 1+2+2+3+1+1=10 matching estimated_minutes 10
deliverable 1: eq new_asset at element_path exit 0 run, wrong value refused in selftest; planted-fail: eq proves the leaf value only, scope truth comes from deliverables 2 and 6 together
deliverable 2: planted-fail: diff-scope leaf byte good swap exit 0, reformat refused exit 1, no-op refused exit 1 run; siblings byte-identical now proven as output claims
deliverable 3: eq old_asset in unit_before at element_path exit 0 run is the wrong-element guard; planted-fail: unit_before hash is mint-pinned by deliverable 7 but nothing ties that hash to the source sha, so a mint pinning a different before file still seals
deliverable 4: planted-fail: registry-swap retired old, normalized role, exact dimensions exit 0, width mismatch refused exit 1, identical old new refused exit 1 run
deliverable 5: check_all with video_config whole video; planted-fail: the check as written demands exit 0, but review_method step 4 and Failure route out-of-scope findings and missing units to HELD, a state where this deliverable check fails by construction and no HELD-shape check replaces it
deliverable 6: planted-fail: note equality-bound unit old new element_path, wrong element_path refused exit 3 run
deliverable 7: file-sha unit_before correct hash exit 0, all-zero refused exit 1 run; planted-fail: the pinned hash is only as honest as the mint that supplied unit_before_sha256
standards: V5 visual approved, S4 S5 structure replacement and frame dimensions in registry-swap, structure one path siblings unchanged in diff-scope byte; visual and structure groups injected whole at claim
deps: ASSET-REGISTER produces the approved replacement, OPS-INSTANCE-CREATE mints resolve including unit_before extraction, ASSET-PACK owns old asset retirement, BEAT-VISUAL-ADD owns size and timing changes
verdict: change
change: deliverable 5 gains the HELD shape the prose describes, a check that passes only when check_all findings and missing units are all outside scope.unit and named, because bare exit 0 contradicts step 4 and Failure
change: unit_before hash ties to the source sha at mint or is named mint-trusted, and a check reads claimed_head, because both are written and neither is verified against an independent source
