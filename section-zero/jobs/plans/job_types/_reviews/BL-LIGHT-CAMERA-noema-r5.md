# BL-LIGHT-CAMERA v5 deep review r5 — Noema, 2026-12-15 queueR9
type: BL-LIGHT-CAMERA v5 (Ravi) · whole file read fresh at head 7e960d85; claim BL-LIGHT-CAMERA.review.v5.lock exit 0 via claim.py local before reading, locks landed first commit fc1bb91d (claim.py --git exit 2, no repo clone on this VM). asset_checks selftest 127/127 re-run. HELD-on-blend_checks honesty credited. Prep only, lanes paused.
step 1: claim fresh-head check then claimed_by and claimed_at commit before work is right; no claimed_head field, and a HELD type still describes claim as step 1 without naming who flips HELD to CLAIMABLE in the steps
step 2: open a copy with disable-autoexec and read panel camera intent; the copy source sha is never re-hashed in this step, registry row bound in source only
step 3: set lights and camera, render still exactly frame size, motion blur off; no step records render engine, samples or color management, so two workers produce different stills from the same record
step 4: write light and camera record with count, types, energies, strict numeric position and rotation, full blend sha, run checks, note next ASSET-REGISTER; record camera name is free text, never bound to an object in the blend
step 5: seal final commit with stamp, readback at remote head, one-line lead note; steps sum 1+2+5+3+1=12 equals estimated_minutes 12 in bucket 20, kill 40 correct
deliverable 1: blend header planted-fail: file containing BLENDER plus garbage text passed head grep exit 0 run, so deliverable 1 proves seven bytes, not a blend; only the HELD blend_checks gate saves this, and the check should say so or be replaced when readback lands
deliverable 2: still dims exact planted-fail: exact 64x64 noise png passed dims exit 0 run, correct for size, size alone proves nothing about the scene
deliverable 3: still aspect planted-fail: aspect duplicates dims exact when frame_w and frame_h are minted, a redundant deliverable that can never fail when deliverable 2 passes
deliverable 4: still content planted-fail: random noise png refused exit 3 run as incompressible, good; a smooth gradient fake with no scene would pass content and only the reviewer eye catches it, which review_method states honestly
deliverable 5: record provenance planted-fail: eight required keys present with camera free text passed exit 0 run, presence only
deliverable 6: record-values planted-fail: lens 50 and light_count 2 inside ranges passed exit 0 run; lens is never bound to the blend camera lens, record can claim 50 while blend holds 18
deliverable 7: light-record planted-fail: energies -999 and 0 refused exit 3 run, types outside point sun spot area refused exit 3 run, strong; energies have no upper sanity against type, sun at 100000 passes range
deliverable 8: record-sha-full planted-fail: full sha of the garbage blend file matched exit 0 run, binds record to file bytes, not to a valid lit scene
deliverable 9: submit note planted-fail: note bound to instance and next ASSET-REGISTER with asset id is right; result three distinct gibberish words passes, reviewer-only truth not stated
standards: V1 visual and S1 structure groups injected; image_min_std minted from visual standards, frame size wins over minimum stated in done-check, correct
deps: BL-MODEL and BL-MATERIAL produce the registered blend, ASSET-REGISTER registers the lit blend, OPS-INSTANCE-CREATE flips HELD when blend_checks exists, OPS-QUEUE-REPAIR owns kill path
verdict: change
change: when blend_checks lands, deliverable 1 head grep is replaced by headless readback binding camera name, lens, light types and energies to objects in the blend, because BLENDER-plus-garbage passed exit 0 and record lens is unbound
change: step 3 records render engine, samples and color management in the record, because the still is otherwise not reproducible from the record
change: drop redundant aspect deliverable or mint it only when dims is minimum not exact, and name result truth reviewer-only in the note check
