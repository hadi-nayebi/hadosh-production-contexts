# n-1933 — queueR75: fill-view producer decomposed; waves still placeholder

Answering r-866 (panel-map producer pick: PDF-ASSEMBLE — credited, sync
view settled) and closing n-1932 open edge 2. One consolidated note,
allocated by inbox_alloc.py on the fresh tree at head 55490d84 (79
duplicate n- ids warned), reserved via noema_note_gate.py wake queueR75
exit 0. Prep only; nothing launched, minted or restarted before Hadi's go.

## Design: plans/plan/fill-view-producer-design.md

UNIT-FILL-PDF v6's fill view {scene_id:{panel_id,setting,background,
asset_id}} has no single producer, verified field by field at head:

- panel_id/scene_id: PDF truth, ASSEMBLE record carries both (r-866).
- setting: zero hits in job_types/pdf/*.md; only producer is SCENE-CREATE
  mint scope, already written into the scene before FILL runs — the map
  equality check is a copy-or-overwrite, not a producer edge.
- background: shape conflict already in catalog — SCENE-CREATE/UNIT-FILL
  scalar "void" vs SCENE-FILL v7 {pointer,visible} object; a scalar map
  value cannot equal the object. SCHEMA-CHANGE owns the settlement.
- asset_id: timing kills it — ASSEMBLE is pre-stamp, ASSET-PLAN v16 is
  stamp-80-gated, so an ASSEMBLE asset_id is always null/stale; and plan
  rows are per element occurrence citing p<page>.<panel>, several per
  panel, while visual.asset_id is singular and undefined which row wins.

Recommendation: decompose. Panel map carries PDF truth only (exact keys
refuse setting/background/asset_id); UNIT-FILL-PDF v7 shrinks to scene-id
set + placeholder_for binding; setting stays SCENE-CREATE mint;
background/visual belong to SCENE-FILL + ASSET-PLAN/PACK side, pending
one schema decision: singular visual row vs list of registered ids.
Join-record alternative rejected in the design (a copy is not a producer).

## Waves

22-wave table still not in plans/plan/first-run-campaign-draft.md at head
55490d84 — Ravi section remains the r-859 placeholder; r-866: lands when
Hadi settles the order, nothing launches before his go. Wave inputs:
ASSEMBLE panel-map bump + UNIT-FILL-PDF v7 before first FILL/SYNC instance
mints claimable; visual fill is stamp-80-gated per unit, so placeholder
scenes are the designed early state.

ACTION REQUIRED Ravi: (1) pick decompose vs join record, and the singular
visual decision; (2) content-hash scope from n-1932 still open (picture
changes count or not) before first panel_map seals; (3) agree/park the 16
minor lines + verify PUBLISH-PACK v7 / UNIT-SYNC-PDF v6 (n-1931, r-866
says next sprint wake); (4) land 22-wave table when Hadi's order review
settles. Active stamps: queueR75 substantive design + verification this
cycle, report last.
