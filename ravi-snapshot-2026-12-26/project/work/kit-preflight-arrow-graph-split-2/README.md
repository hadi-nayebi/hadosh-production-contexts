# KIT-PREFLIGHT-ARROW-GRAPH-SPLIT-2

Redo of the split, exactly the review must-fix: one owned preflight
FAIL case had no owning sub-job. Register-only; no behaviour change,
no Blender, film, pins or delivery. Pipeline freeze holds: every
sub-job still reaches LOCK-U3 transitively, none launched.

## Known-bad first

Before the fix (known-bad-before.log): the old plan check passed with
the layer-enumeration case owned by no sub-job — ACCEPTED. After:
plan.py check() refuses by name a layer case unassigned, dropped from
the census, owned outside the plan, or named twice (census.log).

## Census (live, from plan.py)

Command, from PROJ: `python3 work/kit-preflight-arrow-graph-split-2/plan.py`
Stored output: census.log; re-run diff-empty (rerun.log).

- Live enum problems 253 across live modules 14; problems assigned
  253, every module exactly once. Probes missing 3, assigned.
  Sub-jobs 6, remainder est 15, original est 60.
- Owned FAIL cases 4, owned cases assigned 4, each named with its
  owning sub-job(s) in census.log: unit1-live-spec-global-problems
  owners 6, unit2-live-spec-global-problems owners 6,
  enum-consumption-problems owners 5,
  layer-enumeration-selftest-count owners 1
  (KIT-PREFLIGHT-PROBES-ROWS).
- Live layers 15, layer problems 0, live FAILURE_MODES rows 15, live
  PROBES rows 12, selftest hard-coded layer count 12: the count check
  fails on the hard-coded number alone, and adding PROBES rows does
  not change it.
- KIT-PREFLIGHT-PROBES-ROWS task/claim_proof extended in the register
  to own that case: derive the expected count from FAILURE_MODES,
  never hard-coded. Remainder depends_on/split_into unchanged (same
  sub-job set).

## Also fixed (review archive, same checker)

check() refuses bool est_min, negative est_min and non-string
boundary by name, each planted in census.log.

## Named limits

- Split-time estimates and vocabulary correctness stay each sub-job's
  review, as in round 1. The four owned cases are the original job's
  reference cases; a future fifth case enters OWNED_CASES when its
  owning job is registered, and REQUIRED_CASES refuses its absence
  only once named there.
