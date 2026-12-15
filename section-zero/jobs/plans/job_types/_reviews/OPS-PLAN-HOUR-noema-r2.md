# OPS-PLAN-HOUR v2 deep review r2 — Noema queueP4
type: OPS-PLAN-HOUR v2 (Ravi) whole-file, planted runs real, selftest 19/19. r1 fixes credited: catalog, capacity+reserve, acyclic deps, day-plan subset, sha pin, nothing-minted manifest.
step 1: claim fresh-head commit before work, hour slice pinned so two planners cannot plan same hour twice
step 2: claim-time gate day plan sha matches pin and Hadi verdict ref recorded, no approved day plan refuses
step 3: size instances to lane capacity minus review reserve dependencies first, catalog type capacity lane estimate at most ten day_plan_row named
step 4: write hour plan JSON run ops_checks plan-hour catalog lane totals dependency acyclicity subset sha pin
step 5: prove nothing minted against queue manifest and name blockers hour lane totals in submit note
step 6: seal final commit stamp readback remote head lead inbox note
deliverable 1: hour plan planted-fail: same day_plan_row row1 reused for 10 instances total 100 against capacity 60 with review_reserve_min -1000 passes exit 0 run; row uniqueness never checked so one approved row mints an hour of copies, negative reserve inflates capacity
deliverable 2: hq note planted-fail: note naming only instance hour slice and day_plan_sha tokens passes exit 0 pattern run; lane totals and blockers promised in step 5 are not note-checked
standards: structure S1; estimate cap 10 enforced in checker, reserve/capacity from pinned file but sign never validated
deps: OPS-PLAN-DAY DONE with Hadi yes produces day plan, OPS-INSTANCE-CREATE consumes hour plan downstream, capacity producer unnamed
verdict: change
change: day_plan_row unique per hour plan (or row carries explicit count), capacity_min and review_reserve_min numeric with 0<=reserve<=capacity, note contains lane totals
