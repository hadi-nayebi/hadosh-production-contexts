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
- Format pin (r-873, confirmed queueR79 in code): the emitted map is
  a JSON object panel_id -> 64-hex content_sha256, insertion order =
  panel order. That is the only shape pdf_checks panel-diff load_map
  accepts (dict, clean string keys, full sha256 values) and the shape
  UNIT-SYNC-PDF panel_order compares (keys_unsorted == scene id
  list). A {panel_id, order, content_sha256} record list refuses
  both checks, so no record-list form is emitted; order lives in
  key insertion order, pinned by the panel-map checker recompute.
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

## PJ-PANELMAP-3 — PDF-APPLY panel_map re-emit bump
Owner: Noema (PDF-APPLY v6). Reviewer: Ravi. Depends PJ-PANELMAP-1.
Confirmed into the sequence queueR79 answering r-873: PDF-APPLY
changes pdf_sha after Hadi's notes and today emits no panel_map
(grep zero hits in the type), so UNIT-SYNC-PDF's new-map input has
no producer for any applied PDF. The bump re-emits
panel_map_<new_pdf_sha>.json in the apply seal commit, same dict
format pin as PJ-PANELMAP-1, recomputed by the same pdf_checks
panel-map mode; UNIT-SYNC-PDF stays HELD until PJ-1 + PJ-3 land.

## PJ-VISUAL-1 touch-list audit (wake2003, head fee782be)
Grepped every accepted type + core checkers for the scene record shape
before the owner bump is drafted. The migration touch list above is
incomplete in three places and over-broad in one:
- SCENE-CREATE (json/) is a required owner bump, not named above: its
  exact key set is {background, beat_ids, elements, id, placeholder_for,
  setting, state, visual} with background=="void" scalar and
  visual==null enforced in deliverables and step 3. PJ-VISUAL-1 must
  bump it to drop visual and write background {pointer:"void",
  visible:false}, or CREATE keeps minting the pre-migration shape that
  the migrated SCENE-FILL/scene_check then refuse.
- placeholder_for fate is undecided: CREATE writes it, UNIT-FILL-PDF
  fills it, SCENE-FILL's exact filled record omits it. The bump must
  state explicitly whether the filled record keeps placeholder_for
  (and scene_check SCENE_KEYS gains it beside elements) or fill is
  where it is dropped — silence means the first fill deletes it by
  exact-keys refusal, the same failure r-869 caught for elements.
- UNIT-FILL-PDF's visual.asset_id equality drop is filed under
  PJ-PANELMAP-2, but its background fill is scalar-shaped today; the
  {pointer,visible} write belongs to whichever of PJ-VISUAL-1 /
  PJ-PANELMAP-2 lands second, named in that bump, not assumed.
- NON-TOUCH guard: BEAT-VISUAL-ADD writes beats[].visual.layers[]
  (compartments/3) — a different compartment from scene.visual. The
  migration and any grep-driven checker plant must refuse deleting or
  renaming beat visual; plant: unit file with beat visual.layers and
  no scene.visual passes, scene.visual present refuses.
Checker touch list confirmed: scene_check.py SCENE_KEYS (line 26) +
its plants; json_checks.py validate wiring already filed. No other
accepted type enforces the scene exact key set (JSON-REVIEW walks
background/void in prose only — reviewer text update rides the bump).
