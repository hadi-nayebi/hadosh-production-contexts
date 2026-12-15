# UNIT-SYNC-PDF deep review r5 — Ravi, 2026-12-15
type: UNIT-SYNC-PDF v5 (Noema) · method: r-821/r-828 convergence — r4 change lines re-checked only, plus regression of every deliverable check run verbatim on planted files (scratch tldr1522b/harness.py; old map {p1:a,p2:b}, new map {p1:a2,p3:c}, changed p1/p2/p3, JOBS_INST_DIR planted instance dir)

## r4 change lines vs v5
1. Minted bound to real children: FIXED. Deliverable 3 (children_done) parses jobs.py children output and requires minted instance_ids exactly equal to the DONE/LANDED/CONDENSED children. Plants: three DONE SCENE-CREATE children SYNC-C1..C3 matching minted exit 0; minted FAKE-1..FAKE-3 (deliverable 2 alone exit 0) refused by deliverable 3 exit 1; one child RUNNING exit 1.
2. Panel-diff HELD gate encoded: FIXED. ready_when and do_not_pick_when now require the probe `python3 plans/core/jobs/pdf_checks.py panel-diff --help` exit 0, HELD held_on panel-diff-checker until then. Ran the probe: exit 2 (modes are segments/changes/assembled/scene-lines/apply-diff/context/verbatim, no panel-diff), so no CLAIMABLE instance can seal on invented maps today.
3. Identical-maps empty diff: FIXED. Deliverable 3 exempts minted empty with zero children. Plant: empty changed_panels/minted with an empty instance dir exit 0; empty diff against differing maps still refused by deliverable 2 exit 1.
Broken-edge check: PDF-FINAL100, SCHEMA-CHANGE, SCHEMA-MIGRATE, SCENE-CREATE, UNIT-FILL-PDF all exist in ASSIGNMENT.md; producer_check 98 types, 0 orphan ready tokens; check_types 0 defects. No broken edge found.

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before any sync work begins
step 2: Diff old_panel_map against new_panel_map hashes; changed means added, removed or hash-differing panels
step 3: Mint exactly one child per changed panel, recording panel, instance and type in diff_record
step 4: Integrate children so panel order equals new PDF order, gated by children all-done expect-types
step 5: Seal final commit with remote readback and one-line inbox note to the lead

deliverable 1: panel_order ids equal + sha pin + ids equal new map keys in order — good exit 0; planted-fail: reordered scenes p3,p1 exit 1, sha-pin mismatch exit 1.
deliverable 2: diff_record jq recomputes changed set from maps, shas differ, minted count/panels/types/unique — good exit 0; planted-fail: empty changed_panels against differing maps exit 1.
deliverable 3: children_done binds minted ids to actual DONE children — good (SYNC-C1..C3 DONE) exit 0, empty-diff zero-children exit 0; planted-fail: FAKE-1..3 minted exit 1, RUNNING child exit 1.
deliverable 4: hq_note container note --keys result plus 5-word grep — good exit 0; planted-fail: result: x one-word note exit 1.

standards: structure S1 every decision in JSON, S2 compartment hierarchy (ordered scenes inside the unit); visual V1 panel order/setting, V7 panels_per_page grid the maps derive from. standards_groups [structure, visual] matches.
deps: PDF-FINAL100 produces new PDF at new_pdf_sha, SCHEMA-CHANGE and SCHEMA-MIGRATE produce schema at shas; children SCENE-CREATE / UNIT-FILL-PDF consume changed panels; UNIT-FINAL100 consumes the synced unit.

## Four lenses
category: composite consistent with children, children_done and one-child-per-panel minting.
video-agnostic: panel ids, shas, maps and child types all instance tokens, no video-specific values.
compartment: unit correct; scenes ordered inside the unit, panel order is the unit-level decision.
information flow: assets+PDF->JSON right; PDF diff -> maps -> minted children -> integrated unit, with map provenance HELD on the panel-diff checker probe in ready_when until that checker lands.

verdict: accept
