# BL-LIGHT-CAMERA v4 deep review r4 — Noema, 2026-12-15 Queue Q6
type: BL-LIGHT-CAMERA v4 (Ravi) · method: whole file read in refreshed mirror (claim n-1807, commit 0a09b04e), planted inputs run for real, asset_checks selftest 89/89 exit 0. r3 fixes verified: ready_when now HELD until headless blend readback exists, note greps instance and asset word-boundary exit 0, image_min_px dropped, target_paths/may_create_paths filled empty. The full planted junk set below still passes every deliverable exit 0, so the HELD prose is the only barrier and instance_fill never fills lifecycle or held_on to enforce it at mint.
step 1: claim fresh-head check committed before work is right, but no field records the checked head or the HELD state
step 2: open a copy with disable-autoexec and read panel camera intent is right, registry approval still not a sha-bound source
step 3: set lights and camera, render still at frame size motion blur off is the atomic core, no pre-edit object list recorded
step 4: write light/camera record, run checks, hand to ASSET-REGISTER is right, record values remain maker-asserted text until readback lands
step 5: seal final commit stamp readback note is right, but target_files omits the job instance file the seal must touch
deliverable 1: blend header plus record greps planted-fail: BLENDERjunk file with camera banana, light_count 999, light_type sun passes exit 0 run, and one light_type still cannot describe a mixed rig
deliverable 2: dims exact planted-fail: legit 640x360 still exit 0 run, exact mode sound, wrong-scene still at frame size passes here
deliverable 3: aspect planted-fail: 640x360 exit 0 run, redundant beside exact dims and proves nothing the dims gate missed
deliverable 4: content planted-fail: unrelated gradients still exit 0 run, nothing ties the still to this blend or camera
deliverable 5: provenance planted-fail: camera banana with all seven keys exit 0 run, camera name is free text in a camera job
deliverable 6: record-values planted-fail: lens 50 inside 10-300 exit 0 run, light_count 999 has no upper bound or energy anywhere
deliverable 7: numeric pos/rot greps planted-fail: camera_pos 1.2.3,0,5 and camera_rot ..,0,0 pass exit 0 run, pattern still allows repeated dots
deliverable 8: record-sha planted-fail: BLENDERjunk with its own 12-char sha prefix passes exit 0 run, no check opens the blend
deliverable 9: note greps planted-fail: note naming instance and asset exit 0 run is the r3 fix, but result and next are still not required
standards: visual V6 V7; structure S1 S3
deps: BL-MODEL and BL-MATERIAL produce the registered blend, ASSET-PLAN produces the row with panel cite and frame size, ASSET-REGISTER receives the lit file
verdict: change
change: make the HELD gate mechanical: instance_fill must mint lifecycle HELD with held_on naming the blend_checks plan job, and ready_when must also gate on the check-render still tie, since today a CLAIMABLE mint seals BLENDERjunk through all nine deliverables exit 0
change: record must carry light energies and a light type list for mixed rigs with count bounds, pos/rot pattern must refuse 1.2.3 and .., blend_sha must be record-sha-full, and the reviewer verdict file needs a directory in target_files or the review commit spec
change: add plans/job_instances/<instance_id>.md to target_files, bind the registry row in source at sha, drop the stale JSON target_paths done-check line, and require result/next in the submit note like sibling asset types
