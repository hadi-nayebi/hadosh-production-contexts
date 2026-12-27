# KIT-CHECK-EXPECT-MPI-TRANSPOSE — evidence

## Cause, measured
`kit/check_expect.placement_problems` compared census `parentinv`
(raw Blender DNA `float[4][4]`, column-major memory `m[col][row]`,
kit/blend_census.py) flat against layout `mpi` flattened row-major
(mathutils Matrix rows; spec_eval composes it with numpy `@`).
Untransposed, the 4 correct re-parented Unit 3 objects failed
(History axis / Origin / Size axis max|diff| 0.002, Shimmer bead |
speedboat | rim 1.74924) and a layout stored column-major passed
with 0 mpi problems — the check was wrong both ways, not the film
(before.log). Transposed, all 4 agree to exactly 0.

## Change
- `kit/check_expect.py` placement mpi comparison only: census value
  read as `parentinv[c*4+r]` vs layout `mpi[r][c]` (tol unchanged
  1e-3). Layout mpi values and the merge script untouched.
- `kit/check_expect.py` `_finite_number`: huge int (10**400) raised
  OverflowError unnamed in the mpi hostile probe; now returns False
  so every consumer refuses by name.
- `kit/selftest_checks.py` placement guard enumeration: every live
  assets/sets object with mpi asymmetric beyond tol (Unit 3: the 4;
  Unit 1/2 census: 0) — layout mpi stored column-major and census
  parentinv rewritten row-major must each fail by name.
  (A sibling job edited chk_camera in the same file concurrently;
  that hunk is KIT-CHECK-CAMERA-CURVED-RAIL, not this job.)

## Proof (heavy steps under render-slot/cpulock)
- Known-bad first: before.log — live spec 4 mpi problems on the
  correct layout, column-major layout 0 mpi problems, huge-int
  hostile crashed OverflowError.
- from PROJ `python3 work/kit-check-expect-mpi-transpose/probe.py`
  (probe.log): PROBE PASS — live mpi problems 0 (1443 placement
  objects judged), transposed worst 0, column-major known-bad caught
  by name for all 4, hostile 9/9 refused by name (layout mpi
  missing/NaN/bool/flat/3-rows/huge-int; census parentinv
  short/NaN/bool).
- Composition: spec_eval.world_matrices vs v6 evaluated dump
  (unit3-build/dump/v6.mw.f32) for the 4 at frames
  3000/3500/3926/3930/3938/4084: worst max|diff| 1.76e-06 (bead;
  axes <=3.73e-09). Column-major mpi composed the same way lands
  0.002 (axes) / 1.74924 (bead) off v6. Bead frames before f3000
  excluded: v6 parks it elsewhere pre-episode (spec rest vs parked
  differ 0.0132 by design; agreement from f3000 and through its
  drawn sweep f3926-3938).
- Mutations (mutations.log): placement guard enumeration misses
  False, 74 caught including all 8 new mpi/parentinv mutations.
- Consumers: selftest Unit 1 PASS 30/30, Unit 2 PASS 24/24
  (selftest-u1u2.log). Unit 3 selftest 22/24 (selftest-u3.log):
  placement guard enumeration ok; the 2 failures are pre-existing
  and outside this boundary (camera rig segment model — sibling
  KIT-CHECK-CAMERA-CURVED-RAIL; owner resolution incl. the 2
  camera-parent placement problems below).

## Named limits (rule-12 form)
1. Two live placement problems remain, outside this job's boundary
   (mpi comparison only): B033 and Flash census parent None vs
   layout parent 'Camera | Wide → Tray'. Merge declares this
   exception (library clears the camera parent, GEN re-parents to
   the built camera; unit3-build/merge_spec_u3.py
   reparent_from_census) but placement_problems does not know it.
   Consumer census: exactly these 2 of 1443 judged objects
   (probe.log). Must-fix (b) breaks no Hadi rule and (a) nothing
   on screen; (c) it feeds a false selftest failure beside the
   build, so disposition is an owner job, registered with this
   code-done: KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION.
2. The selftest mpi mutation enumeration only bites where a live
   asymmetric mpi exists (Unit 3: 4 objects; Unit 1/2: 0, census
   above). A future unit with only symmetric mpi gets no mutation
   case from this enumeration; the probe's hostile shapes still
   refuse by name. No live input reaches the gap today; dropped
   with reason (synthetic asymmetric fixture would duplicate the
   Unit 3 live case).
3. known_bad_shapes catalogue not run: its own boundary excludes
   the kit checks themselves (ops/known_bad_shapes.py docstring);
   own hostile probes above are the floor for this check.
