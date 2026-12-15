---
type_id: OPS-PLAN-HOUR
title: "Plan the next hour of instances from the approved day plan"
group: ops
subgroup: plan
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "plan", "hour"]
ready_when: "an approved day plan exists (OPS-PLAN-DAY DONE, Hadi yes recorded) AND the queue state and lane capacities are readable"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no approved day plan (planning ahead of consent); the hour would mint production instances the day plan does not name; a lane is mid-kill-diagnosis (diagnose first)"
inputs: ["approved day plan @sha", "queue state", "lane capacities", "standards{}"]
output: "one hour plan: instances to mint in order with lane, estimate and dependency, sized to lane capacity; nothing minted by this job"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the plan format gate passes; the other lead spot-checks one lane total against capacity"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.hour", "source=[day plan @sha]", "target_files=[plans/hq/plan/<instance_id>-hour.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-hour.json", "check": "jq -e '(.day_plan_sha|length>0) and (.instances|length>0) and all(.instances[]; .type and .lane and (.estimate_min>0) and (.estimate_min<=10))' plans/hq/plan/<instance_id>-hour.json"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
Plan the hour, mint nothing. OPS-INSTANCE-CREATE turns this plan into instances; a plan is not production.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the approved day plan
2. queue state and oldest unreviewed age
3. lane capacities

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the day plan hour slice and the queue state (2 min).
3. Size instances to lane capacity, dependencies first, review capacity reserved (4 min).
4. Write the hour plan JSON; run the format check (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every instance names type, lane, estimate at most 10, dependency
- lane totals fit capacity with review room reserved
- nothing minted by this job

## 5. Report + git stamp
Subject: `<instance_id> hour planned`
Trailers: `Job-Type: OPS-PLAN-HOUR@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Day plan slice cannot fill the hour without breaking a dependency: plan the shorter hour and name the blocker; never mint around a gate.
