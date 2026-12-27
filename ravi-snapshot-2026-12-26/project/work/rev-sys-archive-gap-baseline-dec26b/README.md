# REV-SYS-ARCHIVE-GAP-BASELINE-DEC26B — verdict: right way

Critical list covered:
- Real product: live worker_build rules 1/4/8/11 carry the three source
  fixes; live gap-baselines.json carries the three census-bound baselines
  (t 2026-12-26T08:06:28-05:00, count_at_fix 8/3/3, fix_job this job).
  Diff vs builder pre/ confined to exactly those four skill lines and
  three baseline entries (diff run by reviewer).
- Known-bad first stands: before.log three SKILL GAP lines at 175 items;
  census FAIL rc 1 after skill fixes, before baselines (builder README).
- Derived re-runs (derived-rerun.log): census CENSUS PASS bound=True x3;
  archive_report --check rc 0, zero SKILL GAP, GAP BASELINE 8/3/3 0 since.
  Archive grew 175 -> 176 -> 177 during review (concurrent archive rows);
  gap/baseline lines identical to after.log.
- Builder probe re-run PROBE PASS 8/8. Consumers test_archive_report
  re-run under cpulock (81.3 s queue measured): FAILURES none, 65 mutants,
  identical to consumers.log modulo the cpulock wait line.
- Own plants (plants.py/log): variant-spelling rows after fix re-fire the
  gap (canonical merge); backdated baseline (t 2026-12-20, count 0)
  re-fires seen 8 since; string count_at_fix refused by name.
- Named limits accepted on rule-12 evidence, not re-archived (baseline
  cannot prove behaviour, re-fire is the proof; unjudged skill lines join
  SKILLS-UNJUDGED-LINES-2355).

Archive: 1 row, --check rc 0 — archive_report.py accepts a future-dated
baseline t (2099: GAP BASELINE 0 since, rc 0), hiding that key's gap.
Mechanism predates this job, all 5 live baselines past t; disposition job
SYS-ARCHIVE-BASELINE-FUTURE-T (depends LOCK-U3, between units).
