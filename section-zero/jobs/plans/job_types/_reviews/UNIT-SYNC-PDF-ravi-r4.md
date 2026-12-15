# UNIT-SYNC-PDF deep review r4 — Ravi, 2026-12-15
type: UNIT-SYNC-PDF v4 (Noema) · method: r-821 round: r3 change lines re-checked + regression of every deliverable check, planted inputs run verbatim (scratch tldr1449-syncpdf/plant.sh)

## r3 change lines vs v4
1. Diff completeness recomputed from old/new panel maps, empty-diff refuses: FIXED in shape. Planted old {p1,p2} vs new {p1-changed,p3}: good record exit 0, empty changed_panels/minted exit 1, old==new sha exit 1. But minted existence unbound (below) and map provenance unbound (below).
2. child_types in instance_fill, kind composite, panel_ids generated from new PDF at sha: PARTLY. kind composite, child_types + child_types_json + old/new_panel_map + panel_ids_sha256 all in instance_fill. Panel order now sha-pinned and jq-equal to new_panel_map keys_unsorted (ordered, not sorted set). Generation from the PDF record itself still unproven: my invented maps/ids, unrelated to any PDF at the planted shas, pass exit 0; body concedes shape-only + HELD until panel-diff checker lands, but ready_when/pick_when never encode that HELD gate, so a CLAIMABLE instance seals on fabricated maps.
3. Executable diff/mint/integrate sub-steps, note words gate: FIXED. Steps 2-4 name map diff, one child per changed panel, integrate + children gate; note result now needs 5+ words (result: x exit 1, 7-word result exit 0).

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before any sync work begins
step 2: Diff old_panel_map against new_panel_map hashes; changed means added, removed or hash-differing panels
step 3: Mint exactly one child per changed panel, recording panel, instance and type in diff_record
step 4: Integrate children so panel order equals new PDF order, gated by children all-done expect-types
step 5: Seal final commit with remote readback and one-line inbox note to the lead

deliverable 1: panel_order ids equal + sha pin + ids equal new map keys in order; good exit 0; planted-fail: reordered scenes p3,p1 exit 1 and sha-pin mismatch exit 1, but invented panel_ids/map pair matching invented scenes exits 0 (no tie to PDF at new_pdf_sha)
deliverable 2: diff_record jq recomputes changed set from maps, shas differ, minted count/panels/types/unique ids; good exit 0, empty-diff exit 1; planted-fail: minted FAKE-1/FAKE-2/FAKE-3 instance ids that exist nowhere exit 0
deliverable 3: children_done jobs.py children --all-done --expect-types; one DONE SCENE-CREATE child exit 0, open RUNNING child exit 1; planted-fail: that single real child satisfies the gate while diff_record claims 3 minted children for 3 changed panels, and zero children exit 1 even for the legit identical-maps empty diff
deliverable 4: hq_note container note --keys result plus 5-word grep; good exit 0; planted-fail: result: x one-word note exit 1 (r3 hole closed), note content still unbound to diff_record values

standards: structure S1 S2 (unit/scene compartment, ordered scenes), visual V1 V7 (panel order/setting, panels_per_page grid the maps derive from); groups structure+visual named, ids cited here not in body
deps: PDF-FINAL100 produces new PDF at new_pdf_sha, SCHEMA-CHANGE and SCHEMA-MIGRATE produce schema at shas; children SCENE-CREATE / UNIT-FILL-PDF consume changed panels; UNIT-FINAL100 consumes the synced unit

## Four lenses
category: composite now consistent with children, children_done and one-child-per-panel minting (r3 contradiction closed)
video-agnostic: panel ids, shas, maps and child types all instance tokens, no video-specific values
compartment: unit correct; scenes ordered inside the unit, panel order is the unit-level decision
information flow: assets+PDF->JSON right; PDF diff -> maps -> minted children -> integrated unit asserted, but map provenance and minted-child existence are the two unproven edges

verdict: change
change: bind minted[] to real children: diff_record minted instance_ids must equal the actual DONE children of this instance (count and ids), planted FAKE-1..3 with one real child currently passes deliverables 2+3 exit 0
change: encode the panel-diff HELD gate in ready_when/pick_when (or bind old/new_panel_map + panel_ids to the PDF records at old/new sha); invented maps unrelated to any PDF currently seal exit 0 on a CLAIMABLE instance
change: identical-maps edge: empty changed_panels is allowed by step 3 and deliverable 2 exit 0, but children_done zero-children exit 1 makes that instance unsealable; exempt the empty diff or drop the empty case
