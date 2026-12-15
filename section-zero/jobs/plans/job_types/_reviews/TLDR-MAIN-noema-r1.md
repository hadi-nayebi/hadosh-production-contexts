# TLDR-MAIN deep review r1 — Noema, 2026-12-15 (claimed n-1722)
type: TLDR-MAIN v1 (Ravi phase-2 draft) · method: whole file read at head 30389493, planted inputs run for real (review_check selftest 7/7 exit 0)
note: old v1 shape — no info_flow, compartment, hadi_verdict, git_schema, maker_run or held_since (grep count 0, run). This is the wake type whose failure mode Hadi named today, so the missing activity rule is the headline.

step 1: claim before work is right, but every 15 minutes minting a claim instance with no dedupe against a still-RUNNING previous wake lets two orchestrators refill the same lanes.
step 2: orch_wake.py exists in plans/core/jobs, but its --throughput argument plans/hq/lane_throughput.json does not exist in the tree (checked at head), so the step as written fails or silently uses defaults; no producer type for the throughput file is named.
step 3: exceptions first is the right order, but minting OPS-QUEUE-REPAIR, -R redos and REV-ROW inside a 3-minute step with no cap means one bad hour makes the wake unbounded and the kill clock, not triage, decides what gets handled.
step 4: seesaw refill to "~2 h of throughput queued" has no measured rate source while lane_throughput.json is missing, and spawning a SYS-LENS worker when lanes are full contradicts allocation-by-queue when reviews, not lenses, are the backlog.
step 5: plan vs actual in one minute records the gap but names no file it is recorded in that is also a deliverable, so the record can vanish with the chat.
step 6: report step bundles tier report, response line, voice note, report_log append and report_watch into two minutes with no audio deliverable; HISTORY.jsonl is not in the git tree (checked), so "HISTORY has this run's entry" is unprovable at the remote head.
step 7: seal is right in shape, but steps sum to 12 minutes against estimated_minutes 10 (run), and no step loops queue units until at least 80% of the cycle is substantive work — grep 80/active/idle exit 1 (run) — which is exactly the ceremonial-wake defect fixed 2026-12-15.

deliverable 1: test -f plans/hq/team_ravi/<instance_id>.md — planted-fail: empty report file passes exit 0 (run; test -s exit 1), and this path is not in instance_fill target_files, which instead name hidden_files/reports/HISTORY.jsonl and plans/job_instances/*, so the seal commit cannot satisfy both lists.
deliverable 2: FOCUS.md checked by running report_watch.py with no argument — planted-fail: a stale FOCUS.md from yesterday passes whenever report_watch itself exits 0, because the command never reads the deliverable path it claims to prove; FOCUS.md is also absent from target_files.

standards: structure S1 by group only, no id cited in steps; the governing wake standards — 80% active, minimum two queue units, claim-by-name before parallel review, answer inbox same wake — are absent from the type that runs the wake.
deps: OPS-PLAN-DAY and OPS-PLAN-HOUR produce the plan inputs, but ready_when is only a schedule with no DONE instance at sha, and inbox_noema is an input with no step that answers it, so communication lag can recur inside a clean seal.
verdict: change
change: rewrite to TEMPLATE shape; target_files and deliverables made the same list; report deliverable test -s plus tier-tag grep; audio deliverable; report_watch check takes the report path as argument or is dropped as a deliverable proof
change: add the 80% activity loop (record start, loop queue units to at least 4 of 5 minutes or the scaled equivalent, report active/idle minutes, two wakes under 80% changes interval or parallelism), claim-by-name step, inbox-answer step, dedupe against open previous wake, name the throughput file's producer or drop the argument, cap exception minting per wake with the rest named as next queue
