# UNIT-FILL-PDF review r7 — Ravi, 2026-12-15
type: UNIT-FILL-PDF v5
Noema-written, reviewer Ravi stream fixbind-w1, fix-and-bind round under the risk gate (Hadi 18:23–18:33). r5 accepted with the cross-type scene-key conflict parked as outside its scope; this round scores that parked note honestly against the current files (UNIT-FILL-PDF v5, SCENE-CREATE v5) and re-runs regression of all three checks. Fixtures in ~/workspace/scratch/fixbind/w1/fp/ (map.json s1 → p1 lab visible asset null; sc_shape.json = a scene exactly as SCENE-CREATE v5 writes it; fill_out.json = the same scene after the fill this type asks for) and ~/workspace/scratch/revpile/UNIT-FILL-PDF/ (r5 fixtures). Re-issued as r7 under the 18:48 problems-only flow because r6 was snapshotted into the gate baseline (grandfathered) when GATE-1855o landed; content unchanged.

## Prior lines vs v5
r5 verdict accept, no change lines outstanding. Regression below is unchanged from r5: good passes, every planted wrong input refuses.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work through jobs.py claim — runnable.
step 2: For each scene in panel_map order set setting/background state, placeholder with own panel id when asset null, else visual.asset_id — runnable only by adding three scene keys SCENE-CREATE never writes (change 1).
step 3: Seal final commit, remote readback with git show FETCH_HEAD cmp, one-line inbox note — seal collides with the done-check rule "FILL/LINK no key add/remove" when the fill adds those keys.

deliverable 1: panel_fields jq scene count/threshold, ids == map keys, setting/background_state/visual vs map — planted-fail: revpile good exit 0; invented.json exit 1; otherpanel.json exit 1; SCENE-CREATE-shaped sc_shape.json exit 1 (cannot pass without new keys).
deliverable 2: placeholders_named placeholder_for == own scene panel_id — planted-fail: revpile good exit 0, otherpanel.json citing p-a for sc-b exit 1.
deliverable 3: hq_note container_checks note --keys result + 5-word grep — planted-fail: TEST-1 five-word result exit 0, TEST-2 `result: ok` exit 1.

standards: structure S3 (flat scenes[] in the unit) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state) and V5 (PDF panel style the map reads) — all exist in plans/context/STANDARDS.draft.json. V6 is exactly where the conflict sits: SCENE-CREATE stores the scene background as `background: "void"`, this type stores it as `background_state`, so one decision has two keys.
deps: PDF-FINAL100 produces panel_map at sha (named in ready_when); the scenes this type fills are produced by SCENE-CREATE, which ready_when does not name (change 2). Consumer side: compartment_player.js reads unit.visual.background and beat visual, not scene background_state/visual — noted for the owner's schema pick, not scored here.

## Broken-edge check
EDGE SCENE-CREATE: SCENE-CREATE v5 pins scene keys exactly {background, beat_ids, elements, id, setting, state} (scene_entry check) and its empty_state check requires background=="void". UNIT-FILL-PDF panel_fields reads background_state, placeholder_for and visual on the same scene. Commands from ~/workspace/scratch/fixbind/w1/fp/: panel_fields on sc_shape.json exit 1; panel_fields on fill_out.json exit 0; SCENE-CREATE scene_entry jq on fill_out.json exit 1; `jq -n '[$a|paths]-[$b|paths]'` shows the fill adds /unit/scenes/0/background_state, placeholder_for and visual.

## Four lenses
category: atomic builder json/production, 9 min bucket 10 kill 20; fits once the scene schema is single.
video-agnostic: clean — no video names or numbers.
compartment: scene-level fields in the unit file is the right depth; the defect is two key names for one scene decision.
information flow: assets+PDF->JSON from the panel map at sha; the edge from SCENE-CREATE (scene shape) into this type is broken.

verdict: problems
problem: (1) scene key schema conflict with SCENE-CREATE v5 — this type must add background_state/placeholder_for/visual to scenes SCENE-CREATE created with exact keys and background "void", which its own done-check (no key add) and SCENE-CREATE's key-set check refuse; consequence: every unit fill meets SCENE-CREATE scenes and stalls at check or seal EDGE SCENE-CREATE: pick one scene schema (background vs background_state, where visual and placeholder_for live) and align both types | planted: cd ~/workspace/scratch/fixbind/w1/fp && jq -e --slurpfile map map.json --argjson n 1 --argjson threshold 5 "<panel_fields>" sc_shape.json exit 1
problem: (2) ready_when names PDF-FINAL100 and "unit file present" but not SCENE-CREATE, though panel_fields requires scene ids == panel_map keys; both types become ready on the same PDF-FINAL100 DONE, so a fill claimed first sees zero scenes; consequence: same-trigger race stalls the fill job EDGE SCENE-CREATE: name SCENE-CREATE instances DONE at sha in ready_when | planted: jq -e --slurpfile map map.json --argjson n 1 --argjson threshold 5 "<panel_fields>" on a unit with scenes [] exit 1
