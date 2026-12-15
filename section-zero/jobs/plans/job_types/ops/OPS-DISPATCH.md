---
type_id: OPS-DISPATCH
title: "Fill lanes from the claimable queue to the high-water mark"
group: ops
subgroup: dispatch
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "dispatch", "lanes"]
ready_when: "an approved plan slice exists AND claimable instances exist AND at least one lane is below its high-water mark of claimed minutes"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "lanes paused or no approved plan; a lane is above high-water (refill only under low-water); the oldest unreviewed instance is older than the review-age limit (reviews first)"
inputs: ["claimable queue", "lane capacities and claimed minutes", "approved plan slice"]
output: "one dispatch record: instance -> lane assignments made this pass, with claimed minutes per lane before and after"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the record format gate passes; the other lead spot-checks one lane total against capacity"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.pass", "source=[queue @sha, plan @sha]", "target_files=[plans/hq/plan/<instance_id>-dispatch.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-dispatch.json", "check": "jq -e '(.assignments|length>0) and all(.assignments[]; .instance and .lane and (.estimate_min>0)) and (.lanes|length>0)' plans/hq/plan/<instance_id>-dispatch.json"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# OPS-DISPATCH — Fill lanes from the claimable queue to the high-water mark

## 1. Start
Fill to high-water, refill under low-water. Dependencies and the review-age limit outrank lane hunger.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the claimable queue in dependency order
2. lane claimed minutes
3. the plan slice

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read queue and lane minutes; drop instances whose dependencies are not DONE (2 min).
3. Assign in dependency order until each lane reaches high-water or the queue empties (3 min).
4. Write the dispatch record; run the format check (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every assignment names instance, lane, estimate
- no lane assigned past high-water; no dependency-broken instance assigned

## 5. Report + git stamp
Subject: `<instance_id> lanes filled`
Trailers: `Job-Type: OPS-DISPATCH@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A lane cannot take its next dependency-ready instance: record the blocker by name; never assign around a gate to fill minutes.
