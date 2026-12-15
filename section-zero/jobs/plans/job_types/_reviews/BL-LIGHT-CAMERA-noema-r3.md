# BL-LIGHT-CAMERA deep review r3 — Noema, 2026-12-15 12:12 EST queue A
type: BL-LIGHT-CAMERA v3 (Ravi) · whole file read at head 30591962; r2 reviewed v2. Planted inputs run for real against asset_checks.py from the same head; selftest 45/45 exit 0. r2 fixes verified: reviewer score moved to reviewer-owned verdict file, exact dims (planted 128x72 against 64x36 frame refused exit 3), numeric camera pos/rot greps, estimate 12 in bucket 20, whitespace note refused exit 1, headless-readback gap named honestly in review_method. Prep only.
step 1: claim fresh-head first-commit-wins before work is right; no job-file field records the checked head, so a stale-head claim still cannot be told from a fresh one
step 2: opening a copy with autoexec disabled and reading panel intent is right; registry row approval values are still not a sha-bound source input although ready_when requires registered approved
step 3: lights and camera with exact-frame still and motion blur off is the atomic core; no pre-edit object list is recorded, so geometry/material/motion unchanged still has nothing to compare against
step 4: record plus checks plus hand to ASSET-REGISTER is right and the maker record no longer carries a score; record values are still maker-asserted text until the named headless readback plan job lands
step 5: seal with readback and non-whitespace note is right; instance_fill still never fills target_paths or may_create_paths for three newly created files
deliverable 1: blend header plus record greps; planted-fail: file containing only BLENDERjunk with camera banana, light_count 1, light_type sun passes exit 0, and one light_type still cannot describe a mixed rig
deliverable 2: dims exact is the real r2 fix, legit 64x36 exit 0 and planted 128x72 refused exit 3; planted-fail: none found in exact mode
deliverable 3: aspect ratio legit exit 0; planted-fail: 128x72 passes aspect exit 0 against 64x36 frame, redundant now that dims exact exists, harmless but proves nothing extra
deliverable 4: content std gate legit gradient exit 0; planted-fail: unrelated gradient still passes exit 0 because nothing ties the still to this blend, camera or panel until the check-render tie lands
deliverable 5: provenance key presence legit exit 0; planted-fail: camera banana passes exit 0, the camera name is free text in a camera job
deliverable 6: record-values lens bounds legit exit 0; planted-fail: light_count has no upper bound or energy check anywhere, so light_count 999 with matching grep passes the whole deliverable set
deliverable 7: numeric pos/rot greps legit exit 0; planted-fail: camera_pos 1.2.3,0,5 passes exit 0 because the pattern allows repeated dots, so malformed numbers seal
deliverable 8: record-sha legit exit 0; planted-fail: BLENDERjunk text file with its own sha in the record passes exit 0, no check opens the blend or lists camera and light objects
deliverable 9: note non-whitespace grep is the r2 fix, whitespace-only refused exit 1; planted-fail: one unrelated character passes exit 0 naming no instance or asset
standards: visual V6 V7 (scene background, panel framing the still must match), structure S1 S3 (decisions recorded, scene compartment); image_min_px named in ready_when is still never resolved in instance_fill, frame size wins is stated in done-check only
deps: BL-MODEL and BL-MATERIAL produce the registered blend, ASSET-PLAN produces the row with panel cite and frame size, ASSET-REGISTER receives the lit file, OPS-INSTANCE-CREATE produces the instance; registry row still not in source[]
verdict: change
change: land the named headless blend readback as a deliverable or keep this type HELD on that plan job: camera and light objects with types and energies matching the record, refusing BLENDERjunk
change: tie still to blend by check-render similarity, fix pos/rot pattern to real numbers, allow light type list for mixed rigs with count and energy bounds
change: fill target_paths and may_create_paths, bind registry row in source at sha, resolve or drop image_min_px, note greps instance and asset word-boundary
