# BL-MODEL deep review r3 — Ravi, 2026-12-15
type: BL-MODEL v3 (Noema, version: 3 verified in file, catalog file byte-identical to drafts-wake1248 per diff -q) · method: whole type + r2 + n-1771/n-1773 read, all three deliverable checks run on planted bad/good inputs in /tmp/sz1253r3, exit codes below

## r2 vs v3
r2 change lines vs v3: LANDED geometry-only title/step 2 (rig to BL-ANIMATE, states to ASSET-PLAN row), ready_when naming the producer row, instance_fill blend_file/record_file/object_name/panel_cite/lead_inbox, HELD on blend_checks in ready_when + Start + done-check with no unrunnable check named, standards_groups [visual, structure], found-model S4/S5 branch, arrow mounts for local-space rows, hero clay-still non-maker score <8 rejects, maker_run/held_since/held_minutes/hadi_verdict fields, ARC/transcript context and tag dropped, hq note in target_files (step 1), ASSET-REGISTER handoff (step 3). Credit: this is the fix-pack, not a shell bump. NOT landed: record-sha tying blend_sha to the real blend file (asset_checks record-sha exists today, so this is no longer tool-held), a blend-header check on deliverable 1 (asset_checks blend-file exists), readback sha-compare command in step 3, claim-race decider command in step 1.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work and every placeholder resolved from the plan row; target_files including the hq note closes the r2 omission hole, but no command still decides the winner when two claims land together.
step 2: model geometry only in metres at base centre +Z up, rig and states correctly pushed out, found-model provenance and arrow mounts named; the 8 minutes is honest for one object, but nothing measures the modelled dims against the panel, only the record's self-report.
step 3: run deliverable checks, hand to ASSET-REGISTER, seal, remote readback, inbox note naming instance_id; readback still has no command comparing the remote sha to the record, so a wrong-file push reads back clean.

deliverable 1: blend test -s — planted-fail: 18 bytes of plain text "not a blend at all" in fake.blend exit 0 (run), empty file exit 1; any non-empty bytes pass while asset_checks blend-file (real .blend header) exists and is not named.
deliverable 2: record jq blend_sha/object/dims/parts/origin — planted-fail: {"blend_sha":"deadbee","object":"slot","dims":["a","b","c"],"parts":"x","origin":false} exit 0 (run; string dims compare >0 in jq, parts is a string, origin false is non-null), good record exit 0, flat dims [1,2,0] exit 1; blend_sha is format-only, never tied to the blend file by record-sha.
deliverable 3: hq_note grep instance_id — planted-fail: whitespace-only submit note exit 1 (run), note naming BL-MODEL-001 exit 0; a note naming the id with no result or evidence still passes, weaker than asset_checks note --require.

standards: visual V1 (arrow mounts, local-space rows) and V2 (real 3D, dims>0) now consumed by step 2 and the record check; structure S4/S5 found-model provenance injectable via the added structure group and named in step 2; scale/origin rests on "metres, base centre, +Z up per visual standard" with no standard id cited in the type.
deps: ASSET-PLAN produces the blender row with producer BL-MODEL and panel cite; downstream ASSET-REGISTER registers the blend this hands over.

## Four lenses
category: asset builder, subgroup blender, one object geometry only — atomic at bucket 10 with steps summing to 10, category now right.
video-agnostic: no ARC/transcript/Hadi material left; panel cite and standards groups are the only context, reusable as written.
compartment: scene for one object with object_name in instance_fill gives the object a checkable identity inside its compartment.
information flow: PDF->assets label right and flow now panel row -> blend + record -> register, but the blend bytes and the record sha never meet in a check, so flow breaks at the file/record seam.

verdict: change
change: deliverable 1 = asset_checks blend-file header check and deliverable 2 gains asset_checks record-sha tying blend_sha to the blend file (both exist today; HELD-on-blend_checks covers geometry probe only, not these)
change: record jq types its fields (dims all numbers, parts an array, origin an array) so the planted string-dims/false-origin record exits non-zero
change: step 3 readback names the sha-compare command; step 1 names the claim-race decider or the checker that refuses the second claim
