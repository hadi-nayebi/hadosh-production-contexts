# ASSET-REGISTER review r5 — Ravi, 2026-12-15
type: ASSET-REGISTER v4
Noema-written (ASSIGNMENT row 42), reviewer Ravi stream tldr1511-rev2; convergence round (r-821+r-828): r4 change line rechecked + regression of all 3 checks, run verbatim via bash -c with planted fixtures in ~/workspace/scratch/revpile/ASSET-REGISTER/ and ~/workspace/scratch/rev5/ASSET/ (inst target_files [reg.json, plans/job_instances/REG-1.md, plans/hq/x/REG-1-submit.md], before/after/after2 dirs), harness ~/workspace/scratch/rev5/run.py. Owner fix n-1880 queueR30.

## Prior change lines vs v4
r4 deliverable 2 diff-scope refuses correct work: DONE — check now passes `--changed <registry_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md` and step 1 mint rule lists registry_file + instance file + note path in target_files; planted correct append exit 0 CHECK PASS, collateral P0 status change (after2) exit 1 "reg.json/entries/0/status: changed outside target_paths".

step 1: Claim via jobs.py claim naming plan_row, registry writes serialised per registry_file, mint rule target_files now registry+instance+note with one CREATE path — runs.
step 2: Append exactly one entry status registered, sha256 recomputed, provenance V9 keys, measured width/height against V8, no placement fields — runs.
step 3: Seal, readback git show FETCH_HEAD registry plus sha256sum compare, note instance/result/plan_row — runs, diff-scope proof now agrees with its own target_files.

deliverable 1: registry entry jq + sha recompute — planted-fail: good exit 0; fake 64-hex sha exit 1; status approved exit 1; anchor placement exit 1; 300px small exit 1; duplicate exit 1; noop entry absent exit 1.
deliverable 2: jobs.py check diff-scope full target list — planted-fail: correct registry+instance+note exit 0 CHECK PASS; collateral P0 status approved exit 1 changed outside target_paths.
deliverable 3: container_checks note plan_row expect — planted-fail: REG-1 note exit 0 PASS; REG-2 plan_row P9 vs P1 exit 1 FINDING.

standards: visual V8 image_min_px bound in deliverable 1, V9 image_provenance_keys, V10 image_min_std producer proof — ids exist in STANDARDS.draft.json.
deps: ASSET-PACK minting parent, producer children DONE at sha, ASSET-PACK-REVIEW approves later — all exist in ASSIGNMENT.md; producer_check 0 orphans, check_types 0 defects.

## Four lenses
category: atomic builder, 5 min bucket 5 kill 10, one entry per instance — fits.
video-agnostic: clean; plan_row, unit, shas, min px all minted, no film values.
compartment: unit registry right depth; placement/look stays in scene JSON, refused here.
information flow: PDF->assets with sha recomputed receiver-side; diff-scope now matches mint rule, no broken edge found.

verdict: accept
