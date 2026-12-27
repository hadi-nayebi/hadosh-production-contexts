# SYS-FINISHED-AT-ON-DONE — evidence

Job: jobsdb refuses a job entering done without a valid finished_at
(auto-stamp at the done transition if absent, named in the write),
same structural form as SYS-STARTED-KIND-AT-LAUNCH. Register logic
only, report-tier, pipeline freeze held: nothing in front of Blender,
drafts or delivery; chunk pins/manifests/delivery untouched.

## Cause (measured)

Process review window 03:39–05:39 Dec 26: 20/50 done jobs started
in-window carried no finished_at (10 video incl. DAILY-U3-C4/C5), so
throughput video_done 17 counted timestamped reviews and missed the
builds; video_per_h read 8.5 vs 13.0 and the flat-2 order aimed at
review lead time. Live census at job start (05:54 EST, re-derived):
942 done, 249 with no truthy finish field; window recount 51 done
started in-window, 21 with no finished_at field (one more unstamped
close landed after the 05:39 census). Consumer:
throughput.t_finish reads finished_at|finished|closed_at, first
truthy wins; missing/garbage windows the job nowhere, unnamed.

## Known-bad first (before.log)

Pre-fix jobsdb (copy: jobsdb-before.py): entering done with
finished_at missing / garbage / pre-existing future all ACCEPTED,
missing stayed missing. Valid accepted.

## Change (OPS jobsdb.py + new test + CI classification)

- `stamp_finished_at(before, d)` runs in update() after normalize(),
  before every gate: a job entering done from an existing open
  status (any status change into done, applied->done included) with
  no finish instant is auto-stamped finished_at = write instant
  (America/New_York ISO), named in the write by
  `finished_at_source="auto-stamp: done transition
  (SYS-FINISHED-AT-ON-DONE)"`; a closed_at-only finish stamps
  finished_at at the closed_at instant, source names closed_at.
  A new job registered straight into done with no finish refuses by
  name: no transition instant exists, stamping a possibly historical
  import now would window it wrong (and would have silently
  satisfied the verdict-timestamp gate for new reviews — measured:
  test_verdict_per_job 5 failures before this narrowing, back to
  its 2 pre-existing after).
- `finished_at_problems` gate: entering done with garbage in either
  finished spelling, disagreeing spellings, a first-truthy value
  outside the sane bounds, or a finish >5 min in the future
  (FUTURE_SKEW_S; pre-existing future is history for the future-stamp
  gate but not a valid finish here) refuses by name — a
  recorded-but-wrong stamp is fixed explicitly, never auto-overwritten.
- Monotonic: a done job may not lose its valid finished_at; an
  auto-stamped finished_at may not be hand-moved while its source
  marker still claims the auto-stamp (update/remove the marker in
  the same edit to correct it). Delete+re-add in one edit cannot
  shed the stamp.
- History-safe: legacy done rows without a valid finish pass
  unrelated edits, are named by `jobsdb check`
  (finished_at_issues, report-only), never rewritten.
  scheduled/code-done registration stays open without a finish.
- `_finish_time` huge-int overflow now returns None (fail closed)
  instead of raising OverflowError (closed_at=10**400 crashed it).
- New test classified report-tier in the same job: kit/ci.py CHECKS
  + TIERS + kit/CI-TIERS.md row (`finished-at-on-done`).

## Proof

From OPS `python3 test_finished_at_on_done.py` (under cpulock):
**105 PASS, ALL PASS** (probe.log; first run probe-rerun.log caught
the sibling held-reason gate in one fixture and the False shape,
both fixed in the test/gate reading). Enumeration prev-status
{new,scheduled,held,waiting,running,code-done,superseded} x
finished_at {present,missing,garbage,future} + 25 value shapes +
weakening/marker/legacy + known-bad catalogue assert_all_fail
(31 mutants) + live issues == independent recount (253 of 946 done
without valid finished_at at probe time; census.py/census.log
re-derives the live count and the 03:39–05:39 window).

Consumers (probe-rerun.log, probe-final.log, probe-final2.log):
test_code_done_evidence, test_code_done_review_entry,
test_future_timestamp_gate, test_timestamp_order_gate rc 0;
kit/test_ci_tiers.py ALL PASS. test_verdict_per_job back to its 2
pre-existing failures (future-stamp gate refusing garbage spellings
the verdict test expects accepted; verdict-per-job.log) after the
new-done narrowing above. test_started_kind_gate and
test_long_job_split failures in probe-rerun.log are the sibling
SYS-DEAD-WORKER-HELD-STATE hold-reason gate (<12 chars) breaking
their 'probe hold' fixtures, not this change (failure text names
the hold reason). `python3 jobsdb.py check` rc 0, names the 253
legacy done rows (check.log).

## Named limits

- A hand-written finished_at_source claiming an auto-stamp on a
  hand stamp is not detectable; the marker is provenance naming,
  not proof.
- A finish within the 5-minute future skew passes (clock-skew
  allowance shared with the future-stamp gate).
- Valid finished_at beside garbage closed_at passes: the consumer
  reads finished_at first; the order gate/check name the pair when
  touched/pre-existing.
- Deleting a done job outright in its own edit is not judged here
  (history erasure is other gates' scope); re-adding it done
  auto-stamps or refuses, so no unstamped done row results.
- Legacy 249 done rows stay unstamped until/unless corrected;
  throughput windows over history still miss them (check names them).
