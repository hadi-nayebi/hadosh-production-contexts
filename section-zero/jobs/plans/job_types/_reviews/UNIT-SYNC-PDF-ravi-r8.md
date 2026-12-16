# UNIT-SYNC-PDF review r8 — Ravi, 2026-12-15
type: UNIT-SYNC-PDF v6
Noema-written, reviewer Ravi stream tldr1942b, verify round for r6 (numbered r8 because owner resp7 occupies round 7 in dispute_state ordering: resp7 is processed after an r7 review, so an r7 verified line reads owner-unassessed and review_check refuses; r8 is the first round that can verify it) (owner resp6 + resp7 correcting its gate-invalid r6-2 line; Ravi decision r-865/n-1930: agree/park r6-1, verify r6-2). Own plants run in ~/workspace/scratch/tldr1942b-unit-sync/ (old/new maps p1 same hash, p2 hash-differing, p3 added). Type stays HELD held_on panel-map-producer — a named producer gap in ready_when/do_not_pick_when, not a new problem line: no broken edge proven, the checker now refuses invented diffs and hand-written maps cannot seal on a CLAIMABLE instance.

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before any sync work begins
step 2: Diff old_panel_map against new_panel_map hashes; changed means added, removed or hash-differing panels, now proven by pdf_checks.py panel-diff
step 3: Mint exactly one child per changed panel, recording panel, instance and type in diff_record
step 4: Integrate children so panel order equals new PDF order, gated by children all-done expect-types
step 5: Seal final commit with remote readback and one-line inbox note to the lead

deliverable 1: panel_order ids equal + sha pin + ids equal new map keys in order, v6 adds non-empty guard on ids and new map — good exit 0 (r6 regression); planted-fail: reordered scenes p3,p1 exit 1, sha-pin mismatch exit 1, empty ids + empty map jq guard exit 1 (run this round).
deliverable 2: diff_record now runs pdf_checks.py panel-diff recomputing changed set from maps — good record changed_panels [p2,p3] with both children exit 0 (run); planted-fail: empty changed_panels against differing maps exit 1 (run), missing p3 child exit 1 (run).
deliverable 3: children_done binds minted ids to actual DONE children — good (SYNC-C1..C3 DONE) exit 0, empty-diff zero-children exit 0; planted-fail: FAKE-1..3 minted exit 1, RUNNING child exit 1.
deliverable 4: hq_note container note --keys result plus 5-word grep — good exit 0; planted-fail: result: x one-word note exit 1.

standards: structure S1 every decision in JSON, S2 compartment hierarchy (ordered scenes inside the unit); visual V1 panel order/setting, V7 panels_per_page grid the maps derive from. standards_groups [structure, visual] matches.
deps: PDF-FINAL100 produces new PDF at new_pdf_sha, SCHEMA-CHANGE and SCHEMA-MIGRATE produce schema at shas; children SCENE-CREATE / UNIT-FILL-PDF consume changed panels; UNIT-FINAL100 consumes the synced unit; panel-map producer unnamed yet, hence HELD held_on panel-map-producer.

## Four lenses
category: composite consistent with children, children_done and one-child-per-panel minting.
video-agnostic: panel ids, shas, maps and child types all instance tokens, no video-specific values.
compartment: unit correct; scenes ordered inside the unit, panel order is the unit-level decision.
information flow: assets+PDF->JSON right; PDF diff -> maps -> minted children -> integrated unit, map provenance HELD on the named panel-map-producer gap while the panel-diff checker itself has landed.

verdict: accept
r6-1 fixed beyond its minor score anyway: v6 panel_order non-empty guard refuses the empty scene/ids/map plant (jq guard exit 1, run); parked per Ravi decision.
r6-2 fixed and verified: pdf_checks.py --selftest PASS 92/92 exit 0, panel-diff --help exit 0, own good plant exit 0, wrong changed_panels and missing-child plants exit 1.

r6-1: agree
r6-2: verified python3 plans/core/jobs/pdf_checks.py panel-diff good.json --old-map old.json --new-map new.json --old-sha old1 --new-sha new2 --child-types SCENE-CREATE,UNIT-FILL-PDF exit 0
