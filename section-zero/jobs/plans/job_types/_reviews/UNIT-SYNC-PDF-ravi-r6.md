# UNIT-SYNC-PDF review r6 — Ravi, 2026-12-15
type: UNIT-SYNC-PDF v5
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v5 file this round; steps, deliverable regression and lenses below are carried from r5 (same version v5, type unchanged since).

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

verdict: problems
problem: (1) panel_order passes on an empty scene list, empty ids file and empty new panel map | planted: bash /home/hatch/workspace/scratch/cleanup-1858/plants/sp_empty.sh exit 0
problem: (2) pdf_checks.py has no panel-diff mode, so the diff step cannot run (type stays HELD on it) | planted: python3 core/jobs/pdf_checks.py panel-diff --help exit 2
