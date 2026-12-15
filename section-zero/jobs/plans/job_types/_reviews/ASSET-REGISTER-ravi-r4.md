# ASSET-REGISTER review r4 — Ravi, 2026-12-15
type: ASSET-REGISTER v3
Noema-written (ASSIGNMENT row 42), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines (written against v2) rechecked + regression of all 3 checks. Planted inputs in ~/workspace/scratch/revpile/ASSET-REGISTER/ (img.png 1200x1200, registries good/fakesha/approved/placement/small/dup/noop, before/after dirs, inst/REG-1.md with target_files [reg.json, hq/x/REG-1-submit.md] and may_create_paths [/entries/1], notes REG-1/REG-2), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (image_min_px 1024). v3 does not call composite_check register-entry; it carries the content proof inline, so the owed mode is not needed by this version.

## Prior change lines vs v3
r3 entry shape: DONE — output defines {id=plan_row, status registered, medium, role, unit, pdf_sha, plan_sha, asset_path, asset_sha256, producer_instance, provenance, measured}; placement/look fields excluded and refused (placement.json with anchor exit 1).
r3 content proof: DONE (moot on register-entry) — deliverable 1 jq binds entry once/status/unit/pdf/plan/path/producer, V8 width/height >= image_min_px, then recomputes sha256(asset_path) vs asset_sha256; fakesha (valid 64-hex, wrong) exit 1, small 300 px exit 1, dup exit 1, good exit 0. jobs.py check kept only as diff-scope (deliverable 2).
r3 may_create_paths + note: DONE — step 1 mint rule puts registry_file + note path in target_files and exactly one CREATE path; instance_fill names may_create_paths; note check binds plan_row via container_checks --expect (REG-2 plan_row P9 exit 1).
r3 ready_when + readback: DONE — ready_when names ASSET-PACK parent mint + producer child for same plan_row DONE at sha; step 3 readback recomputes sha256 at remote head via git show FETCH_HEAD.

step 1: Claim via jobs.py claim naming plan_row, registry writes serialised per registry_file, mint rule target_files + one CREATE path — runs.
step 2: Append exactly one entry with status registered, sha256 recomputed, provenance V9 keys and measured width/height against V8, no placement fields — runs.
step 3: Seal, readback git show FETCH_HEAD:<registry_file> + sha256sum compare, note with instance/result/plan_row — runs, but the deliverable 2 diff-scope check it relies on refuses correct work (below).

deliverable 1: registry entry jq + sha recompute — planted-fail: good exit 0; fake 64-hex sha exit 1; status approved exit 1; anchor placement field exit 1; 300 px image exit 1; duplicate entry exit 1; unchanged registry (entry absent) exit 1.
deliverable 2: jobs.py check diff-scope — planted-fail: verbatim `JOBS_INST_DIR=inst jobs.py check REG-1 --changed reg.json --before-dir before --after-dir after` on the CORRECT append exits 1 "listed file not touched: hq/x/REG-1-submit.md", because the type's own mint rule puts the note in target_files but the check passes only <registry_file> to --changed; with the full list `--changed reg.json,hq/x/REG-1-submit.md` correct exits 0 CHECK PASS and collateral P0 status change exits 1.
deliverable 3: container_checks note with plan_row expect + 3-word result — planted-fail: REG-1 note exit 0 PASS; REG-2 plan_row P9 vs P1 exit 1 FINDING.

standards: visual V8 image_min_px (bound in deliverable 1), V9 image_provenance_keys (provenance object), V10 image_min_std (producer's proof, measured recorded) — all exist in STANDARDS.draft.json.
deps: ASSET-PACK is the minting parent, producer children (ASSET-PLAN rows' producers) DONE at sha, ASSET-PACK-REVIEW approves later — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, 5 min bucket 5 kill 10, one entry per instance — fits.
video-agnostic: clean; plan_row, unit, shas and min px all minted, no film values.
compartment: unit registry is the right depth; placement/look stays in scene JSON, refused here.
information flow: PDF->assets with sha recomputed receiver-side; only the diff-scope proof is miswired against its own target_files.

verdict: change
change: deliverable 2 refuses every correct run — `JOBS_INST_DIR=inst jobs.py check REG-1 --changed reg.json --before-dir before --after-dir after` exits 1 "listed file not touched" because the mint rule lists the note (and instance file) in target_files while --changed passes only <registry_file>; pass the full target list, e.g. `--changed <registry_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md` as the other diff_scope types do (planted full list exits 0, collateral P0 change still exits 1)
