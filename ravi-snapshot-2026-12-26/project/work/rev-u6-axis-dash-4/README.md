# REV-U6-AXIS-DASH-4 — verdict: right way

Reviewed U6-AXIS-DASH-4 vs REV-U6-AXIS-DASH-3 must-fix (gen_only
alpha-0 in span PASSed compare). No Blender.

## Right (rerun under cpulock --job REV-U6-AXIS-DASH-4, cwd PROJ)
- Builder probe PASS (probe-rerun.log): live gen_only 3 Axis dash,
  spans 340-699/349-699/359-699; declared alpha_keys > 0 every
  in-span frame, overall min 0.0015; drawn alpha 1 PASS declared 3;
  alpha-0 x3 FAIL `gen-only-alpha` frames 359-366 each; alpha 0.0015
  PASS (no fade false-fail); partial axis-2 alpha-0 361-362 FAILs
  only those frames; absent x3 `gen-only-absent` and present-undrawn
  x3 `gen-only-undrawn` regressions hold.
- compare --selftest PASS (compare-selftest.log), incl. gen-only
  alpha-0/alpha-min plants.
- Code: compare_u6 gen_only judging fails
  `gen_only & drawn & ~(alpha > 0)` as `gen-only-alpha` by name, so
  0/negative/NaN all fail closed beside the finite guard; alpha is
  judged only on drawn in-span frames (undrawn already FAILs
  `gen-only-undrawn`, no double count).
- My unseen plants (probe.log, PROBE PASS): census 94 entries,
  gen_only 3; negative alpha x3 `gen-only-alpha`; NaN x3
  `gen-only-alpha` + `non-finite-gen`; inf x3 `non-finite-gen`;
  alpha-0 undrawn `gen-only-undrawn` only; drawn alpha-0 at 340-347
  not exempt (axis-0 in-span `gen-only-alpha`, axis-1/2 pre-span
  `drawn-in-gen-not-in-ref`).

## MUST-FIX
None. Critical list covered: real compare on synthetic dumps (no
live GEN dump yet, builder-named limit), claim matches code/plants,
nothing new in front of Blender, heavy steps under cpulock, no live
files touched (temp dumps only).

## ARCHIVE
None. Alpha epsilon > 0 passing is the prescribed boundary itself
(REV-U6-AXIS-DASH-3 required alpha > 0; declared fade tail min
0.0015), not a finding. Lesson already in section_zero_unit_upgrade
replacement-declarations line (drawn means visible, plant alpha-0).

## Limit / dryrun
Builder dryrun FAIL is the mid-merge live spec (`Average glint` /
`Common origin` not editable, dryrun.log), owned by props/spec
merge, not this job; compare_u6 is not read by the dry run and this
job touches no spec file. Not re-run here per brief (probe/selftest
only).

Commands (cwd PROJ, heavy under `render-slot/cpulock --job REV-U6-AXIS-DASH-4 -- nice -n 15`):
- `python3 work/u6-axis-dash-4/probe.py` (probe-rerun.log)
- `python3 unit6-build/compare_u6.py --selftest` (compare-selftest.log)
- `python3 work/rev-u6-axis-dash-4/probe.py` (probe.log)
