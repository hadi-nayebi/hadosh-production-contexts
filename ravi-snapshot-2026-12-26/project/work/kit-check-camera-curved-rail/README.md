# KIT-CHECK-CAMERA-CURVED-RAIL

## Cause, measured
`kit/selftest_checks.py chk_camera`, rig-without-reference branch, modelled the camera
rig as a straight start->end dolly segment: it only required the provider position
inside the start/end axis-aligned box. Unit 3's rig is curved Bezier rails by arc
length; its rail position bulges outside that box, so the correct camera failed.
`kit/check_expect.camera_expected` already delegates to `spec_eval.camera_rig_matrix`
(one source of truth) -- no straight model there; `check_expect.py` unchanged
(byte-identical to `pre/`).

Known-bad first (`before.log`, from PROJ `python3 work/kit-check-camera-curved-rail/probe.py`):
Unit 3 positive FAIL `(1022, 'position off the dolly segment', [0.1, -5.36, 2.945])`;
max distance outside the start/end box 2.357946 u at f169 (every frame 1-4084,
`spec_eval.camera_rig_matrix` on `unit3-build/spec/camera.json` rig start/end).
Units 1/2 positive PASS, shifted-0.02 known-bad FAIL, same log.

## Change
`kit/selftest_checks.py` only (diff vs `pre/` confined to `chk_camera` rig branch +
case label): expectation is now the spec's own rail evaluated by
`spec_eval.camera_rig_matrix(cam, f)`; provider matrix compared full-matrix at
`check_expect.COMP_TOL` (2e-5, same as the keyed branch). Wrong shape refused by
name (`not a 4x4 matrix`), non-finite refused by name, off-rail named with error.
Case label `spec channels/segment` -> `spec rail/channels`. No camera.json values,
rig builder, pins, manifests, draft frames or delivery touched. Note: kit code edit
may stale chunk pins that hash kit files; rebind/delivery owners re-pin as usual.

## Proof (heavy under cpulock)
- from PROJ `python3 work/kit-check-camera-curved-rail/probe.py` (`probe.log`):
  U1 positive PASS worst_px 0.000827, U2 PASS worst 0.0, U3 PASS worst 0.0;
  shifted-0.02 FAIL all three (U2/U3 worst 0.02). PROBE ALL PASS.
- from PROJ `python3 work/kit-check-camera-curved-rail/hostile.py` (`hostile.log`):
  16/16 -- straight-segment model on U3 FAIL (worst 3.223), aim-only shift 0.02
  (position on rail; old box model passed this) FAIL, reflection per axis FAIL,
  NaN/inf/3x3/empty/scalar FAIL by name, 1e-5 inside tol PASS, 1e-3 FAIL.
- from PROJ `python3 work/kit-check-camera-curved-rail/catalogue.py`
  (`catalogue.log`): known_bad_shapes assert_all_fail ALL PASS over the U3 rail
  matrix at f1022 (nonfinite 48, matrix_improper 18, tolerance 18, malformed 10,
  missing 5, proof-not-bound 16, set-equality 24 mutants killed).
  allow_surviving: set_equality `<root> extra entry invented` -- wrapper dict is a
  catalogue harness only; chk_camera consumes a provider callable, no record whose
  extra keys could pass. allow_not_applicable (base is one 4x4 matrix; no such
  field in the provider contract): declared_evidence_skipped, duplicate_keep_last,
  bool_fraction_as_int, one_side_only, identity_swap_count_preserving,
  boundary_and_span, timestamp_value, wrong_container, extent_vs_origin.
- Full selftests: from PROJ `python3 kit/selftest_checks.py unit1-build/spec`
  PASS 30/30 (`selftest-u1.log`); `unit2-build/spec` PASS 24/24
  (`selftest-u2.log`); `unit3-build/spec` 23/24 (`selftest-u3.log`) -- both camera
  cases ok; the one FAIL is owner resolution, outside this job's boundary and
  untouched by the diff (pre-existing; not a camera case).

## Named limit (rule 12)
Without a reference dump the rig branch is spec-internal: the default provider and
the expectation both come from `spec_eval.camera_rig_matrix`, so it proves the
provider agrees with the spec's declared rail (and catches shifted/straight/aim/
reflection providers), not that the rail matches a reference scene. That
vs-reference proof stays with each unit's round-trip/compare jobs (selftest header
design; Unit 1's reference branch unchanged). No must-fix a/b/c: Hadi sees no film
change, no rule broken, no wrong data downstream -- the previous model fed a false
FAIL into the build information. Disposition: dropped with reason, no owner job.
