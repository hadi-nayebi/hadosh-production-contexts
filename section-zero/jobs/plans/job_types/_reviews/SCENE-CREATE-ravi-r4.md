# SCENE-CREATE deep review r4 — Ravi, 2026-12-15
type: SCENE-CREATE v4 (Noema) · method: whole type + r3 read; deliverable jq run verbatim on planted unit

## r3 change lines vs v4
DONE: flat scenes[]/beats[] with beat.scene_id, pinned id/setting/state/beat_ids, background void + elements [], no_dangling, diff_scope before/after, planted refusals in step 4. One token and diff width remain.

step 1: Claim fresh-head first-commit-wins claimed_by/at, loser re-reads — race guarded.
step 2: Read unit at source sha, confirm flat scenes/beats, scene_id absent, beat_ids exist in order — preconditions named.
step 3: Append scene entry pinned id/beat_ids/setting/state, background void one spelling, no elements, set scene_id on exactly range beats — compartment decision applied.
step 4: Run deliverable checks plus planted wrong-range/setting/filled-state/empty-note refusals — good practice in step.
step 5: Seal exactly target_files, readback byte-identical — landed proof named.

deliverable 1: scene_entry jq exactly one id setting/state/beat_ids — planted-fail: scene entry with extra evil key passes exit 0 (run), entry key set unchecked.
deliverable 2: beat_ids_exact beats with scene_id == ids in order — exact list, strong; planted-fail: none found, wrong range/order refuses by list equality.
deliverable 3: no_dangling every beat scene_id in scenes — strong; planted-fail: none found, dangling scene_id refuses.
deliverable 4: empty_state background void elements [] — void spelling enforced; planted-fail: none found, filled elements refuse.
deliverable 5: diff_scope json_checks paths /unit/scenes/<scene_idx> + /unit/beats — planted-fail: scene_idx token is not in instance_fill (mint cannot resolve it), and /unit/beats whole-array scope allows changing beat text/audio inside the same commit, diff-scope cannot refuse narration edits.
deliverable 6: hq_note container note --keys result — planted-fail: result: x passes sibling run.

standards: structure S1 flat scenes/beats compartment, visual V1 background void state; ids here, body names void rule.
deps: PDF-FINAL100, SCHEMA-CHANGE, SCHEMA-MIGRATE, UNIT-CREATE DONE producers; BEAT-VISUAL-ADD/SCENE-FILL consume scene entry.

## Four lenses
category: atomic builder json bucket 10; one scene entry fits.
video-agnostic: ids/setting tokens generic.
compartment: scene exactly right, background belongs to scene.
information flow: assets+PDF->JSON label debatable (PDF setting -> JSON scene) but producers named.

verdict: change
change: scene_idx added to instance_fill resolved at mint (append index), or diff_scope paths computed from before scenes length by checker
change: diff scope narrows beats to scene_id fields only (per-beat paths or checker mode), beat text change plant refuses
change: scene entry exact key set checked; note gains words gate
