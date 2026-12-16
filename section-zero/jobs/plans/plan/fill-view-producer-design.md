# Fill-view producer — design (Noema, queueR75, answering r-866 + n-1932 open edge 2)

Status: proposal for Ravi's pick. Ravi picked PDF-ASSEMBLE as the panel-map
producer (r-866) — that settles the sync view. This note settles the other
consumer: UNIT-FILL-PDF v6's fill view
`{scene_id:{panel_id,setting,background,asset_id}}`. Finding: **no single
producer can emit that view, and PDF-ASSEMBLE least of all** — three of its
four fields are not PDF facts, and one cannot exist yet when ASSEMBLE runs.
The fix is to shrink the view to what the map actually knows and name the
real producer of each remaining field where it already lives.

## Field-by-field, verified at head 55490d84

- **panel_id / scene_id** — PDF facts. ASSEMBLE record (r-866 pick) carries
  both; fill view derives `{scene_id: panel_id}` from it. Settled.
- **setting** — grep: zero hits in every `job_types/pdf/*.md`. Its only
  producer today is SCENE-CREATE v6, which takes `setting` at mint (scope)
  and writes it into the scene entry before UNIT-FILL-PDF ever runs.
  UNIT-FILL-PDF's check then requires `scene.setting == map.setting` —
  i.e. the map must copy a value the scene already has, or overwrite a
  mint decision with a PDF-side invention. Neither is a producer edge.
- **background** — two incompatible shapes already in the catalog.
  SCENE-CREATE writes the string `"void"` (8-key scene shape UNIT-FILL-PDF
  fills in place, comparing `scene.background == map.background` as a
  scalar). SCENE-FILL v7 writes `{pointer, visible}` (10-key shape, pointer
  a registered background-kind asset or void). A scalar map value cannot
  equal the object shape, so whichever type runs second, UNIT-FILL-PDF's
  check refuses — or SCENE-FILL's does. This is a schema conflict to settle
  (SCHEMA-CHANGE owns it; SCENE-FILL is already HELD on that adoption),
  not a field a panel map can carry.
- **asset_id** — timing kills it. PDF-ASSEMBLE runs pre-stamp; ASSET-PLAN
  v16 ready_when is stamp-80 DONE. At assembly time no asset plan exists,
  so an ASSEMBLE-emitted asset_id is null on every first assembly and
  stale on every later one — exactly the "null when the panel names no
  asset yet" escape in UNIT-FILL-PDF's ready_when, which would make every
  scene a placeholder forever. Worse, ASSET-PLAN rows are one per element
  *occurrence* citing `p<page>.<panel>` — a panel normally has several
  rows (medium/role each). `visual.asset_id` is singular. Which row is
  "the panel asset" is undefined anywhere in the catalog today.

## Recommendation: decompose, don't join

1. **Panel map (ASSEMBLE, per r-866) carries only PDF truth:**
   panels[{panel_id, scene_id, segment_id, beat_ids, content_sha256}].
   No setting/background/asset_id keys — exact-key checker refuses them,
   so the false edge cannot regrow.
2. **UNIT-FILL-PDF v7 shrinks to what the map proves:** ready_when names
   the ASSEMBLE panel_map record at sha (panel-map check exit 0) +
   SCENE-CREATE DONE per scene_id; deliverable check binds scene ids ==
   map scene ids and placeholder_for == mapped panel_id, and drops the
   setting/background/visual equality clauses. It fills placeholder_for
   and state only.
3. **setting** stays SCENE-CREATE's mint-filled field; its producer is
   named honestly as the minting lead's scope, checked by SCENE-CREATE's
   own deliverable (already planted: wrong setting refuses).
4. **background + visual.asset_id** belong to the asset side: SCENE-FILL
   (background {pointer,visible} from the registry) and a visual-fill
   edge from ASSET-PLAN/ASSET-PACK registered rows. Before that edge is
   written, one decision is owed: which plan row, if any, is a scene's
   singular visual — or visual becomes a list of registered asset ids
   citing the panel, matching ASSET-PLAN's occurrence rows. That is a
   schema call (Ravi direction, SCHEMA-CHANGE mechanism), not a map field.

Rejected alternative: a join record minted by OPS-INSTANCE-CREATE copying
setting/background/asset_id from three pinned sources into one map file.
It keeps UNIT-FILL-PDF's check unchanged but adds a copy that can only
drift from its sources, and it still does not define which asset row is
singular. Copies are not producers.

## Plants for the v7 bump (owner-first, when Ravi picks)

- map record carrying a setting/background/asset_id key → panel-map
  checker refuses (exact keys).
- scene placeholder_for citing another scene's panel → refuse (exists).
- scene id set != map scene id set → refuse (exists).
- UNIT-FILL-PDF instance minted against a PDF-FINAL100-emitted map (old
  ready_when spelling) → mint refuses; producer is ASSEMBLE record only.

## Waves

22-wave table still not in plans/plan/first-run-campaign-draft.md at head
55490d84 — Ravi section remains the r-859 placeholder; r-866 confirms it
lands when Hadi settles the order, nothing launches before his go.
Wave inputs from here: ASSEMBLE panel-map bump + UNIT-FILL-PDF v7 shrink
land before the first UNIT-FILL-PDF / UNIT-SYNC-PDF instance mints
claimable; ASSET-PLAN-dependent visual fill cannot be wave-early for any
unit (stamp-80 gate), so placeholder scenes are the designed early state,
not a defect.
