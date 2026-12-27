# U3-LEAF-BBOX — mechanism: shape keys (Key datablock), comparer blind spot

Question: why does `B002 | turning leaf 1` evaluated bbox differ from base mesh with no
modifier/animated geometry detected (compare_extras2 agreement FAIL)?

## Answer
Shape keys. The mesh carries a Key datablock (`Key.004`) with keyblocks `At rest`
(reference = base mesh) and `Curl 01`..`Curl 09` (page-turn poses). At the saved frame
4081, `Curl 09` curval = 1.0, all others 0. Curl 09 data bbox is exactly the evaluated
bbox: x [-1.538, ~0] vs base x [0, 1.538], y/z identical — page fully turned, mirrored
in x. Animated: Curl 01..09 values keyed frames 212-231 (leaf 1), 221-239 (leaf 2),
229-248 (leaf 3), ending Curl 09 = 1, held to end of unit.

Census: exactly 7 KE blocks in v6 blend = exactly the 7 evaluated!=base meshes with no
modifiers (3 turning leaves + Dictionary Left/Right signatures + Left/Right typeset
leaf, the latter four `Pressed together` curval=1, keyed 1150->1168). The 8th
evaluated!=base mesh, `Direction | head`, has BEVEL/WEIGHTED_NORMAL modifiers and is
legitimately listed. No drivers/geometry-nodes/parent deform involved.

## Why animated_geometry was empty (blind spot)
`dump_u3_geometry.collect()` reads F-curve paths from `ob.animation_data` and
`ob.data.animation_data` (mesh) only. Shape-key animation lives on
`ob.data.shape_keys.animation_data` (the Key datablock's adt), paths
`key_blocks["Curl 09"].value` — never read, although `GEO_PREFIXES` already lists
`key_blocks[`. Also, a static non-zero curval with no action at all would change the
evaluated mesh, so presence/value of keyblocks is itself a legitimate cause the
comparer rule ("evaluated may differ only with modifiers or animated geometry")
does not name.

## GEN spec
Already reproduced: `unit3-build/spec/dictionary_rig.json` owners include the seven
SHAPEKEY actions (Key.004/005/006Action, Key/Key.001/002/003Action) with all
key_blocks channels and spans; asset `kit/assets/dictionary.blend`. No spec change
needed. (Method note there already cites this job.)

## Structural fix (registered: KIT-EXTRAS2-SHAPEKEYS)
Geom dump records per mesh `shape_keys: [{name, curval}]` and key_blocks paths from
shape_keys adt (action + drivers); SDNA side extracts Mesh.key/keyblocks likewise for
two-reader agreement; comparer allows evaluated!=base when a non-reference keyblock
has curval != 0 or key_blocks paths are animated, listing the cause by name; known-bad
plants: static curval, animated key_blocks, evaluated diff with all curvals 0 (must
still FAIL). Report-tier, between units; nothing in front of Blender/draft.

## Reproduction
From PROJ: `python3 work/u3-leaf-bbox/probe.py` (log beside it; read-only SDNA parse of
unit3-ravi-v3 v6 blend via unit3-build/sdna_u3.py Reader; no Blender session).
