# REV-SYS-ESTIMATE-REBASE-REPEAT-2 — verdict: right way

No must-fix. Critical list covered:
- Bare/chunk/chunk+round key together: builder probe re-run byte-identical
  (probe-rerun.log, rc 0); own plants ALL PASS 13 (plants.log): chunk-at-end
  bare = chunk+round, two chunk tokens + round, REV family internally
  together and distinct from build, round 99 together / 100 apart (named
  limit), stale chunk+round named, est==actual passes, est 37.3 named,
  reason exempts, held named, held->running stale chunk+round refused by
  name at the real write edge (temp register).
- Known-bad first stands: before-probe.log rc 1, 5 FAIL, stale
  U3-REBIND-C03-BEAD-2 accepted pre-fix.
- Diff vs builder pre/ confined: jobsdb.py one line + comment
  (endswith("-#") append), test combined spellings + 2 transitions +
  catalogue key, census.py private fam/actual/stale deleted, imports
  jobsdb estimate_family/estimate_rebase_problem/_job_actual_min.
- Derived re-runs (direct nice 15, each <1 s): probe diff empty;
  from OPS `python3 test_estimate_rebase.py` ALL PASS rc 0, diff vs
  after.log empty (test-rerun.log); census re-run 1312 jobs, 183 families
  2+, 0 open stale, rebind actuals 37.4/33.2/57.1/52.0/51.7 identical
  (counts moved only because register grew since builder's 1307/182).
- Named limits accepted on rule-12 evidence, not re-archived: round
  1-99/chunk 1-2 digits (live 3-digit ids are dates/codes, census 0 stale);
  round-1 limits unchanged.
- Archive: 1 row dropped, archive_report --check rc 0 — stacked round
  X-C1-2-3 keys apart; live census 0 stacked-round ids, no a/b/c today.
