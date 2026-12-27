# SYS-STALEHOLD-HADI-WAIT evidence

Cause: LOCK-U3 held with every depends_on done and the prose string
waiting_on "hadi" as its only blocker record. STALEHOLD could not
name that blocker, so it fired every dashboard ordering the lock
released unseen or re-held behind a fake job; the dashboard counted
waiting-on-Hadi by a status spelling no job carries, so the wait
counted nowhere.

Fix: waiting_on is now the structured blocker
{"who": "hadi", "since": ISO with offset, "delivered": [job ids
already delivered to Hadi]}. One predicate, focus.hadi_wait_problems
/ focus.waiting_on_hadi, is read by drift STALEHOLD (silent only for
the well-formed blocker, malformed fires by name), the jobsdb write
edge (registering or editing into a malformed blocker refuses by
name; entering running or code-done while waiting refuses;
grandfathered malformed values pass unrelated edits and are named
by jobsdb check), and dashboard counting (register totals,
per-request counts and the purple square). The delivered list must
name at least one register job already done or superseded: that
delivery is the evidence the wait is real, never an empty
declaration quieting the finding. LOCK-U3 was migrated in place,
still held, never released: delivered names its daily jobs and
since is the joined-film delivery time.

Known-bad first, same probe against pre-fix copies in pre/ and live
code, from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/probe.py`:
probe-before.log 5 passed, 4 failed (structured wait still fired,
dashboard counted 0, prose edit and entering running accepted);
probe.log 9 passed, 0 failed; probe-rerun.log diff-empty.

Enumeration, from OPS `python3 test_hadi_wait_blocker.py`: test.log
105 passed, 0 failed over 23 waiting_on shapes judged by predicate,
STALEHOLD, dashboard count and jobsdb registration together, plus
transitions, the live census and the known-bad catalogue (every
waiting_on mutant fails; id/status survivors allowed by name as
other gates' reads). test-rerun.log diff-empty. The test is
classified report tier in kit/ci.py and kit/CI-TIERS.md in this job;
from PROJ `python3 kit/test_ci_tiers.py` ALL PASS
(test-ci-tiers.log).

Consumers: from OPS `python3 test_drift.py` ALL PASS
(test-drift.log, new STALEHOLD cells: structured silent, prose and
malformed fire); from OPS `python3 test_corrective_wait_unblock.py`
ALL PASS (its live lock census now reads the structured predicate);
from OPS `python3 jobsdb.py check` OK (jobsdb-check.log, only
pre-existing long-job residue named). roles/test_roles_fix.py
110/111 PASS: the one failure is an unclassified voice-outages
order template from a sibling job, and stale is empty, so the new
STALEHOLD order wording is classified. test_ready_count.py 32/33:
the one failure is the under-review stage split (review 0,
under_review 1 in constraint_panel stages), a sibling change this
job did not touch; its waiting_on cells pass, including malformed
prose still never ready.

Live census, from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/census.py`
(census.log): waiting_on carriers 1, well-formed waits 1
(LOCK-U3 held), malformed waits 0, held jobs 56, hadi_wait_issues
0, STALEHOLD live subjects empty, dashboard waiting-on-hadi 1,
LOCK-U3 delivered 7 of depends_on 11.

Named limits: a Hadi decision wait with nothing delivered yet
cannot declare the blocker (delivered must name a finished delivery
job); such a job stays held behind its depends_on or trigger until
the question is delivered, because an empty delivered list would
quiet STALEHOLD with no evidence. Removing waiting_on and releasing
in one edit is allowed by design: that is Ravi recording Hadi's
verdict, and readiness/launch orders then judge the job normally.
A grandfathered malformed waiting_on passes unrelated edits
(transition gate, house pattern) but STALEHOLD fires on it and
jobsdb check names it, so it cannot sit silent. No Blender, film,
pins or delivery touched; LOCK-U3 was not released.
