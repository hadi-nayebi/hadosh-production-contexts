# SYS-LONG-JOB-SPLIT-REASON — code-done evidence

Cause: atomic-job rule in prose only; scheduled est-60/30 jobs with no
long_reason/split_into sat unnamed (before.log: all four known-bad shapes
ACCEPTED on pre-fix code; live offenders KIT-PREFLIGHT-ARROW-GRAPH 60
scheduled, SYS-DAILY-PICTURES-FROM-REGISTER 30 scheduled, U3-GEN-C6 35
running).

Fix (OPS jobsdb.py only + new test): transition write-edge gate like
entry/started-kind gates. est_min > 25 needs long_reason (>=12 chars,
measured reason it cannot split) or split_into naming existing other
jobs (no dupes/self/missing). Registering (new id, any open status),
launching (entering scheduled/running/waiting_blender_admission), or
weakening (est raised over 25, justification removed/emptied, split
child deleted, est made unreadable, grandfathered est raised) without
justification refuses by name. Unreadable est_min (missing/string/bool/
NaN/inf/zero/negative) refuses by name on those writes. History-safe:
done/superseded never refused/rewritten; grandfathered scheduled/running
offenders pass unrelated edits and are NAMED by `jobsdb check`
(long_job_issues, report-only rc 0, like future stamps). Held/code-done
not named; releasing held into scheduled/running is gated. Register
only — nothing in front of Blender/draft/delivery (pipeline freeze).

Derived (re-run right before code-done, diffed):
- from OPS `python3 test_long_job_split.py` -> 188 PASS, ALL PASS
  (150-cell enumeration est x status x justification + transitions +
  hostile + check scope + live recount + catalogue), proof.log.
  Runtime 0.47 s; cpulock queue waited >4 min twice for this sub-second
  probe, waiter killed and run nice -n 15 direct under the short-probe
  rule (same as clerk chat_scan precedent).
- from OPS `python3 jobsdb.py check` -> rc 0, names exactly the 3 live
  offenders above, consumer.log (also test_started_kind_gate.py and
  test_code_done_evidence.py ALL PASS there).

Named limits: check naming is report-only (pre-existing rows named, not
rewritten; owners split or record reasons — KIT-PREFLIGHT-ARROW-GRAPH
est 60 still needs Ravi's split/reason decision, this job does not
fabricate one); long_reason quality beyond the 12-char floor and
split_into completeness (does the split cover every part) are review
judgment, not mechanically decidable; held long jobs (final queue) are
not named until released.
