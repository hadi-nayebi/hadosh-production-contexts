# Unit 2 set link (RD-SET-U2, Dec 25 2026 04:34 EST)

Decision: Unit 2 GEN links `kit/workshop_set.blend`, collection
**`Workshop set`**, whole — link, never append, no override
(`unit2-build/spec/sets.json`, partial layer; U2-SPEC/U2-ASSETS complete it).

Why this collection, not `Workshop environment` + instances (PREP.md's
earlier line, corrected): `Workshop set` = `Workshop environment`
(00 camera & light, 01 atelier, 02 workbench, 03 brush jar,
05 terminal & keyboard) + sign (`Back bench sign`) and tray
(`Ceramic tray`) as rest-pose collection instances (U1-SET-EXPOSE;
unit1-build/spec/sets.json: "other units link 'Workshop set'").
Unit 1 links the environment plus *keyed* sign/tray instances because its
sign drops in and its tray falls. In Unit 2 neither moves: rest pose =
Unit 1 f1356 = Unit 2 f1, sign visible f1–9 of the push then out of frame
(never hidden/shrunk — Hadi's sign rule), tray static under the overhead
camera. Keyed mover instances would be machinery with no motion to key;
the whole-set link is the objectively correct, simpler construction, and
it is exactly what `kit/check_set.py` pixel-proves.

Method (researched, cited in sets.json): Blender 4.3 manual, Linked
Libraries — link a collection from a library .blend so one file fix
propagates to every unit; library overrides only where a unit must animate
a part (dictionary root, U2-ASSETS), never for environment look
(kit/WORKSHOP_SET.md: Window wash sun, LANGUAGE MODELS sign, materials,
render preset never overridden). The linked wide camera is never the
render camera; Unit 2 adds its own camera rig (kit/rigs.py).
FIX1's ~650-mesh frozen duplicate (inventory I01) and Unit 1 leftovers
(I04) are not carried into GEN.

## Proven without Blender (this job)

- `unit2-build/check_set_link.py` (in kit/ci.py CHECKS as
  `u2-set-link`): spec links the right file/collection, link-not-append,
  no override, sign/sun in never_override, library file exists and is a
  .blend, and `kit/check_set.py` links the same collection.
  Selftest: reference passes, 6 known-bad mutations fail, Unit 1's
  environment+movers form passes.
- Set-level pixel match already exists: `kit/check_set.py` links
  `Workshop set` into an empty scene and matches the Unit 3 source
  workshop (mean diff 0.00 levels; sign screen box masked as the
  intended SET-TRUTH-U1 change, box ≤3% of frame).

## The admitted Blender session must verify (not yet proven)

Contents of the current `workshop_set.blend` cannot be read in plain
Python (zstd-compressed; the evaluated dump unit1-fix2/proof/dump-set.json
predates U1-SET-EXPOSE). In the U2 build session (after CI green, slot
admitted by Ravi), assert before save:

1. `kit/check_set.py` rerun PASS on the current set file (pixel match,
   sign at rest scale, sun unchanged, no animation in the set).
2. GEN: set collection `library` is not None and its filepath resolves to
   kit/workshop_set.blend (linked, not appended); no override on it.
3. No local workshop objects in GEN (no duplicate room/bench/CRT/tray/sign
   meshes; inventory I01/I04 objects absent), dictionary only from
   kit/assets/dictionary.blend (drawn once, not twice).
4. Sign evaluated scale 1 and visible f1–9; Window wash energy 2.87,
   colour (1.0, 0.93, 0.82), angle 0.0105, rotation (0.6879, 0, −1.1325).
5. `scene.camera` is Unit 2's own rig camera, not the linked wide camera.
6. Join continuity: GEN f1 set state equals Unit 1 GEN f1356 rest pose
   (evaluated matrices of sign/tray/dictionary/CRT), so the joined
   Units 1–2 film has no set jump at the join.
