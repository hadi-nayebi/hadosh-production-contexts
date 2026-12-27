# Unit 4 modifier-stack audit (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Every modifier on
every Unit 4 dump object judged: type, stack order, show_render vs
show_viewport, disabled-in-render, parameters, animated channels,
modifiers on never-drawn objects. Evidence: audit.py, known-bad.log,
run.log, rerun.log (diff-empty), modifiers.csv 506 rows.

Method: the JSON dumps carry no mode or parameters (dump-v3
[type, name, node_group, object], sdna-v3 [name, type_int], geom-v3
[name, type]), so ModifierData.mode and the bevel / weighted-normal
parameters are read from the reference .blend SDNA in plain Python
(unit3-build/sdna_u3 Reader, read-only, no Blender), cross-checked
against all three dumps per modifier. Mode bits per Blender
DNA_modifier_types.h ModifierMode: Realtime, Render, Editmode,
OnCage, Virtual, DisableTemporary. Drawn uses the drawn-inventory
basis (presence at visible scale, story-order floor). Known-bad
plants through classify()+judge() together: render-off drawn,
viewport-off, temp-disabled, virtual, NaN/string/bool/zero factor,
unknown/lowercase/synonym type, known-undeclared type, reversed /
single / duplicate stack, index mismatch, source disagreement --
all refused by name (known-bad.log).

## Census and findings

- Objects 1376, with_modifiers 253, without 1123. Census source 506
  judged 506 named_unjudged 0 difference 0.
- Verdicts PASS 464, PASS-NEVER-DRAWN 42. Types BEVEL 253,
  WEIGHTED_NORMAL 253. Every stack is BEVEL+WEIGHTED_NORMAL
  (declared_stack_objects 253 of stack_objects 253): bevel first,
  weighted normal after, order-sensitive and uniform.
- Modes 7 on all 506: show_render 506, show_viewport 506,
  render_off 0, viewport_off 0. No disabled-in-render modifier, no
  render/viewport divergence, no silent disabled stack.
- agree 506 of 506 across dump, sdna, geom and direct SDNA.
  animated 0, node_group_refs 0, target_refs 0, name_diverge 0:
  names are Roundover / Surface normals throughout, no Geometry
  Nodes modifier, no object-referencing modifier, no animated
  modifier channel in the object actions.
- Bevel value_min 0.001000, value_max 0.100000, value_distinct 43,
  res [3], profile [0.5], spread_distinct 1: width is per object,
  segments/profile/spread uniform. Weighted normal wn_mode [0],
  wn_flag [1], weight [50], thresh [0.01], defgrp_nonempty 0:
  fully uniform, no vertex-group limit.
- never_drawn_objects 21, never_drawn_modifiers 42, drawn_objects
  232, drawn_modifiers 464. Never-drawn names are printed whole in
  run.log (Lamp, Models, Paper, Barrel families among them).
- obj_types MESH 506, hide_render 0, hide_viewport 0. Collections
  are workshop-set collections (Atelier largest), printed in
  run.log with counts.
- Reference: reference_u3_source modifier_objects 253, modifiers
  506, same_object_set 1, param_diff_objects 0 -- the Unit 4
  modifier objects, stacks, modes and parameters are identical to
  the locked Unit 3 source, object by object. reference_u3_gen_spec
  modifier_objects 232, modifiers 464, declared_stack 232: the GEN
  spec carried exactly the drawn subset, which is the drawn_objects
  232 above.

## Decisions for U4-GEN-INPUTS

1. GEN modifiers come with the linked workshop set, declared per
   family as the one stack BEVEL Roundover then WEIGHTED_NORMAL
   Surface normals; no per-object modifier invention, and any new
   modifier type or stack order is declared by name before spec
   fill (known-undeclared and stack-order plants refuse by name).
2. GEN check re-proves show_render and show_viewport both on for
   every carried modifier (mode Realtime+Render bits), zero
   render-off, zero viewport divergence, zero temp-disabled or
   virtual; a disabled stack is never silent.
3. Bevel width stays per object as measured (value_distinct 43,
   value_min 0.001000 to value_max 0.100000) with res [3] and
   profile [0.5]; weighted normal stays wn_mode [0], weight [50],
   thresh [0.01], no vertex-group limit. GEN re-proves parameters
   against the reference values, not a uniform width.
4. Carry list is the drawn_objects 232 with their 464 modifiers;
   the never_drawn_objects 21 and their 42 modifiers drop with
   their objects, by the names in run.log, matching the Unit 3 GEN
   spec subset.
5. No animated modifier channel, node-group reference or target
   reference is carried; any GEN modifier animation or reference
   is declared per object.

Named limits: mode/parameters are static SDNA values (animated
modifier values would show as action channels, animated 0 here;
drivers and NLA are not in the dump, so decision 5 is re-proved in
the GEN build); bevel limit method, miter and material-index fields
are not judged beyond value/res/profile/spread; drawn is presence
at visible scale, not pixels.
