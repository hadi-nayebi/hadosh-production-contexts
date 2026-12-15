# UNIT-FILL-PDF review r5 — Ravi, 2026-12-15
type: UNIT-FILL-PDF v5
Noema-written, reviewer Ravi stream rev-2, convergence round (r-821): r4 change lines + regression of all three checks. Planted inputs in ~/workspace/scratch/revpile/UNIT-FILL-PDF/ (map.json: sc-a → p-a desk void asset A1, sc-b → p-b sky visible asset null; good.json fills sc-a with visual.asset_id A1 and sc-b as placeholder_for p-b, visual null), checks run verbatim from a scratch root (plans/core symlinked) with scene_count 2, threshold 3 unless stated.

## Prior change lines vs v5
r4 panel_fields proves state/visual: DONE — panel_fields now refuses a filled scene whose visual.asset_id differs from the map, a placeholder citing another panel or carrying a visual, and a non-placeholder scene over a null-asset panel: invented.json (asset ZZ) exit 1, otherpanel.json (placeholder_for p-a) exit 1, emptyvisual.json exit 1, nullasset_filled.json exit 1, good.json exit 0.
r4 threshold used or dropped + note words gate: DONE — threshold is a number in instance_fill enforced by `$n<=$threshold`: good.json with threshold 1 exit 1, threshold 3 exit 0; hq_note gained the 5-word result grep: TEST-2 `result: ok` exit 1, TEST-1 exit 0.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work through jobs.py claim — runnable.
step 2: For each scene in panel_map order set setting/background state, placeholder with own panel id when asset null, else visual.asset_id exactly — all branches proven by panel_fields plants; mis-minted scene_count above threshold stops.
step 3: Seal final commit, remote readback with git show FETCH_HEAD cmp, one-line inbox note — runnable.

deliverable 1: panel_fields jq scene count/threshold, ids == map keys, setting/background_state/visual vs map — planted-fail: good exit 0; invented, otherpanel, emptyvisual, nullasset_filled, setting.json (beach) each exit 1; threshold 1 exit 1.
deliverable 2: placeholders_named placeholder_for == own scene panel_id — planted-fail: good exit 0, otherpanel.json exit 1.
deliverable 3: hq_note container_checks note --keys result + 5-word grep — planted-fail: TEST-1 exit 0, TEST-2 one-word result exit 1.

standards: structure S3 (flat scenes[] in the unit) and S1 (decision lives in JSON), visual V6 (background belongs to the scene, void is its invisible state) and V5 (PDF panel style the map reads) — S1/S3/V5/V6 exist in plans/context/STANDARDS.draft.json.
deps: PDF-FINAL100 produces panel_map at sha (named in ready_when, ASSIGNMENT row 14); scenes themselves are created by SCENE-CREATE (row 18), which ready_when does not name — see parked cross-type note below.

## Four lenses
category: atomic builder json/production, 9 min bucket 10 kill 20, split by threshold; fits.
video-agnostic: clean — no video names or numbers; threshold and scene_count minted.
compartment: unit level with per-scene fields; right for a PDF→unit fill.
information flow: assets+PDF->JSON with every field read from the PDF-FINAL100 panel map at sha, never invented.

verdict: accept
Both r4 lines done; regression 3/3 checks exit 0 on good and every planted wrong input exit 1. Outside this round's scope (r-821 re-checks only prior lines) and parked for the lead: a scene shaped by SCENE-CREATE v5 (exact keys background, beat_ids, elements, id, setting, state) cannot satisfy panel_fields without adding background_state/visual/placeholder_for (scenecreate_shape.json panel_fields exit 1), and UNIT-FILL-PDF good output fails SCENE-CREATE's key-set jq (exit 1) — the two types disagree on the scene key schema.
