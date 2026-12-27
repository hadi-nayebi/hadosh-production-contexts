# U6-COMPARE-CAM evidence

`unit6-build/compare_u6.py` now judges the GEN camera against the
`spec/camera.json` rig.mf9 intended path (mf9 scope [1, 1319] in
`selftest.log`), not the retime-mapped v5g reference camera. Objects still
judge against the retime-mapped reference. The camera intended difference
must be declared in `spec/intended-differences.json`; missing mf9 refuses
by name, an undeclared or out-of-scope camera FAILs by name (later chunks:
owner U6-CAM-RIG-C34).

From PROJ `python3 unit6-build/compare_u6.py --selftest` (log:
`work/u6-compare-cam/selftest.log`): rig-vs-intended worst 8.960e-06 over
the whole mf9 scope, inside cam_tol 0.0001; reference-vs-intended worst
0.3543, so the reference-path plant discriminates. Plants, all end to end
through the compare CLI on synthetic dumps: intended path PASS in the hold
and through the move; object off the reference FAILs; camera on the
reference path, camera off the mf9 path, NaN camera, out-of-scope camera
and undeclared camera each FAIL by name; mf9 deleted refuses by name.

Limit, named: no GEN dump exists yet, so the camera judge is proven on
synthetic dumps plus the every-frame rig-mirror binding above, not on a
built GEN scene; the first real run is the U6-GEN-C1 compare. The ops
known-bad catalogue takes a callable over a base input; this check is a
CLI over dump files, so its hostile shapes are the end-to-end plants
above instead.
