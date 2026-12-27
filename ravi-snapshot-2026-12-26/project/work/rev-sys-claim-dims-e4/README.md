# REV-SYS-CLAIM-DIMS-E4 — verdict: right way

No must-fix. Evidence beside: test-rerun.log, probe-rerun.log,
plants.py, plants.log.

Critical list covered:
- Derived re-runs under cpulock identical to builder modulo the
  cpulock wait line: from OPS `python3 test_claim_dims.py` PASS 409
  FAIL 0 ALL PASS (E1 210, E2 28/17, E6 1536 mutants); builder
  probe.py ALL PASS (census, old orphaned, new forced, complete
  points clean, absent/too-short refused).
- Diff vs builder pre/ confined to the E4 fixture in OPS
  test_claim_dims.py (comment, declared stem edit, points key,
  check wording); claim_dims.py byte-identical to pre/. Known-bad
  first stands: before.log PASS 408 FAIL 1, E4 only.
- Cause verified independently: "RENDER POLICY:" grep hits only
  section_zero_standards/SKILL.md; stem also in worker_ops,
  worker_build, section_zero_unit_upgrade (and
  blender_film_atomic_changes). Fixture was stale against the
  consolidation; gate unchanged. Assertion not weakened: same two
  missed pointer skills forced by name in one problem;
  auto-derivation still covered by E3 (line 199).
- Own plants ALL PASS: all-but-worker_build points still force
  worker_build by name; extra bogus point refused; colon points
  key beside stem edit orphaned by name; hostile edits shapes
  (dict, int prefix, list prefix, string entry) refused by name;
  points wrong shapes (string value, int entry, points not dict)
  fail closed via differ-from-grep / named problem, never silent.
- Named limit accepted on rule-12 evidence, not re-archived:
  auto-derivation greps colon label only; live census re-derived —
  exactly 1 dimensions manifest (U3-DUMP-EXTRAS-2, done, no
  edits/points keys), so no live input reaches it; owner
  SYS-CLAIM-DIMS-POINTER-STEM scheduled depends LOCK-U3.
- Boundary held: report-tier test file only, nothing in front of
  Blender/drafts/delivery, pins/manifests/delivery untouched;
  heavy steps under cpulock. jobsdb check rc 0, OK 1290 jobs,
  only pre-existing residue named.

Archive: 1 dropped (points wrong-shape fails closed via differ,
not named as shape; pre-existing claim_dims behaviour outside
this job's boundary, no live manifest).
