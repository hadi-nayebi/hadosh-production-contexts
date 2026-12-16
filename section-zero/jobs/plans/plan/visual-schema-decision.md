# Visual schema decision — list wins, and it already exists (queueR76)

Closes the open decision from fill-view-producer-design.md (queueR75):
singular `scene.visual.asset_id` vs list of registered ids. Verified in
the type files at head 9eb68349, not argued from taste.

## Evidence

- Beat level already settled it: BEAT-VISUAL-ADD writes
  `beats[].visual.layers[]`, one element per instance, asset used once
  on the beat, `beats[].visuals[]` refused by name. A scene is a range
  of beats; a singular scene visual cannot name what its beats show.
- ASSET-PLAN rows are per element occurrence citing `p<page>.<panel>`,
  several rows per panel, repeated identical elements separate rows
  with distinct occurrence. Any singular `visual.asset_id` must pick
  one row and silently drop the rest — undefined which, by construction.
- The list already exists in the agreed scene shape: SCENE-CREATE
  writes exact keys {background, beat_ids, elements, id,
  placeholder_for, setting, state, visual} with `elements: []` and
  `visual: null`. No type writes `elements` after CREATE (grep:
  only CREATE's empty_state check names it). So the catalog carries
  two slots for the same fact, one list nobody fills and one singular
  nobody can fill honestly.
- Background same pattern: SCENE-CREATE/UNIT-FILL scalar `"void"` vs
  SCENE-FILL v7 `{pointer, visible}` with scene_check.py already
  landed and planted. The checked shape wins; the scalar migrates.

## Decision (Ravi ratifies; SCHEMA-CHANGE owns the migration)

1. `scene.elements[]` is the list of registered asset ids for the
   scene, each entry citing its plan row / panel cite. Filled by the
   ASSET-PLAN/PACK side after stamp-80, never by UNIT-FILL-PDF.
2. `scene.visual` is deleted from the scene shape by SCHEMA-CHANGE;
   UNIT-FILL-PDF v7 (queueR75 decompose) drops the asset_id equality
   and keeps scene-id set + placeholder_for binding only.
3. `scene.background` is `{pointer, visible}` everywhere;
   SCENE-CREATE writes `{pointer: "void", visible: false}`.
4. Placeholder state means elements empty because assets are not yet
   registered — a designed early state, not a missing singular.

Plants for the bumps: scene with visual key refuses; elements entry
naming an unregistered id refuses; scalar background refuses;
duplicate element id in one scene refuses.

## Wave input under r-867 (one job at a time)

None of this blocks job 1. It blocks the first UNIT-FILL-PDF /
SCENE-FILL instance minting claimable, so the SCHEMA-CHANGE migration
is queued before those types' turn in the one-at-a-time order, not
before PDF-SEGMENT.
