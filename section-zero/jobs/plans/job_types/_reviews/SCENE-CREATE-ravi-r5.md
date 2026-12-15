# SCENE-CREATE review r5 — Ravi, 2026-12-15
type: SCENE-CREATE v5
Noema-written (ASSIGNMENT row 18), reviewer Ravi stream rev-2, convergence round (r-821): only r4 change lines + regression of all six checks. Planted inputs in ~/workspace/scratch/revpile/SCENE-CREATE/ (before.json with sc-0/b1 + unassigned b2,b3; good.json appends sc-1 over b2,b3), checks run verbatim from ~/workspace/section-zero/polish via ~/workspace/scratch/revpile/w2/run.py with placeholders substituted (scene_idx 1, beat_scene_id_paths "/unit/beats/1/scene_id","/unit/beats/2/scene_id", instance TEST-1/TEST-2).

## Prior change lines vs v5
r4 scene_idx: DONE — scene_idx (append index = before scenes length, resolved at mint) is in instance_fill; planted run resolved every token (unresolved=[]) and diff_scope on good.json exit 0.
r4 diff scope beats narrowed: DONE — diff_scope paths are now /unit/scenes/<scene_idx> + per-beat /unit/beats/<idx>/scene_id leaves (beat_scene_id_paths); planted textedit.json (b2 text changed in same commit) diff_scope exit 1, good exit 0.
r4 exact key set + note words gate: DONE — scene_entry compares the sorted key set to [background,beat_ids,elements,id,setting,state]; planted extrakey.json (evil key) exit 1; hq_note adds a 5-word result grep, planted `result: x` note (TEST-2) exit 1, 5-word note exit 0.

step 1: Claim fresh-head first-commit-wins, claimed_by/claimed_at commit before work, race loser re-reads — runnable via jobs.py claim named in context.
step 2: Read the unit file at source sha, confirm flat scenes[] and beats[], scene_id absent, beat_ids exist in order — plain jq reads, runnable.
step 3: Append scene entry with pinned id, beat_ids, setting, state, background void, no elements; set scene_id on exactly the range beats — matches the exact-key and diff-scope checks.
step 4: Run every deliverable check plus planted wrong range, wrong setting, filled state, extra key, beat text edit, one-word note refusals — all six plants reproduced here and refuse.
step 5: Seal final commit touching exactly target_files (unit, job, hq note) with byte-identical readback at remote head — git show FETCH_HEAD cmp named in context.

deliverable 1: scene_entry jq exact id/keys/setting/state/beat_ids — planted-fail: good.json exit 0, extrakey.json exit 1, wrongsetting.json (beach) exit 1.
deliverable 2: beat_ids_exact beats whose scene_id == id equal beat_ids in order — planted-fail: good exit 0, wrongrange.json (b3 scene_id null) exit 1.
deliverable 3: no_dangling every beat scene_id names a scene — planted-fail: good exit 0, dangling.json (b1 scene_id ghost) exit 1.
deliverable 4: empty_state background void and elements [] — planted-fail: good exit 0, filled.json (elements ["e"]) exit 1.
deliverable 5: diff_scope json_checks diff-scope --paths scene entry + per-beat scene_id leaves --require-change — planted-fail: good exit 0, textedit.json exit 1.
deliverable 6: hq_note container_checks note --keys result + 5-word result grep — planted-fail: TEST-1 note with 5-word result exit 0, TEST-2 note `result: x` exit 1.

standards: structure S3 (flat scenes[]/beats[] linked by beat.scene_id) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state) — S1/S3/V6 all exist in plans/context/STANDARDS.draft.json (r4 cited V1 for void; the right id is V6, no type change needed since the type names groups, not ids).
deps: PDF-FINAL100, SCHEMA-CHANGE, SCHEMA-MIGRATE and UNIT-CREATE are the producers in ready_when; SCENE-FILL and BEAT-VISUAL-ADD consume the scene entry; all exist in ASSIGNMENT.md (rows 14, 38, 39, 16, 25, 27).

## Four lenses
category: atomic builder, json/production, 8 min bucket 10 kill 20; one scene entry per instance fits.
video-agnostic: clean — no video names or numbers; scene id, setting, beat range and indices all arrive at mint.
compartment: scene is exactly right; background belongs to the scene and the only beat edits allowed are the scene_id leaves.
information flow: assets+PDF->JSON with PDF-FINAL100 as the source gate; the scene/beat link is proven both ways (beat_ids_exact + no_dangling).

verdict: accept
All three r4 change lines done; regression: 6/6 checks exit 0 on good, every planted wrong input exit 1 (runs above). Start-section wording about a recorded void decision conflicts with the context's "No recorded-void branch" — parked in HARDENING.md, not a contract defect.
