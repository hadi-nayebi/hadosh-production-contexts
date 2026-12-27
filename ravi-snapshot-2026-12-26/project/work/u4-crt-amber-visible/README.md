# U4-CRT-AMBER-VISIBLE

Cause (diagnose.log, probe.log): amber itself was correct (drawn
1950-1962, unit-radius ball, emission material, camera distance
1.015 at f1962). The occluders were the 8 CRT shell objects
(tapered rear hood, shell gasket, cream housing, shadow recess,
bevel lip, screen surround, face gasket, glass): v3 draws them
1-1949, GEN drew them 1-1962, because they are static_set members
of the linked workshop set with no hide-spec rows, so nothing keyed
them hidden while the camera is inside the CRT. Centre raycast
f1962 hit CRT | shell gasket first.

Fix at source:
- unit4-build/spec/u4-hide-render.json: 8 rows, runs [[1,1949]],
  group static_set (restores v3 presence exactly).
- kit/spec_eval.py static_hide_carriers(): one derivation.
- kit/build_unit.py L1_sets: when static hide carriers are declared,
  override the static collection hierarchy (Blender library
  overrides) so L4b can key hide_render; units declaring none keep
  the plain linked set.
- kit/check_expect.py + kit/dryrun_build.py: same derivation in the
  editable model / census seeding.

Proof: dryrun-copy2.log (PASS), probe-coll.log + probe-coll-f*.png
(in-memory override+hide on built blend, centre amber), session.log
(rebuild + dump 1900-1962 + full-res stills), check_fixed.py.
No whole-unit re-draft; coordinator batches it. Length/pauses
unchanged (spec diff is hide rows only).
