# U3-GEN-C3 evidence (Dec 26 2026)

Chunk c03 frames 1303-2188 built from spec, dumped, compared, pinned, drafted.
Logs beside this file. Numbers reproduce from PROJ
`python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c03 --gen gen --ref v6 --out work/u3-gen-c3/compare-c03.json`
(log compare-c03.log).

- Dry run 1303-2188 PASS, 18 rows skipped (dry-c3.log).
- Build: Picture-03-GEN-c03.blend SHA-256 prefix 1549bdb5, rc 0 (build-c03.log);
  arrows 7 leaders 0; camera max pos err 3.23e-05; hide_render bad 0;
  same 22 B033-rig composition information rows as c01/c02.
- VM restarted mid-dump (07:19 UTC); blend intact (SHA unchanged), dump re-run
  alone: dump-gen-c03/gen.* frames 1273-2218, 1607 keys, 1238 channels,
  not_evaluated 0, header sha_before == sha_after == blend (dump-c03.log).
  v6.* hardlinked from unit3-build/dump.
- Compare first FAIL 1: `GridRing | ring` undeclared-in-gen. Measured: ring
  drawn only 1368-1421 at the hub (declared pulse sets.grid.instance.pulses
  [1368], peaks on v6 Origin pin scale peak f1372); not drawn in c01/c02, so
  earlier compares passed. Declared in intended-differences.json replaced_by
  (grid replacement, with note; pre-edit copy intended-differences.json.pre).
  This stales the c01/c02 compare pins' inputs hash: re-pin before any
  c01/c02 redelivery (their compares still PASS; ring undrawn there).
- Compare PASS 0 fails frames 1273-2218: matrix 720054, presence 805046,
  colour 726302, head_geometry 3124, boat_arrow 3124, finite 1491444,
  removed 2, camera worst 0.0122 px.
- Pin: draft/u3/c03/compare.json via pin_compare.py --chunk c03 --write
  (5 traced inputs, honest PASS; pin-c03.log). c01/c02 pins untouched.
- Draft: 296 PNGs step 3 / 40% / samples 1, manifest binds blend 1549bdb5 +
  7 inputs (draft-c03.log). Frame f_1900 viewed: 5 boats, arrows from hub,
  labels, no leader lines, no Z spindle.
- Film checks beside draft (draft/u3/c03/film-checks.json): draft-frames PASS,
  every-frame-compare PASS (record-compare.log), unit-gate PASS
  (record-gate.log) after gate fix below.
- Gate fix: unit-gate first FAILed G9, every boat tail exactly 0.5000 u off
  hub. Cause: gate assumed v6 shaft construction (unit shaft centred, +Z);
  GEN shaft origin IS its tail (basis X = drawn length, compare
  boat_shaft_fail). Measured GEN shaft origins = hub, max off 1.70e-08.
  Fixed gate_u3_gen.py tail = origin + selftest synths (pre-edit copy
  gate_u3_gen.py.pre); test_gate_u3_gen.py SELFTEST PASS 39/39, v6 still
  FAILs G9. G9 then PASS: grid origin 886 f, tails galleon 813 / yacht 795 /
  runabout 777 / canoe 299 / kayak 290 f, all within 0.0001 u.
- Story order: no GridZ spindle key and no Leader key in the GEN dump;
  leaders 0 in build. Grid pulse ring is the declared grid pulse, not a
  leader.
- Not delivered to Hadi; assembly/delivery is Ravi's after review.
