# KIT-PREFLIGHT-ARROW-GRAPH-SPLIT

Register-only split of the est 60 KIT-PREFLIGHT-ARROW-GRAPH into atomic
sub-jobs plus a remainder. No behaviour change, no Blender, no film,
pins or delivery touched. Pipeline freeze holds: the sub-jobs run
between units, chained from LOCK-U3, and serially because they all edit
the same enum tables in kit/preflight_build.py.

## Census (live, from plan.py)

Command, from PROJ: `python3 work/kit-preflight-arrow-graph-split/plan.py`
Stored output: census.log; re-run diff-empty (rerun.log).

- Live enum problems 253 across live modules 14; problems assigned 253,
  every module assigned exactly once.
- Probes missing 3 (L2c_arrows, L6c_grid, L6d_camera_children),
  assigned to KIT-PREFLIGHT-PROBES-ROWS.
- Sub-jobs 6, each est 15 or est 20, under the atomic max 25:
  grid_asset problems 70; origin_grid problems 69;
  arrows/labels/arrow_seat problems 61;
  leader_rig/world_sizing/film_frame problems 35;
  tail modules problems 18; PROBES rows job problems 0 enum problems.
- Remainder KIT-PREFLIGHT-ARROW-GRAPH re-scoped to est 15: integration
  only (preflight --ci PASS, known-bad typo refused), depending on
  every sub-job, split_into naming them.

## Known-bad first

plan.py check() refuses by name, each planted and refused in census.log:
over-atomic sub-job, unassigned module, module assigned twice, missing
claim_proof boundary, missing PROBES row, remainder missing a
dependency. Plan check PASS, overall PASS.

## Named limits

- Estimates are per module-group problem counts at split time; the
  shared NON_ENUM_ATTRS set means later jobs inherit attrs earlier jobs
  classified, so their live problem count at launch will be lower than
  the split-time count. Each sub-job re-censuses at launch; none is
  launched by this split.
- Enum classification only: whether a vocabulary is the right
  vocabulary is each sub-job's review, judged against
  kit/bpy_api_4_3.json and the module validators, not this split.
