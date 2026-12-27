# KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION — evidence

## Cause, measured
`kit/check_expect.placement_problems` flagged B033 and Flash: census
parent None vs layout parent 'Camera | Wide → Tray' (assets library),
the only problems among the judged placement objects (before.log).
Merge declares this the one exception
(unit3-build/merge_spec_u3.py reparent_from_census): the library
un-parents them from the shot camera, GEN re-parents to the built
camera. The check did not know it, so a correct spec read failing
beside the build.

## Change
- `kit/check_expect.py` placement parent comparison only:
  `placement_problems(..., camera_object=None)`. The exception holds
  only when census parent is None, no parent_library is recorded,
  layout parent equals camera_object, and that layout object is the
  unit_camera object — a caller naming any other parent exempts
  nothing. Malformed or non-camera camera_object is a problem by
  name and applies no exception. Basis (loc/rot/mpi/scale) is still
  judged against the census; exceptions are counted
  (camera_parent_exception).
- `kit/selftest_checks.py`: both placement callers name the camera
  from spec/camera.json; the placement guard enumeration now mutates
  every live exception object (layout parent to another object,
  census parent set, parent_library set, camera_object
  unnamed/wrong/empty/non-string/non-camera), each must fail by name.

## Proof (heavy steps under render-slot/cpulock)
- Known-bad first: before.log — live problems=2 (B033, Flash),
  counts placement 1443, and no camera_object parameter existed.
- from PROJ `python3 work/kit-placement-camera-parent-exception/probe.py`
  (probe.log, rerun.log diff-empty): PROBE PASS — live with the
  camera named problems=0, camera_parent_exception 2 of placement
  1443; camera unnamed, wrong, malformed and non-camera, census
  None with another layout parent, census parent set to a different
  object, reverse mismatch, and parent_library set each fail naming
  B033 and Flash.
- Consumers (selftest.log): Unit 1 SELFTEST CHECKS PASS 32/32,
  Unit 2 PASS 26/26, Unit 3 FAIL 25/26 — owner resolution and the
  placement guard enumeration now pass; the one failure is the
  pre-existing spec-layers TODO (arrows.overlap_episodes, owner
  LOCK-U3), outside this boundary.

## Named limits
- The exception is judged on the declared shape, not on GEN's
  re-parenting itself; composition verify in the built scene is
  that proof, and B033/Flash composition already passes in the
  Unit 3 selftest. No live input reaches beyond the shape: exactly
  the counted exceptions above. Disposition: dropped with reason.
- known_bad_shapes catalogue not run: its boundary excludes the kit
  checks themselves; the probe and guard enumeration are the floor.
