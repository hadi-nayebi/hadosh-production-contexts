# REV-U4-VIEWLAYER-AUDIT (Dec 26, 2026)

Verdict: **shortcut** — one must-fix. Evidence: `census.py`/`census.log`
beside this file, builder evidence `work/u4-viewlayer-audit/`.

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty,
  layers.csv byte-identical: duplicate layer DUPLICATE-NAME,
  use int/string/NaN/None NONFINITE (bool-as-int refused by type),
  blank/list name FAIL-NAME, use False DISABLED, vlc wrong-type
  NONFINITE, ghost UNKNOWN-COLLECTION, hide HIDDEN, duplicate path
  DUPLICATE-NAME, post UNKNOWN-FLAG, holdout+shadow FAIL-BOTH,
  cycles_vis UNKNOWN-VIS, pass spellings UNKNOWN-PASS, unknown/list
  kind UNKNOWN-KIND — all through classify()+judge().
- Census re-derived independently from the dumps: u4 layers 2
  (ViewLayer, Under the prints, both use True), vlc rows 38,
  excluded 2 (Dissolve | linked surfaces from ViewLayer, Printed
  surfaces from Under the prints), hidden 0, post 3 switches,
  objects 1376, total 1419; shadow_catcher 1 (Window wash),
  holdout 0; cycles_vis keys camera/glossy/shadow/transmission
  1376 each, diffuse/scatter absent. Reference Unit 3: layers 3
  (ViewLayer use False DISABLED, Paper profile and Solid hull
  True), vlc 0, post none, objects 1631, total 1634, shadow
  catcher Window wash. GEN spec compositor False, view_layers
  [ViewLayer]. Synonym census count_outside 3, the two Passing
  light material names and the ViewLayer tree key, none a pass.
- Extractor verified in source
  (`unit1-inventory/inv_method/dump_build.py` lines 130-141, 187):
  view_layers records [name, use] only, vlc [path, exclude,
  collection.hide_render], render_post the three switches,
  cycles_vis four of six visible_* keys — so pass flags absent
  from the dump is measured, not stubbed. pass_keys_recorded 0
  under builder and doc vocabularies alike.
- Decisions (1)-(5) verified in `U4-GEN-INPUTS` task text;
  depends_on includes the audit.
- Method research: Blender Python API ViewLayer page
  (https://docs.blender.org/api/current/bpy.types.ViewLayer.html,
  fetched Dec 26 2026) for the use_pass_* vocabulary; Google
  eng-practices review looking-for for judging tests by whether
  they would fail.

## MUST-FIX (c: feeds wrong data to spec fill / GEN check)

The claimed pass vocabulary is not the bpy.types.ViewLayer
use_pass_* set the README cites. Doc set is 29 flags; builder
PASSES is 30, missing use_pass_emit, use_pass_subsurface_color/
direct/indirect and use_pass_cryptomatte_accurate (reviewer
plants: each verdicts UNKNOWN-PASS, a real Blender flag refused
by name) and including use_pass_emission, use_pass_volume_direct/
indirect, use_pass_shadow_catcher (CyclesRenderLayerSettings),
use_pass_bloom and use_pass_roughness (Eevee; bloom removed in
4.2) — plants verdict PASS-RECORDED for names that are not
ViewLayer attributes. LAYER_FIELDS likewise mixes in
use_denoising/denoising_store_passes/use_simplify from the Cycles
settings struct. Live census is unchanged (pass_keys_recorded 0
either way), but `U4-GEN-INPUTS` carries claimed_passes 30 and
decision (2) has the GEN check re-prove zero UNKNOWN-PASS
reading use_pass_* from the built scene: reusing this set, a
declared emit/subsurface pass refuses by name and a declared
use_pass_emission passes the judge then raises AttributeError
when the builder sets it on the ViewLayer in the Blender
session. Redo scope: PASSES = the doc 29 (or a named three-struct
union with the struct named per flag, if Cycles/Eevee pass state
is meant to be judged too), plants for emit/subsurface/
cryptomatte_accurate PASS-RECORDED and emission UNKNOWN-PASS,
README and U4-GEN-INPUTS claimed count corrected. Birthplace:
vocabulary written from memory beside a citation never diffed
against it; lesson folded into worker_research same hour.

## Archive

2 rows, `archive_report.py --check` rc 0, lesson in
worker_research same hour:
1. Printed identity dimensions unjudged: padded layer name
   " ViewLayer" PASS, vlc row with layer key missing PASS,
   objflag cycles_vis missing PASS (live names exact, vlc layer
   present on 38/38, cycles_vis present 1376/1376; consumer
   declares layers/flags explicitly).
2. Unrecorded ViewLayer fields unnamed in the limit:
   material_override, world_override, lightgroups, active_aov/
   active_layer_collection, pass_alpha_threshold,
   pass_cryptomatte_depth, use_ao/use_motion_blur/use_sky/
   use_solid/use_strand/use_volumes absent from dump and from
   the absent list (consumer decision 1 declares layers
   explicitly, GEN built from spec carries none silently).

Named limits accepted on builder evidence (pass flags and lc
holdout/indirect_only/hide_viewport absent from dump, plants
only, decision 2/3 read built scene; reference has no vlc tree
or render_post; object flags a dump-frame snapshot).
