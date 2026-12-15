---
type_id: OPS-PLAN-HOUR
title: "Plan the next hour of instances from the approved day plan"
group: ops
subgroup: plan
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "plan", "hour"]
ready_when: "OPS-PLAN-DAY is DONE with the Hadi yes recorded (day plan path, sha and verdict ref pinned at mint) AND the queue state and lane capacity file are pinned and readable"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no approved day plan pinned (planning ahead of consent); the hour would plan instances the day plan slice does not name; a lane is mid-kill-diagnosis (diagnose first)"
inputs: ["approved day plan @sha from OPS-PLAN-DAY with Hadi verdict ref", "queue state: plans/job_instances/ plus a queue manifest of instance ids pinned at mint", "lane capacity file @path pinned at mint: per-lane capacity_min and review_reserve_min", "catalog plans/job_types/ASSIGNMENT.md for type validation", "structure standards{} (estimate cap 10 and dependency-first ordering are enforced by ops_checks, not prose)"]
output: "one hour plan JSON: hour slice, day_plan_sha, instances (id, type, lane, estimate_min, depends_on, day_plan_row) sized to pinned lane capacity with review reserve; nothing minted by this job"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks plan-hour validates types against the catalog, lanes and totals against the pinned capacity file with review reserve, dependencies present and acyclic, instances a subset of the day-plan slice, day_plan_sha equal to the source sha, and no instance minted vs the queue manifest; the other lead spot-checks one lane total"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.hour", "source=[day plan @sha + Hadi verdict ref, queue manifest @path, capacity file @path, hour slice]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/plan/<instance_id>-hour.json, plans/hq/<own_inbox>/<instance_id>-submit.md]", "may_create_paths=[/hour, /day_plan_sha, /instances] for the new hour plan; target_paths=[]", "resolve={day_plan_file, day_plan_sha, capacity_file, queue_manifest, hour_slice, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-hour.json", "check": "python3 plans/core/jobs/ops_checks.py plan-hour plans/hq/plan/<instance_id>-hour.json --day-plan <day_plan_file> --day-plan-sha <day_plan_sha> --catalog plans/job_types/ASSIGNMENT.md --lanes <capacity_file> --instances-dir plans/job_instances --queue-manifest <queue_manifest> --hour <hour_slice>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --contains <hour_slice>,<day_plan_sha>"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
reviewed_by: ""
# ----- instance fields (empty in the type) -----
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
---

# OPS-PLAN-HOUR — Plan the next hour of instances from the approved day plan

## 1. Start
Plan the hour, mint nothing. OPS-INSTANCE-CREATE turns this plan into instances; a plan is not production. Capacities, review reserve and the estimate cap are read from the pinned capacity file and enforced by ops_checks.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the approved day plan hour slice at its pinned sha, with the Hadi verdict ref
2. queue state, oldest unreviewed age, the queue manifest, and the pinned capacity file

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim-time gate: day plan file sha matches the pin and the Hadi verdict ref is recorded; no approved day plan refuses here (2 min).
3. Size instances to pinned lane capacity minus review reserve, dependencies first: every instance names a catalog type, a capacity lane, estimate at most 10, depends_on list, and its day_plan_row in the approved slice (3 min).
4. Write the hour plan JSON and run ops_checks plan-hour (catalog, lane totals, dependency acyclicity, day-plan subset, sha pin) (2 min).
5. Prove nothing was minted: ops_checks compares plans/job_instances/ against the pinned queue manifest; name blockers in the submit note with hour and lane totals (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, hour plan, submit note); the new plan JSON keys stay inside `may_create_paths` (/hour, /day_plan_sha, /instances), `target_paths` empty.
- every instance type in the catalog, lane in the pinned capacity file, estimate numeric in (0,10], depends_on present and acyclic
- instances are a subset of the approved day-plan slice (day_plan_row and type match); day_plan_sha equals the pinned source sha
- lane totals fit capacity minus review reserve; nothing minted vs the queue manifest

## 5. Report + git stamp
Subject: `<instance_id> hour planned`
Trailers: `Job-Type: OPS-PLAN-HOUR@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Day plan slice cannot fill the hour without breaking a dependency: plan the shorter hour and name the blocker; never mint around a gate.
