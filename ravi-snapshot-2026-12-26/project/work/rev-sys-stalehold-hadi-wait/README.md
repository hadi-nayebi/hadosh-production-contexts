# REV-SYS-STALEHOLD-HADI-WAIT verdict: right way

No must-fix. Critical list covered on the real product:

- Builder probe re-run from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/probe.py` diff-empty vs probe.log (9 passed, 0 failed; probe-before 5/4 on pre/ copies).
- Enumeration re-run under cpulock from OPS `python3 test_hadi_wait_blocker.py` diff-empty vs test.log: 105 passed, 0 failed, 23 waiting_on shapes x predicate/STALEHOLD/dashboard/jobsdb, transitions, live census, known-bad catalogue.
- Drift consumer re-run under cpulock from OPS `python3 test_drift.py` diff-empty: 22 rules, 44 cases, ALL PASS.
- Live census re-run (census-rerun.log): carriers 1, well-formed 1 (LOCK-U3 held), malformed 0, held 56, hadi_wait_issues 0, STALEHOLD live subjects empty, dashboard waiting-on-hadi 1, LOCK-U3 delivered 7 of depends_on 11. Register grew 1427->1430 since builder census; counts above are the re-run's.
- One predicate: focus.hadi_wait_problems/waiting_on_hadi read by drift_check STALEHOLD, jobsdb write edge + hadi_wait_issues, dashboard register/per-request/purple-square counts (grep-verified; no other waiting_on consumer outside scratch). LOCK-U3 migrated in place, still held, delivered = its 7 DAILY jobs (all done, preview_delivery true), since 2026-12-26T07:33-05:00. Never released.
- jobsdb check rc 0, only pre-existing residue named (timestamp spellings, started_at/kind, finished_at, 2 long jobs); no hadi_wait issues.
- Unseen-spelling census (census.py/census.log from OPS): live waiting_on carriers 1 with exact keys who/since/delivered; synonym wait/await field spellings outside waiting_on/waiting_on_job count_outside 0.
- Reviewer unseen plants (probes.py/probes.log from OPS) through predicate+STALEHOLD+dashboard together: who=hadi-nayebi, capitalised Who/Since/Delivered keys, future since with Z, nested-list delivered, waiting_on=false all refused/fire by name, dashboard 0. Space-separator ISO since accepted (valid ISO form).

Archive (2 rows, lesson folded into worker_ops SYS-STALEHOLD-HADI-WAIT line same hour):
1. delivered naming an unrelated done job, or a superseded job, passes predicate/STALEHOLD/dashboard: the gate proves existence+finished, not that the job put anything in front of Hadi. Live LOCK-U3 names its real 7 DAILY deliveries; no live wrong data, a/b/c absent.
2. since is not bound to the delivery (2020 since with a Dec 26 delivery passes): only past-ISO-with-offset is proved. Live since is the true joined-film delivery time; a/b/c absent.

Named limits accepted on builder evidence: wait with nothing delivered cannot declare the blocker; removing waiting_on and releasing in one edit is Ravi recording the verdict; grandfathered malformed passes unrelated edits but STALEHOLD fires and jobsdb check names it. Sibling failures named by builder (roles/test_roles_fix 110/111 voice-outages template, test_ready_count 32/33 under-review split) not re-run; neither is this job's read.
