# REV-KIT-CHECK-CAMERA-CURVED-RAIL — verdict: right way

Critical list covered:
- Derived re-runs under cpulock identical (rerun.log): probe PROBE ALL PASS
  (U1/U2/U3 positive PASS, U3 worst 0.0, shifted-0.02 FAIL all three, U3 rail
  max 2.357946 u outside start/end AABB at f169); hostile 16/16 (straight-segment
  model FAIL worst 3.223, aim-only shift FAIL, reflection per axis FAIL,
  NaN/inf/3x3/empty/scalar refused by name, 1e-5 PASS, 1e-3 FAIL); catalogue
  ALL PASS, 140 mutants killed, 1 allowed surviving + 9 not-applicable named.
- Diff vs builder pre/ confined to kit/selftest_checks.py chk_camera rig branch
  + case label; kit/check_expect.py byte-identical to pre/ (sibling job's file
  untouched). Expectation is spec_eval.camera_rig_matrix full-matrix at
  COMP_TOL 2e-5 — one source of truth, straight-box model removed structurally.
- Known-bad first stands (before.log: U3 positive FAIL f1022 off dolly segment).
- Selftests: U1 PASS 30/30, U2 PASS 24/24, U3 23/24 both camera cases ok,
  owner-resolution FAIL pre-existing outside boundary (selftest-u3.log).
- Own plants (plants.py/log): None provider, huge 1e308, bool matrix and
  rotation perturbed 1e-4 all FAIL by name; correct list-of-lists PASS.
- Boundary held: no camera.json, rig builder, pins, manifests, draft or
  delivery touched. Named limit (spec-internal without reference dump)
  accepted on rule-12 evidence, not re-archived.

Archive: 1 dropped — string/ragged provider matrix crashes ValueError instead
of refusing by name; provider is an internal callable (spec_eval default /
shifted variant), no live input produces it, crash fails closed, same
np.asarray shape pre-existing in the keyed branch outside this boundary.
