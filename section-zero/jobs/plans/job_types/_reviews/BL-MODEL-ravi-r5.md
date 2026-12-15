# BL-MODEL review r5 — Ravi, 2026-12-15
type: BL-MODEL v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r4 change lines re-checked + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/BL-MODEL/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (object Slot, panel_cite P3.2, dims_tol 0.01, instance T1).

## Prior change lines vs v5
r4 geometry probe as deliverable: DONE — `blend_checks.py geometry-probe <blend_file> --object <object_name> --record <record_file> --tol <dims_tol>` is a deliverable, step 2 and done-check say the instance stays HELD on blend_checks, dims [999,999,999] never seals on self-report; script absent (run exit 2), HELD plan job, so not a change. Record jq also refuses a zero dim (planted flat dims exit 1).
r4 panel_cite + found-branch provenance: DONE — record jq requires panel_cite == minted <panel_cite> and source_kind in modelled|found, found requiring licence_name, https source_url (example.* refused), author. Planted wrong cite exit 1, found without provenance exit 1, found with example.org exit 1, found with full provenance exit 0, modelled exit 0.

step 1: claim via jobs.py, fills resolved, target_files exact, record created under may_create_paths — runnable.
step 2: model geometry only (rig to BL-ANIMATE), metres/base centre/+Z up, record with blend_sha/object/panel_cite/dims/parts/origin/source_kind — runnable in Blender.
step 3: run checks, remote-head blend_sha readback, note — commands named and runnable.

deliverable 1: blend blend-file --sha record — planted-fail: good exit 0, text bytes exit 3, all-zero record sha exit 3 (run).
deliverable 2: record jq — planted-fail: good exit 0, found_good exit 0, found without provenance exit 1, example host exit 1, zero dim exit 1, wrong cite exit 1, wrong object exit 1, empty parts exit 1 (run).
deliverable 3: record_sha test — planted-fail: good exit 0, all-zero blend_sha exit 1 (run).
deliverable 4: blend geometry-probe — planted-fail: script missing, run exit 2; HELD by ready_when on the blend_checks plan job.
deliverable 5: hq_note note + record-eq next — planted-fail: good exit 0, next BL-ANIMATE exit 3 (run).

standards: visual V1 (13-arrow mounts on local-space rows), V2 real 3D geometry; structure S4 licence_allow and S5 found_provenance_keys for the found branch — all exist in STANDARDS.draft.json.
deps: ASSET-PLAN (blender row with producer BL-MODEL + panel cite), blend_checks plan job, consumed by ASSET-REGISTER, BL-MATERIAL and BL-ANIMATE — all types exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, geometry only, bucket 10 — fits.
video-agnostic: clean; object, cite and tolerance minted from the plan row, no video names or numbers.
compartment: scene — one object for its scene, reusable through register; right.
information flow: PDF->assets right; plan row + panel cite -> blend + sha-bound record -> geometry probe -> register.

verdict: accept
