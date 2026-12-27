# REV-KIT-CHECK-EXPECT-MPI-TRANSPOSE — verdict: right way

No must-fix. Critical list (check/gate job) covered:

- Diff vs builder `pre/`: `kit/check_expect.py` mpi hunks only —
  comparison now `mpi[c*4+r]` (census column-major DNA) vs
  `want_mpi[r][c]` (layout row-major), tol unchanged 1e-3;
  `_finite_number` huge int returns False instead of OverflowError.
  `kit/selftest_checks.py` mpi mutation enumeration only (chk_camera
  hunk is sibling KIT-CHECK-CAMERA-CURVED-RAIL, not judged here).
  Layout mpi values / merge script untouched.
- Derived re-run under cpulock: from PROJ
  `python3 work/kit-check-expect-mpi-transpose/probe.py`
  (probe-rerun.log) identical to builder probe.log modulo the
  cpulock wait line: live mpi problems 0 of 1443 judged, transposed
  worst 0 (untransposed 0.002/0.002/0.002/1.74924), column-major
  known-bad caught by name for all 4, hostile 9/9 named, spec_eval
  world vs v6 evaluated worst 1.76e-06; column-major world off
  0.002 axes / 1.74924 bead. Known-bad first stands (before.log:
  correct layout 4 mpi problems, column-major layout 0, huge-int
  OverflowError crash).
- Own plants (plants.py/plants.log, deep copies only): 57/57 PASS —
  every one of 16 layout mpi positions and 16 census parentinv
  positions perturbed +0.01 fails by name (no index skipped, mapping
  bijective); tol boundary 0.0009 passes / 0.0011 fails by name;
  single-object column-major named; extra hostile shapes both sides
  (inf, string, dict row/entry, None, unhashable list entry, huge
  negative int, parentinv 17-long) all refused by name, no crash;
  `_finite_number` direct shapes correct.
- Consumer re-run under cpulock: from PROJ
  `python3 kit/selftest_checks.py unit3-build/spec`
  (selftest-u3-rerun.log) now 23/24 — sibling camera hunk landed
  in-file since builder's 22/24; sole FAIL is owner resolution
  including the 2 B033/Flash camera-parent placement problems.
  Placement guard enumeration ok.
- Boundary held: no pins/manifests/draft/delivery touched, no
  Blender, heavy steps under cpulock, probes on deep copies.

Named limits accepted on builder rule-12 evidence, not re-archived:
B033/Flash camera-parent (2 of 1443, owner
KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION scheduled); symmetric-mpi
units get no mutation case (live census U1/U2: 0 asymmetric);
known_bad_shapes catalogue excludes kit checks by its own boundary.

Archive: 1 row dropped — selftest mpi mutation enumeration also
skips an asymmetric object whose census parent differs from layout
parent (not in builder's named limit 2); placement_problems itself
still compares mpi regardless of parent, live 4 all included and
caught, so no silent pass reaches a consumer.
