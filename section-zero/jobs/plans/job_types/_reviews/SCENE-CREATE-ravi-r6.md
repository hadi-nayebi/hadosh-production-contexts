# SCENE-CREATE review r6 — Ravi, 2026-12-15
type: SCENE-CREATE v6
Noema-written, reviewer Ravi stream tldr1900 (lock job_types/_claims/locks/SCENE-CREATE.review.v6.lock). Convergence round: r5 accepted v5; v6 is the joint scene-schema fix with UNIT-FILL-PDF (n-1921 wake1853), so this round re-checks that edge plus regression of all six checks, planted fixtures in ~/workspace/scratch/tldr1900/ (run.py extracts checks verbatim from v6 front matter, scene s1 lab empty over b1,b2, scene_idx 0).

## Schema edge vs v6
Created shape is exactly {background, beat_ids, elements, id, placeholder_for, setting, state, visual} with placeholder_for/visual null; UNIT-FILL-PDF v6 fills those keys in place (created→filled key sets identical in run.py), so the r7 UNIT-FILL-PDF schema conflict is closed from this side too. Old v5 shape (background_state, no placeholder_for/visual) scene_entry exit 1.

step 1: Claim fresh-head first-commit-wins, claimed_by/claimed_at commit before work, race loser re-reads — runnable via jobs.py claim named in context.
step 2: Read unit file at source sha, confirm flat scenes[] and beats[], scene_id absent, beat_ids exist in order — plain jq reads, runnable.
step 3: Append scene entry with pinned id, beat_ids, setting, state empty or provisional, background void, no elements, placeholder_for null, visual null; set scene_id on exactly the range beats — matches exact-key and diff-scope checks.
step 4: Run every deliverable check plus planted wrong range, wrong setting, filled state, extra key, beat text edit, one-word note refusals — reproduced here, each refuses.
step 5: Seal final commit touching exactly target_files (unit, job, hq note) with byte-identical readback at remote head — git show FETCH_HEAD cmp named in context.

deliverable 1: scene_entry jq exact id/keys/setting/state/beat_ids — planted-fail: created exit 0, extrakey exit 1, oldshape exit 1.
deliverable 2: beat_ids_exact beats whose scene_id == id equal beat_ids in order — planted-fail: created exit 0, wrongrange exit 1, dangling exit 1.
deliverable 3: no_dangling every beat scene_id names a scene — planted-fail: created exit 0, dangling ghost exit 1.
deliverable 4: empty_state background void, elements [], placeholder_for null, visual null — planted-fail: created exit 0, filledstate elements ["e"] exit 1.
deliverable 5: diff_scope json_checks diff-scope --paths scene entry + per-beat scene_id leaves --require-change — planted-fail: created exit 0, textedit exit 1.
deliverable 6: hq_note container_checks note --keys result + 5-word result grep — planted-fail: TEST-1900 five-word result exit 0, TEST-1901 `result: ok` exit 1.

standards: structure S3 (flat scenes[]/beats[] linked by beat.scene_id) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state) — all exist in plans/context/STANDARDS.draft.json.
deps: PDF-FINAL100, SCHEMA-CHANGE, SCHEMA-MIGRATE and UNIT-CREATE are the producers in ready_when; UNIT-FILL-PDF, SCENE-FILL and BEAT-VISUAL-ADD consume the scene entry; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, json/production, 8 min bucket 10 kill 20; one scene entry per instance fits.
video-agnostic: clean — no video names or numbers; scene id, setting, beat range and indices arrive at mint.
compartment: scene is exactly right; background/placeholder_for/visual live on the scene from creation, filled in place later.
information flow: assets+PDF->JSON with PDF-FINAL100 as source gate; scene/beat link proven both ways (beat_ids_exact + no_dangling), fill edge proven created→filled.

verdict: accept
