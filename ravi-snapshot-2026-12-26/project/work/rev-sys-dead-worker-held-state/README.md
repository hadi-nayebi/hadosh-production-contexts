# REV-SYS-DEAD-WORKER-HELD-STATE — verdict: right way

Critical list covered:
- Derived re-runs under cpulock identical to builder: from OPS
  `python3 test_dead_worker_held_state.py` 84 checks ALL PASS (live
  held 57, running 7; builder probe-rerun.log head identical, then
  after.py output appended); from OPS `python3 test_drift.py` 22
  rules 44 cases ALL PASS; from PROJ `python3 kit/test_ci_tiers.py`
  ALL PASS (dead-worker-held-state report-tier in ci.py CHECKS+TIERS
  and CI-TIERS.md).
- Diff vs pre/ confined to focus.py predicates, jobsdb.validate held
  refusal, drift r_vocab+r_dead_worker+context workers load,
  dashboard.jobs_diag naming (jobsdb also carries sibling
  SYS-FINISHED-AT-ON-DONE). One predicate each across
  jobsdb/drift/dashboard. Report-tier, freeze held, pins/manifests/
  delivery untouched, no Blender.
- Live census: held 57 (hold 52, held_reason 4, held_reason+
  hold_reason 1), min stripped reason 12, problems []; workers.json
  1067 entries, statuses done/running only, ids 8-char.
- Own plants: hold_reason-only refuses by name; valid+whitespace
  second reason named; dict reason named no crash; done entry named;
  short/upper id, empty/bool status, empty list silent (absent
  evidence); done+running duplicate running wins; drift malformed
  container named DEADWORKER.

Archive (2 rows, archive_report --check rc 0): hold_reason third
spelling ignored beside held_reason (live 2 rows, no consumer reads
it) owner SYS-HOLD-REASON-SPELLING depends LOCK-U3; 'Running' capital
named dead + empty-list silence dropped (live census, named limit).
Named limits stand: reason content is review judgment; dead-worker
evidence is workers.json as of last dashboard run.
