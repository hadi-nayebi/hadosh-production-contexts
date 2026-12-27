# U4-VIEWLAYER-AUDIT (Dec 26, 2026)

Read-only census of the view-layer pass/flag surface in
`unit4-build/dump/dump-v3.json`: `scene.view_layers` [name, use],
`scene.view_layer_collections` [path, exclude, collection.hide_render],
`scene.render_post` switches, per-object holdout/shadow_catcher/
cycles_vis, and every dump key against the claimed Blender pass-flag
vocabulary (bpy.types.ViewLayer use_pass_* set,
https://docs.blender.org/api/current/bpy.types.ViewLayer.html).
Compositor wiring and collection membership are the compositor and
collection audits; this judges layers, flags and absent fields.
Evidence: `audit.py`, `layers.csv` (43 rows), `known-bad.log`,
`run.log`, `rerun.log` (re-run diff-empty).

## Known-bad first

KNOWN-BAD PASS plants 37 bad 0, through classify()+judge() together:
duplicate layer name DUPLICATE-NAME; use int, string, NaN and None NONFINITE
(bool-as-int refused by type); blank/list name FAIL-NAME; use False
DISABLED; vlc exclude 1 and hide_render "no" NONFINITE, ghost path
UNKNOWN-COLLECTION, hide HIDDEN, duplicate path DUPLICATE-NAME;
post value 1 NONFINITE, use_layers UNKNOWN-FLAG; holdout string and int
NONFINITE, holdout+shadow_catcher FAIL-BOTH, cycles_vis camera 1
NONFINITE, cameras UNKNOWN-VIS, list cycles_vis NONFINITE; pass
spellings use_pass_zdepth, use_passes_z, Use_Pass_Z,
use_pass_cryptomatte, indirect UNKNOWN-PASS; unknown/list kind and
non-row UNKNOWN-KIND. Clean layer/vlc/post/objflag and use_pass_z,
indirect_only PASS.

## Census

u4 source 1419 judged 1419 named_unjudged 0 difference 0; layer 2
PASS 2, vlc 38 EXCLUDED 2 PASS 36, post 3 PASS 3, objflag 1376
PASS 1375 SHADOW-CATCHER 1. view_layers 2 use_true 2 use_false 0,
vlc_trees 2, render_post_recorded 1. synonym_keys 7 count_outside 3,
outside named: two Speed grid Passing light material names and the
ViewLayer tree key, none a pass flag. pass_keys_recorded 0 of
claimed_passes 30: no use_pass_* flag is recorded anywhere in the
dump. compositor_layer_refs 2 (ViewLayer, Under the prints),
undeclared none; trees_without_layer none, layers_without_tree none.
excluded_rows 2: Dissolve | linked surfaces excluded from ViewLayer,
Printed surfaces excluded from Under the prints (the layer-split the
collection audit found; the compositor audit found the second layer
weighted 0.0, so it is rendered and discarded).
shadow_catcher_objects 1 (Window wash, same as reference).
cycles_vis camera False 1 True 1375, glossy True 1376, shadow
False 452 True 924, transmission True 1376; diffuse and scatter
keys absent from every object record.

Reference locked Unit 3 source through the same judge: source 1634
judged 1634 difference 0; layer 3 DISABLED 1 PASS 2 (ViewLayer use
False, Paper profile and Solid hull use True), objflag 1631
PASS 1630 SHADOW-CATCHER 1, vlc_trees 0, render_post_recorded 0,
pass_keys_recorded 0, count_outside 0. Locked Unit 3 GEN spec:
compositor False, view_layers [ViewLayer] count 1: the GEN precedent
is one declared layer, compositor off.

## Absent fields (named, not judged)

The extractor records only [name, use] per layer and [path, exclude,
collection.hide_render] per layer-collection. Absent from the dump:
every use_pass_* flag, layer samples/denoise override, freestyle,
AOVs, layer-collection holdout and indirect_only and hide_viewport,
object indirect_only, cycles_vis diffuse/scatter. A source pass or
holdout/indirect state is invisible here; GEN must declare it and
the GEN check must read it from the built scene.

## Decisions for U4-GEN-INPUTS

1. GEN view layers declared explicitly: one layer declared (locked
   Unit 3 GEN precedent) or the two-layer split declared with its
   compositor weight; the weight 0.0 Under the prints layer is
   dropped or declared dead with its render cost, never carried
   silent. Every declared layer use True or declared DISABLED.
2. GEN pass flags declared per layer (combined only unless a pass
   is named with its consumer); GEN check re-proves zero
   UNKNOWN-PASS/DUPLICATE-NAME/NONFINITE/DISABLED-undeclared reading
   use_pass_* from the built scene, since the dump records none.
3. Layer-collection exclude/hide_render/holdout/indirect_only
   declared per collection per layer; excluded rows are exactly the
   declared split pair or none.
4. render_post switches declared (use_compositing, use_sequencer,
   use_single_layer) as bools; single-layer declared consistent
   with the layer count decision.
5. Object holdout/shadow_catcher/cycles_vis declared; Window wash
   shadow catcher carries declared, holdout zero unless named,
   cycles_vis diffuse/scatter declared instead of inherited.

## Named limits

Pass flags, layer-collection holdout/indirect_only/hide_viewport,
freestyle/AOV/layer samples and object indirect_only are absent
from the dump and judged on plants only. Reference dump has no
layer-collection tree and no render_post, so those rows are
unjudged in the reference. Object flags are a dump-frame snapshot;
animated flag changes are the channel audit's read.
