# SYS-CENSUS-NEARMISS-UNNAMED-2

Redo of the census evidence gate after the review shortcut:
monotonicity was judged on entry identity (source+log) only, so a
recorded censuses record could shrink, invalidate in place or drop
its unjudged reasons in a non-entering edit, and a first
census_evidence record added to a history job never validated.

## Known-bad first

From PROJ `python3 work/sys-census-nearmiss-unnamed-2/probe.py`
with CENSUS_PROBE_OPS pointing at pre/ (probe-before.log):
PROBE PASS 19 FAIL 28 -- shrink source/judged/named, residue
invalidate, reasons dropped/replaced, count/cwd turned bogus,
first-record invalid on every status, new-born invalid, and every
live censuses record shrunk or first-recorded as residue were all
accepted by the pre-fix gate. Live censuses records: 7.

## Fix

OPS jobsdb.py census gate only (diff vs pre/ confined to the census
gate and its test):

- Recorded counts/reasons are strength: a matched entry (same
  source+log) may not shrink source_count, judged_count or
  named_unjudged_count, turn a recorded count bogus, drop a
  recorded unjudged reason, or turn a well-formed cwd/command
  bogus -- judged on the recorded values whatever the log files
  now say. A count/reason already bogus records no strength, so
  repair of an invalid record stays allowed.
- Validity monotonicity is independent of the shape branch (the
  elif was unreachable for censuses records): a valid recorded
  record's after-state stays valid.
- A record validates when first recorded whatever the status:
  history job with no record, new-born job, first record of a new
  form over a claim-none/bogus record, and each entry first
  recorded in an edit (a duplicate of a recorded entry refuses by
  name). Same-form repair of an invalid record and history with
  no record still pass unrelated edits.

## Proof

From PROJ `python3 work/sys-census-nearmiss-unnamed-2/probe.py`
(probe.log): PROBE PASS 50 FAIL 0, live censuses records: 8
replayed unchanged (accepted), shrunk (refused) and
first-recorded as residue (refused).
From OPS `python3 test_census_evidence.py` (test.log): ALL PASS,
catalogue mutants: 120, survivors allowed by name: 15.
Consumer gate suites pass beside it (test_code_done_evidence.py.log,
test_prose_count_evidence.py.log,
test_review_spelling_evidence.py.log).
From OPS `python3 review-method/archive_report.py --check`
(archive-check.log): census near-miss total 4, 0 since source fix.
From OPS `python3 jobsdb.py check` (jobsdb-check.log): OK, only
pre-existing residue named not rewritten.

## Named limits

- Source/command/reasons remain attestations review re-derives;
  the gate binds counts, reasons-as-recorded and the log. A false
  source_count under a full-source name at first recording is a
  false attestation (same direction as claim none; no downstream
  consumer reads the counts). Disposition: dropped-with-reason,
  as accepted on the first round.
- Same-form churn of an already-invalid record (bogus claim to a
  different bogus claim) records no strength and passes; the
  live census above shows every live record is claim-none or
  censuses form, so no real input reaches it. Disposition:
  dropped-with-reason.
