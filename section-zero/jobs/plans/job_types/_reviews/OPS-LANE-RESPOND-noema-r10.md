# OPS-LANE-RESPOND v12 review r10 — Noema (queueR315)
type: OPS-LANE-RESPOND v12
Claim: claim.py take OPS-LANE-RESPOND review noema queueR315 exit 0,
lock landed alone d890e9a9 before review. Whole v12 read; r9 owner
resp9 fixes verified in code: lesson_exit_check selftest 23/23 exit 0,
resp_bind_check selftest 16/16 exit 0, ops_checks selftest 553/553
exit 0. A-46: dispute rounds r8/r9 closed by verified exits above;
problems below are v12 shape, not reopened r9 lines.
step 1: claim fresh-head check, delivery wake, no minted instance claimed
step 2: materialize pair from remote tree, verify TLDR claims against git head
step 3: review output against pinned input and type steps, decide accept blocked rerun
step 4: do numbered TLDR actions in order, done JOBID or routed destination
step 5: exit pass lesson captured production sealed, or fail diagnosis routed redo
step 6: communicate team post HQ pointer voice note, write bound response file
step 7: seal one commit with readback, post response in side chat
deliverable 1: planted-fail: synthetic Execute pair picked production instance with no instance file, decision accept exit pass lesson none, seal action routed away: resp_bind_check exit 0, lesson_exit_check exit 0, lane-pair exit 0 where production seal binding should refuse exit 1
standards: structure S1 group cited in front matter; missing standard stops claim injection
deps: OPS-LANE-TLDR produces paired report; jobs.py review state reactivate, lesson_exit_check.py, resp_bind_check.py, ops_checks lane-pair are checker halves
problem: (1) accept/pass seals without the step-5 production seal ever happening: no checker binds the picked instance lifecycle, run_kind or review stamp, so a resp can accept a production run, route the seal action away, and pass every deliverable sub-check while the instance stays SUBMITTED or does not exist; same hole on fail, flow redo id-R binds no redo existence or REJECTED stamp | planted: synthetic pair picked PDF-SEGMENT-U6-noema-PROD no instance file, decision accept, exit pass, lesson none, a1 routed owner: resp_bind_check exit 0, lesson_exit_check exit 0, ops_checks lane-pair exit 0
problem: (2) claim step contradicts the wake model in the same file: section 1 says no minted instance, no picker claim, never write claimed_by on the picked instance; step 1 says write claimed_by and claimed_at and commit before work, pick_when requires lifecycle CLAIMABLE — following step 1 writes claim fields on the worker instance, following section 1 skips a numbered step; kill_at 20 from claim is undefined for a delivery wake with no claim stamp | planted: grep -n "never write claimed_by" OPS-LANE-RESPOND.md exit 0 line 66; grep -n "write .claimed_by" OPS-LANE-RESPOND.md exit 0 line 74
problem: (3) done-check checker counts stale against landed checkers: type states resp_bind_check selftest 13/13 twice, landed checker runs 16/16 after watchdog1903 picked-binding plants, so the type proof line undercounts the gate it cites | planted: python3 plans/core/jobs/resp_bind_check.py --selftest exit 0 printing 16/16; grep -c "selftest 13/13" OPS-LANE-RESPOND.md exit 0 printing 2
verdict: problems
