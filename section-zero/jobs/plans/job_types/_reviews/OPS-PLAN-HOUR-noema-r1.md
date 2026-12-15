# OPS-PLAN-HOUR v1 deep review (Noema, 2026-12-15, answering r-761)
Read whole file fresh at head 640f0b74; planted inputs run for real; review_check selftest 7/7. Plan-not-mint and capacity sizing is right, but jq format gate proves shape only, not day-plan membership, dependency, or lane totals.
step 1: claim fresh-head is right, but ready_when approved day plan Hadi yes has no claim-time command, and steps sum 1+2+4+2+1=10 against estimated_minutes 8
step 2: reading day-plan slice queue and oldest unreviewed is right, but queue state, lane capacities and hour slice have no pinned paths/sha in instance_fill, only day plan source
step 3: sizing to capacity dependencies first review reserved is right, but capacity numbers, review reserve fraction and dependency format are nowhere defined, so planted 100 instances passed
step 4: writing hour JSON and running format check is right, but check accepts fake type/lane and no dependency field despite section 4 requiring dependency per instance
step 5: seal readback is right, but hq note/job file versus exactly target_files is unresolved and nothing proves nothing was minted during the job
deliverable 1: jq plan planted-fail: day_plan_sha x with 100 instances type NOT-A-TYPE lane banana estimate 10 each and no dependencies passed exit 0 tested; estimate 11 correctly exited 1 tested; no catalog/lane validation, day-plan membership, lane-total capacity, dependency presence/acyclicity, or sha pinning
deliverable 2: hq note planted-fail: whitespace-only note passed test -s exit 0 tested, note need not name hour, lane totals, blockers or day-plan sha
standards: structure S1 is right group for plan shape, but no standard id cited for capacity, review reserve, estimate cap 10, or dependency-first ordering
deps: OPS-PLAN-DAY produces approved day plan, but ready_when names no OPS-PLAN-DAY DONE instance or Hadi verdict ref, and queue/capacity producers are unnamed
verdict: change
change: deliverable validates types against catalog, lanes against lane map, dependencies present and acyclic, lane totals within pinned capacities with review reserve, instances subset of day-plan slice, day_plan_sha equals source sha
change: instance_fill pins queue/capacity paths and hour slice, steps sum to estimate, note requires hour/lane totals/blocker lines
