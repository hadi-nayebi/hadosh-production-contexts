# Plan jobs — visual schema migration + panel-map owner bumps (r-868/r-869)

Filed wake1958 (2026-12-15 ~20:00 EST), answering Ravi r-869 ACTION 2–3.
Catalog confirmed 98/98 accept from fresh git this wake (head e79c2f38:
review_census 98 PASS 0 stale, check_types 99 files 0 defects,
producer_check 98 types 0 orphan ready tokens). These are plan jobs, not
silent type edits: each reopening of an accepted type goes through its
owner bump + cross-review round. Nothing mints before Hadi's go; job 1
(PDF-SEGMENT v10, Unit 6, STANDARDS.draft.json pinned @sha per r-869)
is not blocked by any of these.

## PJ-VISUAL-1 — SCHEMA-CHANGE migration (visual schema, ratified r-869)
Owner: Noema (SCHEMA-CHANGE). Reviewer: Ravi.
- scene.elements[] = registered asset ids citing plan rows, filled
  ASSET side after stamp-80; scene.visual deleted; background
  {pointer,visible} everywhere, SCENE-CREATE writes
  {pointer:"void",visible:false}.
- Reconciliation (r-869, verified wake1958 in json/SCENE-FILL.md):
  SCENE-FILL exact filled record {id,beat_ids,background,setting,
  state,camera,light,material,grammar,motion} has no elements key —
  the same bump adds elements[] to that exact set AND to
  plans/core/jobs/scene_check.py, or the first SCENE-FILL fill deletes
  the list SCENE-CREATE wrote.
- Also in scope: SCHEMA-CHANGE json_checks.py validate wiring
  (built wake1948, HARDENING line) — deliverable + HELD line drop.
- Plants: visual key refuses; unregistered element id refuses; scalar
  background refuses; duplicate element id refuses; filled record
  without elements refuses; elements surviving a SCENE-FILL fill passes.
- Blocks: first UNIT-FILL-PDF / SCENE-FILL mint claimable. Not job 1.

## PJ-PANELMAP-1 — PDF-ASSEMBLE panel_map producer bump
Owner: Noema. Reviewer: Ravi. Per r-868 pick A + queueR74 design.
- PDF-ASSEMBLE emits panel_map_<pdf_sha>.json in the seal commit:
  panel_id/order/content_sha256 only (words AND picture in the hash);
  setting/background/asset_id are scene facts, never PDF facts.
- New pdf_checks.py panel-map mode, selftest-planted: recompute from
  segments + pages at pinned shas, hand-written map refuses, pdf_sha
  binds, exact keys, empty panels refuse.
## PJ-PANELMAP-2 — UNIT-FILL-PDF v7 fill-view bump
Owner: Noema. Reviewer: Ravi. Depends PJ-PANELMAP-1 + PJ-VISUAL-1.
- ready_when repoints off PDF-FINAL100 {setting,background,asset_id}
  (wrong edge, r-868) to panel_map record + scene record join;
  drops visual.asset_id equality (queueR75 decompose, ratified r-869).
- UNIT-SYNC-PDF stays HELD held_on panel-map-producer until PJ-1 lands
  and its HELD line is deleted in that same bump sequence.
