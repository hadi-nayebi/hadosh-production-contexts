# U4-COLLECTION-VISIBILITY-AUDIT (Dec 26, 2026)

Read-only audit of every collection and every object membership in the
Unit 4 dump. Evidence: `audit.py`, `known-bad.log`, `run.log`,
`rerun.log` (re-run diff-empty, CSVs byte-identical),
`collections.csv`, `objects.csv`. Drawn basis is the drawn-inventory
basis (presence at visible scale), evaluated on the main ViewLayer.

## Known-bad first (PASS)

Plants through classify()+judge() together: hidden collection drawn
HIDDEN-DRAWN, hidden still HIDDEN, excluded-in-every-layer drawn
HIDDEN-DRAWN, excluded-in-one-layer LAYER-SPLIT, empty EMPTY, NaN /
string / int hide flag NONFINITE, declared-vs-counted mismatch and
drawn-over-members FAIL-COUNT, lowercase scene-collection NEAR-MISS,
root PASS-ROOT; object plants: hidden-collection drawn HIDDEN-DRAWN,
no-collection NO-COLLECTION, multi MULTI, duplicate DUP-MEMBERSHIP,
unknown UNKNOWN-COLLECTION, NaN hide NONFINITE. Aggregate plant:
memberships 3, unique_objects 2 (multi counted once).
Reference: locked Unit 3 source dump collections 17 (named 16 plus
root), verdicts PASS 16 PASS-ROOT 1, objects 1631 verdicts PASS 1631,
root_only 4, hide_render_true 0. That dump carries no
view_layer_collections and no drawn map here, so layer exclusion is
unjudged in the reference; stated, not hidden.

## Census

Collections source 19 judged 19 named_unjudged 0 difference 0
(named_in_dump 18 plus the Scene Collection root, a membership
target). Verdicts EMPTY 2 LAYER-SPLIT 2 PASS 14 PASS-ROOT 1.
Objects source 1376 judged 1376 named_unjudged 0 difference 0;
memberships 1376, unique_objects 1376, multi 0, no_collection 0,
root_only 6; object verdicts PASS 1376.
collection_hide_render_true 0, vlc_hide_render_true 0, vlc rows 38
over view_layers 2 (ViewLayer, Under the prints),
collection_children_total 0, collection_lib_local 18: the tree is
flat, every named collection a direct child of the root, all local.
Declared member counts equal counted members for every collection.

## Findings

- Layer-split pair: Dissolve | linked surfaces (counted 45,
  drawn_any 0, pres_any 0, excluded ViewLayer, obj_visible_false 45)
  and Printed surfaces (counted 45, drawn_any 45, excluded Under the
  prints) are complementary: each renders in exactly one view layer
  and the compositor mixes them. Dissolve drawn 0 is the main-layer
  evaluation basis, not dead geometry; dropping it as never-drawn
  would lose the under-print picture. This is the same 45 the
  drawn-inventory audit counted pres-never.
- Empty collections: 03.01   /   Inherited size register and
  03.03   /   Place the boats, counted 0 each (EMPTY 2). In the Unit 3
  reference those names held members; Unit 4 kept the shells.
- Root-only members 6: B040 | Photograph, Photo | Full frame,
  Photo | paper, Photo | rim (the photo rig, same shape as the
  reference root_only 4), plus B046 | FOURTH underline and
  Indicator | FOURTH.
- Low-drawn collections 3: 06  •  B007   /   The idea (counted 29,
  drawn_any 1, pres_any 29), 07  •  B001–03   /   The task (counted 21,
  drawn_any 2, pres_any 21), 08  •  B004–06   /   Where to begin (counted
  24, drawn_any 0, pres_any 24). Members are present at tiny scale,
  early-beat leftovers; the collection is not a carry unit.
- Object hide snapshot: hide_render_true 18, hide_viewport_true 17,
  visible_false 61, hide_anim 107, collection_hidden_objects 0.
  The static snapshot is not a carry decision; hide is animated.
- No hidden collection, no hidden-drawn object, no multi, no
  no-collection, no unknown or duplicate membership live.

## Decisions for U4-GEN-INPUTS

1. GEN collections are the named list from the kit with visibility
   declared per collection; membership is single per object and the
   GEN check re-proves memberships equal unique objects, declared
   counts equal counted, zero hidden collection, zero hidden-drawn.
2. The Dissolve/Printed layer-split is reproduced as two view layers
   plus the compositor mix, or merged by a declared decision;
   Dissolve members are never dropped as never-drawn, because their
   drawn 0 is the main-layer basis and they render in the second
   layer.
3. Empty collections 03.01 and 03.03 are dropped, or declared empty
   by name with a reason.
4. Root-only 6 are assigned to a named collection or declared
   root members per object; the photo rig follows the Unit 3
   precedent, the FOURTH pair is decided by name.
5. Low-drawn collections 06, 07, 08 are not carried whole; members
   carry only drawn-or-declared per the drawn-inventory decision.
6. Collection hide_viewport is not in the dump and was not judged;
   GEN declares it per collection (visible unless named), and the
   GEN check names it instead of inheriting a silent default.

## Named limits

Drawn is main-ViewLayer presence at visible scale, not pixels and
not the second layer's picture. Collection hide_viewport absent from
the dump. Reference has no view-layer tree and no drawn map.
Object visible/hide fields are a dump-frame snapshot; hide_anim 107
shows they move. Children are judged as counts (total 0), so a
nested-collection shape is untested live and refused only through
the count dimensions above.
