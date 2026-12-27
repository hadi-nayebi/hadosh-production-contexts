# U4-VIEWLAYER-AUDIT-2 (Dec 26, 2026)

Redo of U4-VIEWLAYER-AUDIT after REV-U4-VIEWLAYER-AUDIT shortcut,
one must-fix: the claimed pass vocabulary was written from memory
beside a citation never diffed against it. Read-only census, same
rows and judge shape as the first audit; only the vocabulary, three
identity checks and the absent-field list changed. Evidence:
`audit.py`, `layers.csv` (43 rows, byte-identical to the first
audit), `known-bad.log`, `run.log`, `rerun.log` (re-run diff-empty).

## Vocabulary, diffed against the doc

PASSES is now the bpy.types.ViewLayer use_pass_* set exactly,
claimed_passes 29, from
https://docs.blender.org/api/current/bpy.types.ViewLayer.html
(fetched Dec 26 2026): ambient_occlusion, combined,
cryptomatte_accurate, cryptomatte_asset, cryptomatte_material,
cryptomatte_object, diffuse_color, diffuse_direct,
diffuse_indirect, emit, environment, glossy_color, glossy_direct,
glossy_indirect, material_index, mist, normal, object_index,
position, shadow, subsurface_color, subsurface_direct,
subsurface_indirect, transmission_color, transmission_direct,
transmission_indirect, uv, vector, z (each prefixed use_pass_).
Added vs the first set: use_pass_emit, use_pass_subsurface_color,
use_pass_subsurface_direct, use_pass_subsurface_indirect,
use_pass_cryptomatte_accurate. Removed from the ViewLayer set:
use_pass_emission (no such attribute; the flag is use_pass_emit),
use_pass_volume_direct, use_pass_volume_indirect,
use_pass_shadow_catcher (CyclesRenderLayerSettings, judged
PASS-CYCLES under their own struct, claimed_cycles_passes 3),
use_pass_bloom (Eevee, removed in Blender 4.2, refused by name),
use_pass_roughness (Eevee struct, refused by name; GEN is Cycles
film-wide). LAYER_FIELDS is the doc ViewLayer field set;
use_denoising and denoising_store_passes judge PASS-FIELD-CYCLES,
use_simplify refuses UNKNOWN-PASS (scene render settings).

## Known-bad first

KNOWN-BAD PASS plants 56 bad 0, through classify()+judge()
together. New plants: use_pass_emit, use_pass_subsurface_color,
use_pass_subsurface_direct, use_pass_subsurface_indirect and
use_pass_cryptomatte_accurate PASS-RECORDED; use_pass_emission,
use_pass_bloom, use_pass_roughness and use_simplify UNKNOWN-PASS;
use_pass_volume_direct, use_pass_volume_indirect and
use_pass_shadow_catcher PASS-CYCLES; use_denoising and
denoising_store_passes PASS-FIELD-CYCLES; material_override and
pass_alpha_threshold PASS-FIELD. Archive identity holes from the
review closed too: padded layer name FAIL-NAME, vlc row with layer
key missing NONFINITE, objflag cycles_vis missing NONFINITE (live
names exact, vlc layer present on every row, cycles_vis present on
every object). The first audit's plants all still pass.

## Census

Unchanged from the first audit, re-derived: u4 source 1419 judged
1419 named_unjudged 0 difference 0; layer 2 PASS 2, vlc 38
EXCLUDED 2 PASS 36, post 3 PASS 3, objflag 1376 PASS 1375
SHADOW-CATCHER 1. view_layers 2 use_true 2 use_false 0, vlc_trees
2, render_post_recorded 1. synonym_keys 7 count_outside 3, outside
named: two Speed grid Passing light material names and the
ViewLayer tree key, none a pass flag. pass_keys_recorded 0 of
claimed_passes 29; cycles_pass_keys_recorded 0 of
claimed_cycles_passes 3; absent_names_recorded 0: no pass flag of
any struct is recorded anywhere in the dump.
compositor_layer_refs 2 (ViewLayer, Under the prints), undeclared
none. excluded_rows 2: Dissolve | linked surfaces excluded from
ViewLayer, Printed surfaces excluded from Under the prints (the
layer-split; the second layer compositor weight 0.0, rendered and
discarded). shadow_catcher_objects 1 (Window wash, same as
reference). cycles_vis camera False 1 True 1375, glossy True
1376, shadow False 452 True 924, transmission True 1376; diffuse
and scatter keys absent from every object record.

Reference locked Unit 3 source through the same judge: source
1634 judged 1634 difference 0; layer 3 DISABLED 1 PASS 2
(ViewLayer use False, Paper profile and Solid hull use True),
objflag 1631 PASS 1630 SHADOW-CATCHER 1, vlc_trees 0,
render_post_recorded 0, pass_keys_recorded 0, count_outside 0.
Locked Unit 3 GEN spec: compositor False, view_layers [ViewLayer]
count 1: the GEN precedent is one declared layer, compositor off.

## Absent fields (named, not judged)

The extractor records only [name, use] per layer and [path,
exclude, collection.hide_render] per layer-collection. Absent
from the dump, every unrecorded ViewLayer field named: every
use_pass_* flag, active_aov, active_aov_index,
active_layer_collection, active_lightgroup,
active_lightgroup_index, aovs, cycles settings (denoise override,
volume and shadow-catcher passes), eevee settings,
freestyle_settings and use_freestyle, has_export_collections,
layer_collection tree beyond exclude/hide_render, lightgroups,
material_override, world_override, objects, pass_alpha_threshold,
pass_cryptomatte_depth, samples, use_ao, use_motion_blur, use_sky,
use_solid, use_strand, use_volumes; layer-collection holdout,
indirect_only and hide_viewport; object indirect_only; cycles_vis
diffuse/scatter. A source pass or override state is invisible
here; GEN must declare it and the GEN check must read it from the
built scene.

## Decisions for U4-GEN-INPUTS

Decisions (1)-(5) from the first audit stand; decision (2)
corrected: GEN pass flags declared per layer from the doc
ViewLayer set of 29 (combined only unless a pass is named with
its consumer); Cycles volume/shadow-catcher passes and denoise
override declared under view_layer.cycles, never set on the
ViewLayer; GEN check re-proves zero
UNKNOWN-PASS/DUPLICATE-NAME/NONFINITE/DISABLED-undeclared reading
use_pass_* from the built scene, since the dump records none. A
declared use_pass_emission refuses by name (the flag is
use_pass_emit).

## Named limits

Pass flags, overrides, layer-collection holdout/indirect_only/
hide_viewport, freestyle/AOV/layer samples and object
indirect_only are absent from the dump and judged on plants only.
Reference dump has no layer-collection tree and no render_post,
so those rows are unjudged in the reference. Object flags are a
dump-frame snapshot; animated flag changes are the channel
audit's read. The doc page fetched is the current API page; the
29-flag set matches the reviewer's doc diff for Blender 4.3.2.
