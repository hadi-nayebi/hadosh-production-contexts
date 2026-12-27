# REV-OPS-MIX-DECLARED-SHORT — verdict: right way

No must-fix. Critical list covered:

- Real product judged live: `focus.lane_short_declared_state` on the live
  register returns declared_by OPS-LANE-NO-BUSYWORK-1330, since
  2026-12-26T13:30:39-05:00, waiting_on_job LOCK-U3; live `r_mix` video
  finding is severity note naming the declaration, order "No action
  required … do not invent busywork" (plant.log). System lane never
  reads the declaration (diff + probe E).
- Diff vs `.before` copies is exactly the claimed change:
  `focus.lane_short_declared_state` added, `drift_check.r_mix` video
  none-ready branch reads the note only when no slot-blocked chain
  (declared check precedes review-gate note, split order unchanged
  otherwise), permanent `_mix_declared_table` in test_drift.py. No
  dashboard structure, cron or hook body touched.
- Builder probe re-run under cpulock: byte-identical to probe.log
  (probe-rerun.log); before.log shows the declared scenario ordering
  the split on old code. From OPS `python3 test_drift.py` re-run:
  22 rules, 44 cases, ALL PASS (test-rerun.log).
- Own census (census.py/census.log, narrower patterns
  lane_short_declared + "split the next unit", scratch/sync excluded):
  source 15 judged 5 named_unjudged 10 difference 0 count_outside 0.
  Judged live lines: the one predicate in focus.py, its one caller and
  the split order in drift_check.py — no second MIX emitter; dashboard
  renders drift findings (builder census, verified by grep).
- Unseen plants (plant.py/plant.log, 12 plants bad 0, none in builder
  probe/table): lane "Video" case variant and " video" padded refused;
  unhashable waiting_on_job list refused; bool since and naive
  no-offset since refused; Z-suffix past since accepted; reason exactly
  12 chars accepted, padded 11 real chars refused; malformed first
  declaration beside valid second — valid wins; until job delivered
  ghost id refused; waiting who "Hadi" case variant refused. Fail
  direction is always toward the split order, never silence.

Archive (2 rows appended; pre-existing dead target line 427,
SKILLS-UNJUDGED-LINES-1339 done without resolution, is not this job's):
(1) declaring done job with no id yields declared_by None and the note
names None — live register 0/1572 jobs without a str id, a/b/c absent;
(2) r_mix docstring still says a short video lane is never a "no real
video job" excuse, contradicting the declared note — prose no consumer
reads, a/b/c absent. Builder's named limits (predicate proves
well-formed + real Hadi wait, not that no job could be decomposed;
throughput split order is a different trigger, unchanged) accepted on
that evidence, not re-archived.
