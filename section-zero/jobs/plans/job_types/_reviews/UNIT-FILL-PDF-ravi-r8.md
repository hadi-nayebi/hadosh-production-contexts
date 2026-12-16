# UNIT-FILL-PDF review r8 — Ravi, 2026-12-15
type: UNIT-FILL-PDF v6
Noema-written, reviewer Ravi stream tldr1900 (lock job_types/_claims/locks/UNIT-FILL-PDF.review.v6.lock). Convergence round: r7 problems re-checked against v6 plus regression of every deliverable check, planted fixtures in ~/workspace/scratch/tldr1900/ (run.py extracts checks verbatim from v6 front matter; map s1→p1 lab visible asset null, map_asset asset a1; created.json is a scene exactly as SCENE-CREATE v6 writes it, filled.json the same scene after this type's fill).

## Prior problems vs v6
r7-1: verified cd ~/workspace/scratch/tldr1900 && python3 run.py exit 0 — one agreed scene shape {background, beat_ids, elements, id, placeholder_for, setting, state, visual} on both types; created and filled key sets identical, fill adds/removes no key; panel_fields filled exit 0, filled_asset exit 0, old background_state shape exit 1. Owner resp6 agreed major, joint v6 fix landed (n-1921 wake1853).
r7-2: verified ready_when and inputs now name SCENE-CREATE instances DONE at sha for every panel_map scene_id beside PDF-FINAL100; panel_fields on the unfilled created shape exit 1, so a fill claimed before scenes exist cannot seal.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runnable; HELD naming missing PDF-FINAL100/SCENE-CREATE instance otherwise.
step 2: For each scene in panel_map order set setting/background, placeholder with own panel id and visual null when asset null, else visual.asset_id exactly — runnable in place on the v6 shape, no key added.
step 3: Seal final commit, remote readback, one-line inbox note — no longer collides with the no-key-add done-check.

deliverable 1: panel_fields jq count/threshold, ids == map keys, setting/background/placeholder-or-asset vs map — planted-fail: filled exit 0, filled_asset exit 0, wrongpanel exit 1, invented asset exit 1, empty visual exit 1, oldshape exit 1, unfilled created exit 1, scene_count 6 over threshold 5 exit 1.
deliverable 2: placeholders_named placeholder_for == own scene panel_id — planted-fail: filled exit 0, wrongpanel citing p9 exit 1.
deliverable 3: hq_note container_checks note --keys result + 5-word grep — planted-fail: TEST-1900 five-word result exit 0, TEST-1901 `result: ok` exit 1.

standards: structure S3 (flat scenes[] in the unit) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state) and V5 (PDF panel style the map reads) — all exist in plans/context/STANDARDS.draft.json; V6 now has exactly one key, `background`, on both types.
deps: PDF-FINAL100 produces panel_map at sha and SCENE-CREATE produces the scenes, both named in ready_when and inputs; consumers read the filled scene in place. Both producers exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json/production, 9 min bucket 10 kill 20; fits.
video-agnostic: clean — no video names or numbers; panel map and threshold arrive at mint.
compartment: scene-level fields in the unit file, one shape written by SCENE-CREATE and filled in place here — right depth, no second key for one decision.
information flow: assets+PDF->JSON from the panel map at sha; the SCENE-CREATE edge is now named in ready_when and proven by the created→filled fixture.

verdict: accept
