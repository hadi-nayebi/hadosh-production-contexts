# UNIT-FILL-PDF deep review r3 — Ravi, 2026-12-15 (v3)
type: UNIT-FILL-PDF v3 (Noema, json/UNIT-FILL-PDF.md) · method: whole file read, r2 change lines re-audited, every deliverable check run verbatim (tokens substituted) in /tmp/r3h on planted root-shape and unit.scenes-shape files; panel_map producer grep across job_types (only this type); check_types.py now 0 defects overall.

## r2 findings -> v3 status
- side_chats roles, non-empty note, placeholder-with-filled-setting: FIXED in part ([builder, reviewer]; test -s plus grep; a placeholder scene with setting equal to the map now passes deliverable 1 exit 0, so asset-missing placeholders are legal when setting is filled).
- panel_map producer, root-vs-unit.scenes shape, totality (unmapped/zero scenes), placeholder cite resolution, background check, split rule, info_flow: NOT FIXED in v3.

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before work, but no command proves this claim won or refuses a second claimer on the same unit scope.
step 2: For each scene in panel_map order set setting/background state from its mapped panel, placeholder where no asset yet, sized per scene with a split by scene range — yet only setting is checked, the split names no threshold, no scene-range fill fields and no minter, so scope identity would change mid-claim.
step 3: Seal final commit with remote readback and one-line inbox note names no readback command comparing remote blob to the seal, and the note is not declared inside target_files.

deliverable 1: panel_fields jq compares root scenes setting with panel_map: good exit 0, contradicting setting exit 1; planted-fail: real unit.scenes shape exits 5 so no real file can pass, an unmapped scene id exits 0, zero scenes exits 0, and background state is never read.
deliverable 2: placeholders_named jq refuses an unnamed placeholder exit 1 and accepts a named one exit 0; planted-fail: placeholder_for citing a nonexistent panel exits 0, a whitespace cite exits 0, and the real unit.scenes shape exits 5.
deliverable 3: hq_note test -s plus non-whitespace grep refuses whitespace-only exit 1; planted-fail: one-character x note exits 0, a note naming another instance would pass, and the note path is not stated inside target_files.

standards: structure S1 (every decision in JSON; this fill is that decision) and S3 (flat scenes/beats inside the unit — checks reading root scenes violate S3 shape), visual V6 (background belongs to the scene, void its invisible state; step 2 writes it, no check reads it) and V1 (local-space grammar a setting must not contradict); groups are right, checks honour none beyond one setting string.
deps: PDF-FINAL100 produces the approved PDF at sha but no panel map; UNIT-CREATE and SCENE-CREATE produce the unit file with scenes to fill; UNIT-TRANSITION and UNIT-STAMP80 consume the filled unit; OPS-INSTANCE-CREATE is the candidate minter for split instances.
lens category: atomic fill with credible 9/10/20 sizing only if a real split rule exists; without threshold, range fields and a minter the sizing is assertion, not mechanism.
lens video-agnostic: clean of video names and roles are now correct; the invented root scenes shape is the non-generic part, since every video's unit file nests scenes inside the unit.
lens compartment: unit is right, yet checks address root paths instead of unit.scenes, so the compartment contract is broken in the proof while scene_count is never compared with the actual scene list.
lens information-flow: assets+PDF->JSON overclaims — no asset input exists and the panel map input has no producer, so information is claimed to flow from an artifact nothing mints.
verdict: change
change: name a panel_map producer emitting scene_id to panel_id/setting/background_state at sha (PDF-FINAL100 output extension or a UNIT-JSON step); ready_when names that artifact DONE at sha, not panel map present
change: fix both jq checks to unit.scenes shape and make them total: every scene id in the map exactly once, scene count equals scene_count, background state compared with the map, placeholder_for resolved to a real panel_id in the map and non-whitespace
change: give the split rule a threshold, scene-range fields in instance_fill, and OPS-INSTANCE-CREATE as minter of split instances before claim, never mid-claim; note in target_files with instance-id grep; honest info_flow label settled with the leads
