# REV-SYS-PROSE-COUNT-DRIFT-3 — verdict: right way

Dec 26 2026. No must-fix. Strength monotonicity is now judged
on the recorded shape, not current validity; the
invalidate-then-weaken must-fix from REV-SYS-PROSE-COUNT-
DRIFT-2 is closed.

## Critical list covered

- Diff pre/ vs live confined to the OPS jobsdb.py prose gate
  (comment, `_prose_record_shape` / `_prose_declared_entries`
  / `_prose_entries_gone`, strength branch) and the gate
  test; later census-gate hunks in the live file are a
  sibling job's, not this one's. Nothing in front of
  Blender/delivery. The worker_build prose paragraph carries
  the recorded-shape rule (same job).
- Builder probe re-run diff-empty (probe-rerun.log): PROBE
  PASS 43 FAIL 0 — prose edited / log deleted / exemption
  stale / prose deleted, then files-to-none, entry drop and
  record removed all refused by name; unchanged invalid
  record and repair accepted; live U4-NAMING-EMPHASIS-AUDIT
  invalid record files-to-none refused, unchanged accepted.
  Known-bad first stands in probe-before.log: PASS 24 FAIL
  19 on the pre-fix gate.
- Gate test re-run diff-empty (test-rerun.log): enumeration
  cells 68, catalogue mutants 94, ALL PASS, with
  invalidate-then-weaken cells added. Consumer suites pass
  on builder logs (code-done, spelling, census).
- Reviewer unseen plants (plants.py / plants.log): PLANTS
  PASS 22 FAIL 0 — invalid files to claim NONE / None /
  tab-padded none / unhashable claim refused by name; valid
  none to files-empty/files-nonlist refused (validity
  monotonicity); dropped sibling masked by a duplicated kept
  entry refused; respelled ./ entry kept by identity; cwd
  flip PROJ to OPS refused; malformed path-int entry drop
  refused; unhashable cwd and non-dict records never raise;
  re-type build to review/ops in the weakening edit refused;
  entering done with weakened record refused.
- Live census (census.py / census.log): source_count 20,
  record shapes files 20, count_outside 0, records invalid
  1 (U4-NAMING-EMPHASIS-AUDIT — cannot be emptied, only
  repaired). Count grew from the builder's 16 as siblings
  landed; shape census unchanged.

## Archive

None new. The builder's named limits are accepted on their
evidence and not re-archived: within a kept entry, log-swap
and exemption-addition remain accepted (reviewer plants
confirm logs-emptied and exempt-everything on an
already-invalid record accept, while logs-emptied on a
currently-valid record refuses by validity monotonicity);
a renamed prose file cannot prove identity from the
recorded path, so replacing its entry refuses by name and
adding beside it is the repair. A recorded bogus claim
(NONE uppercase, non-dict record) carries no strength and
repair/removal accepts — census count_outside 0, no live
input reaches it.

Ravi closes and refills.
