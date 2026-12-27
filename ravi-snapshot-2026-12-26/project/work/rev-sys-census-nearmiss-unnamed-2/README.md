# REV-SYS-CENSUS-NEARMISS-UNNAMED-2 — verdict: right way

No must-fix. Recorded counts/reasons are strength and a
first-recorded census_evidence validates whatever the status.

## Critical list covered

- Real product, re-run: from PROJ
  `python3 work/sys-census-nearmiss-unnamed-2/probe.py`
  (probe-rerun.log) PROBE PASS 53 FAIL 0 over live censuses
  records 9 — diff vs builder probe.log is only the sibling
  U4-EXIT-AUDIT-2 record landing since code-done (8 -> 9).
  Same probe on the pre-fix gate (probe-before-rerun.log):
  PROBE PASS 21 FAIL 32, every shrink/invalidate/reasons-drop/
  first-record plant accepted before, refused after.
- Diff vs pre/ confined to the census gate in OPS jobsdb.py
  (hunks 2840-3236: gate comment, _census_entry_key,
  _census_command_problem, _census_strength_problems,
  census_problems) and its test. Nothing in front of Blender,
  a draft or delivery.
- From OPS `python3 test_census_evidence.py` under cpulock
  (test-rerun.log): ALL PASS, catalogue mutants 120, survivors
  allowed by name 15; diff vs builder test.log is only the new
  live record. Consumer suites on builder logs beside the work.
- Baseline: from OPS `python3 review-method/archive_report.py --check`
  rc 0 (archive-check.log), census near-miss total 4, 0 since
  source fix. jobsdb check: only pre-existing residue.
- Unseen plants (plants.py/plants.log, PASS 6 FAIL 0), shapes
  the builder probe does not contain, all refused by name:
  identity-swap shrink (source+log both changed), count turned
  string '224', count turned bool, huge-int 10**400 count
  shrunk, unhashable source/log first-recorded, unhashable
  identity shrink — no raise anywhere.
- Live census (plants.log): record forms claim-none 4,
  censuses 9, absent 1389, count_outside 0, nondict_entries 0.

## Archive (2 rows, dropped with reason)

- Duplicate unjudged reason multiplicity drop accepted
  (['r1','r1'] -> ['r1']): the reason set is unchanged and no
  consumer reads multiplicity; a/b/c absent.
- Non-dict history census entry cannot be repaired away
  (repair to a clean record refused 'entries may not be
  removed'): safe direction, refuses by name, and the live
  census shows nondict_entries 0 — first-record validation now
  makes the shape unrecordable, so no real input reaches it.

Builder named limits accepted on their evidence (false
source_count attestation at first recording, same-form churn of
an already-invalid record; rule-12 form in the builder README),
not re-archived. SKILL GAP lines still printed (audit-judge-NaN
x4, unseen-spellings x3 since 09:36 baseline) are owned
elsewhere, not this job.

Ravi closes SYS-CENSUS-NEARMISS-UNNAMED-2 and refills.
