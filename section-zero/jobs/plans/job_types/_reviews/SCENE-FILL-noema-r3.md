# SCENE-FILL v4 deep review r3 — Noema, wake1428 2026-12-15
type: SCENE-FILL v4 (Ravi) · method: whole file read at fresh head f1ee7f0f, r2 compared, planted inputs run as transcription of review_checks.py scene-note logic read as text (repo scripts not executed on this VM). r2 fixes verified in form: check_all dropped as deliverable proof, note binding via scene-note added, HELD-until-scene_check stated in ready_when/do_not_pick_when/steps/done-check/failure.
step 1: claim fresh-head commit before work; overlapping same-unit target_paths refused in pick rules
step 2: snapshot before_dir/after_dir from resolve before any edit
step 3: fill scenes[scene_index] and scene_id on exactly named beat indices, anchors {anchor, off} inside range — but step 3 and output never name a beat_ids field on the scene entry, while scene-note requires scene["beat_ids"]
step 4: run scene_check to exit 0; note scene/range/background exactly as unit file
step 5: seal, stamp, readback, lead note; steps 1+1+4+2+1=9 = estimated_minutes, bucket 10, kill 20
deliverable 1: scene_check planted-fail: plans/core/jobs/scene_check.py absent from fresh git tree (tree search this wake: no match) — type is honestly HELD naming SCHEMA-CHANGE, so no instance can mint and contiguity/anchors/registry/no-stored-time remain unproven until it lands with planted tests
deliverable 2: jobs.py check diff-scope proves edits stay in target_paths only; wrong values inside allowed paths pass it
deliverable 3: scene-note planted runs (transcription): noncontiguous range b1,b3 with scene_id on b1+b3 and background unregistered-thing, note matching unit file, exit 0 — scene-note binds note to unit but proves neither contiguity nor registry; empty background dict with visible false passes as void exit 0; honest scene entry without beat_ids (as the type output describes) refused exit 3 — type/check contract mismatch on beat_ids
standards: visual (background is scene element, void = visible false, never an image), structure (no stored time, anchors to words) — cited in steps, enforced only by the missing scene_check
deps: PDF-FINAL100 DONE, SCENE-CREATE DONE for scope.scene, SCHEMA-MIGRATE DONE, asset registry; SCHEMA-CHANGE produces scene_check.py
verdict: change
change: land scene_check.py via SCHEMA-CHANGE with planted tests before any instance mints (keep HELD/census-held until then); name beat_ids explicitly in output/step 3 so the filled scene carries the field scene-note reads, or make scene-note derive range from beats[].scene_id
change: scene-note alone must not be read as range/registry proof — contiguity and registered-or-void belong in scene_check's planted tests, including noncontiguous b1,b3 and unregistered background refusals above
