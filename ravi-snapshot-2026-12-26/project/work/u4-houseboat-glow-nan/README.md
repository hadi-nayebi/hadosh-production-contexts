# U4-HOUSEBOAT-GLOW-NAN — cause, fix (copy), viewer impact

## Census
From PROJ `python3 work/u4-houseboat-glow-nan/census.py` (log: census.log):
dump-gen-c02 gen has 566 look channels; exactly 6 are NaN, all 678 frames:
`Map | houseboat | line | glow C6` Body and Bounce, components 0, 1, 2.
No other look channel is NaN or inf; no partial-NaN channel in GEN.
Same 6 channels NaN all 710 frames in dump-gen-c01 gen. v3 side: 0 look NaN.
Spec look.json: 553 params, 553 unique props, 0 non-finite key values;
dump look names = spec props plus 13 sz_fade obj-prop channels, none missing.

## Root cause (not evaluation, not library exposure)
`unit4-build/spec/arrows.json` houseboat material is the plain
`Map | houseboat | line` for shaft and head, while cutter is
`Map | cutter | line | glow C6`. In v3 (`unit4-build/dump/dump-v3.json`
objects) `Shaft | houseboat` and the arrowhead under `Head | houseboat`
both use `Map | houseboat | line | glow C6` (users 2, same as cutter).
So in GEN nothing uses the glow material: `kit/chunk_scope.py`
unused_materials drops its 6 look params (and 2 anim static rows) from
every chunk-scoped spec (SCOPE.json unbuilt_materials), L5 keys 547 of
553 params, the material is never linked into the GEN blend, and
`unit1-build/gen_proof_dump.py` look_reader finds no material
(mats empty, fn None) and writes NaN for all 6 channels, every frame.
The spec keys themselves are finite and correct; L5 exposure is never
reached for this material.

## Fix (fill on copy; live untouched, whole-unit application pending)
`spec-copy/` = live spec with exactly one item changed: houseboat
material shaft and head `Map | houseboat | line` ->
`Map | houseboat | line | glow C6` (the v3 assignment).
From PROJ `python3 work/u4-houseboat-glow-nan/fill_proof.py`
(log: fill_proof.log): filled scoped spec (681-1298) has
unbuilt_materials {} and 553 look params including the 6 houseboat glow
params; live arrows.json/look.json hashes unchanged.
From PROJ `python3 kit/dryrun_build.py work/u4-houseboat-glow-nan/spec-copy --range 681-1298`
(log: dryrun.log): PASS, L5_look ok. Whole-unit dry run on the copy
(dryrun-whole.log): PASS.
Known-bads caught: unfilled copy reproduces the bug (glow material in
unbuilt_materials, scoped look 547, glow params 0); shaft-only and
head-only mutants refused by name (head / shaft).

## Viewer impact in shipped C2 draft
Small and specific. The houseboat arrow is drawn with the plain line
material, whose Body/Bounce keys are identical to the glow material's
except the Bounce pulse: glow Bounce rises 1061.0 to peak 3.0008 at
1064.0, 1065.0, 1066.0 and returns to 0.2346 at 1072.0 (census.log).
So the shipped C2 draft is missing only the houseboat half of the
"comes close" glow pulse around frames 1061-1071; the cutter pulses
alone. Colour, presence and everything else about the houseboat arrow
are as intended. No NaN reaches the picture (the material is absent,
not rendered); NaN is in the dump channels only.

## Application pending
Owner U4-GEN-C3 (whole-unit build) applies the one-item arrows.json
change to the live spec before building, then re-dumps: houseboat glow
channels must read finite with Bounce peak 3.0008 at frame 1064.0.
Named limit: no Blender session was run here (brief: only if essential);
proof is chunk_scope + builder dry run on the copy, which is the exact
path that dropped the params. Must-fix class absent after fill because
the material gains its v3 user, so scope keeps it and L5 keys it.
