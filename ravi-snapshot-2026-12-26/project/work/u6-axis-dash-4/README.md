# U6-AXIS-DASH-4 — gen_only alpha judging in compare

One must-fix from REV-U6-AXIS-DASH-3, in `unit6-build/compare_u6.py`.
No Blender.

## Fix
- `gen_only` drawn now includes visibility: on every judged frame inside
  its span the GEN colour alpha must be > 0, else FAIL `gen-only-alpha`
  by name. Present with pres and scale at alpha 0 is invisible axes and
  no longer PASSes; negative and NaN alpha fail the same way
  (`~(alpha > 0)`), beside the existing finite guard.
- Safe for the fade: the declared `alpha_keys` evaluated on every
  in-span frame stay > 0 for all 3 Axis dash lines (spans
  340-699/349-699/359-699), overall min 0.0015 (probe.log), and alpha
  0.0015 in span PASSes in probe and selftest.
- Absent and present-undrawn judging unchanged (regression plants in
  probe.log).

## Plants (probe.log, compare-selftest.log)
- Axis dash drawn in span 359-366 PASS, gen_only_declared 3.
- alpha-0 in span: FAIL `gen-only-alpha` for all 3 dashes, frames
  359-366 each.
- Partial alpha: axis-2 alpha 0 on 361-362 FAILs only those frames.
- Absent x3 FAIL `gen-only-absent`; present-undrawn x3 FAIL
  `gen-only-undrawn`.

## Commands (cwd PROJ, heavy under cpulock --job U6-AXIS-DASH-4)
- `python3 work/u6-axis-dash-4/probe.py` (probe.log, PROBE PASS)
- `python3 unit6-build/compare_u6.py --selftest` (compare-selftest.log, PASS)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` (dryrun.log)

Limit: the dryrun FAILs on the live spec as merged during this job
(`Average glint` and `Common origin` not editable objects in
L4_anim/L6e_facing, dryrun.log); compare is not read by the dry run
and this job touches no spec file. Owner U6-SPEC-MERGE (running,
merging the live spec); the same dryrun PASSed pre-merge in round
three. No live GEN dump exists yet, so alpha judging is proven on
synthetic dumps only.
