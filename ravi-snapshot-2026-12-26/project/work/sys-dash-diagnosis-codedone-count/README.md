# SYS-DASH-DIAGNOSIS-CODEDONE-COUNT

Dashboard diagnosis said "Register says 5 jobs running but only 1
workers run" while the register at picture time held 0 running and
5 code-done (Dec 26 2026, 10:27 dashboard).

Cause: `dashboard.jobs_diag` counted every status-running job
against the running-worker count, including jobs whose worker had
already finished -- code-done in reality, register mark lagging.
Those jobs are already named one by one by the dead-worker lines in
the same diagnosis, so the count line double-alarmed with numbers
reading finished work as running. Code-done jobs themselves never
counted; the lagging status-running marks did.

Fix (`hidden_files/ops/dashboard.py`, diagnosis only, picture
structure and order text unchanged): the count excludes code-done
jobs and finished-worker jobs (the one `focus.dead_worker_jobs`
predicate, computed once and reused for the named lines). A truly
running job with no live worker recorded still counts and still
flags. Malformed register/worker entries are never counted and
never crash the diagnosis (the hostile probe crashed before).

Known-bad first (`probe.py`, `probe-before.log`): probe-before
4 passed, 2 failed -- the 10:27 shape printed the exact false line
and hostile shapes raised AttributeError. After the fix
(`probe.log`): 6 passed, 0 failed, re-run diff-empty. Cases:
code-done-only register silent; finished-worker jobs excluded with
4 dead-worker lines naming them; truly running with no live worker
flags "3 jobs running"; reference running-plus-live-worker clean;
hostile shapes silent.

Permanent cases added to `test_dead_worker_held_state.py`
(already CI-classified): 89 checks, ALL PASS
(`test-dead-worker.log`). Consumers: `test_dash_panels_agree.py`
ALL PASS, `test_dash_problem_stale.py` 30/30 PASS,
`roles/test_roles_fix.py` 110/111 PASS -- the one failure is the
pre-existing unclassified voice-outages order template, named in
prior reports, not this change (order text here unchanged).
`jobsdb.py check`: OK, only pre-existing residue.

Live census (`census.py`, `census.log`): count_lines 0 and
dead_lines 0 on the live register at run time.

Named limits: a running job whose worker is absent from
workers.json (just launched, not yet recorded) still counts toward
the mismatch -- absence is no evidence, the dead-worker doctrine;
the +1 coordinator slack is unchanged. Snapshot skew between
workers.json and the register can still move the count by the
slack, but finished work can no longer read as running.

No Blender, film, pins or delivery touched.
