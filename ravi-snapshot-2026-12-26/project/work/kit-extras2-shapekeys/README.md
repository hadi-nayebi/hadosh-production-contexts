# KIT-EXTRAS2-SHAPEKEYS — shape keys are a legitimate evaluated!=base cause

Blind spot from U3-LEAF-BBOX: 7 v6 meshes (3 turning leaves `Curl 09` curval 1, 4 Dictionary
leaves/signatures `Pressed together` curval 1) failed compare_extras2 agreement though the film is
correct. Neither reader recorded shape keys, and the comparer rule named only modifiers / animated
geometry. Probe also found the v6 Key datablocks carry **no AnimData at all** (`probe_adt.log`):
the live cause is a static curval, not animation.

## Fix (three files, report-tier, nothing in front of Blender/draft)

Record shape, identical from both readers, per mesh: `shape_keys` is `null` (declared absence) or
`{key, reference, blocks: [{name, curval}], animated: [key_blocks paths]}`.

- `unit3-build/sdna_u3.py`: `shape_keys(R, me, label)` reads `Mesh.key` → Key datablock
  (`Key.block` KeyBlocks name/curval, `Key.refkey`, `Key.adt` action + drivers `key_blocks[` paths);
  wrong block code / no keyblocks / no refkey refuse by name. `meshes()` records it for every mesh.
- `unit3-build/dump_u3_geometry.py`: `shape_key_record(mesh)` twin from bpy
  (`mesh.shape_keys.key_blocks[].value`, `reference_key`, `animation_data` action + drivers);
  `collect()` records it per mesh. Pure duck-typed helper, proven with fakes (no Blender session).
- `unit3-build/compare_extras2.py`: `_shape_keys()` schema-checks both sides (wrong-type/unhashable
  records, bool/NaN curval, duplicate keyblocks, reference not among blocks, non-key_blocks animated
  paths, duplicates, extra fields all refuse by name); two-reader agreement (key, reference, block
  names in order, curvals, animated set; one reader missing the Key fails by name); evaluated!=base
  allowed only with a named cause — `modifier:<name>`, `animated_geometry:<path>`,
  `shape_key:<block>=<curval>` (non-reference, curval != 0), `shape_key_animated:<path>` — and
  `evaluated_differs` now lists `{name, causes}` instead of bare names.
- `unit3-build/test_dump_extras2.py`: `t_shape_keys()` plants (static curval allow+named, animated
  allow+named, all-zero curvals still FAIL, reference curval not a cause, one-reader-missed,
  curval/animated disagreement, 13 malformed shapes × both sides, bpy fakes), field cases for
  `shape_keys` on both sides, real-v6 census (exactly 7 keyed meshes).

Not bound in any chunk manifest/pin (checked `draft/u3/c0*/manifest.json|compare.json`): no redraw,
no re-pin. No spec change (GEN already reproduces the keys).

## Proof (logs beside this file; pre-edit copies of all four files beside them)

- From PROJ `python3 work/kit-extras2-shapekeys/probe_enumeration.py` — census over 1218 meshes:
  evaluated==base 1210, differs-with-modifier 1 (`Direction | head`), differs-with-shapekey-cause 7,
  differs-unexplained 0; `compare()` PASS with all 8 causes named; pre-edit comparer on the same
  bundle FAILs naming `B002 | turning leaf 1` (blind spot reproduced, then closed).
- From PROJ `python3 unit3-build/test_dump_extras2.py` — 311 checks, 0 FAIL, ALL PASS
  (real v6 extract, known-bads, known-bad-shape catalogue over compare()).

## Named limits

- Live two-reader agreement for the geom side waits for the next admitted dump session
  (`run_u3_dump.sh` regenerates geom-v6.json with the new field; the old geom-v6.json on disk lacks
  `shape_keys` and the new comparer will refuse it by name until then). In-Blender reader proven by
  duck-typed fakes only; no blender.lock in this job.
- NLA-track shape-key animation is not read (action + drivers only, per brief); v6 has no Key
  AnimData at all. A future scene animating keyblocks only via NLA would record `animated: []` —
  curval cause still applies at the saved frame.
