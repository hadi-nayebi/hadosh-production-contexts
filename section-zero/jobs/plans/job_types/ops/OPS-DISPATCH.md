---
type_id: OPS-DISPATCH
title: "Fill lanes from the claimable queue to the high-water mark"
group: ops
subgroup: dispatch
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "dispatch", "lanes"]
ready_when: "OPS-PLAN-HOUR produced an approved:true plan slice {approved, instances:[{instance, lane?}]} naming instance ids (path+full sha pinned) AND OPS-INSTANCE-CREATE produced CLAIMABLE instances with lane/default_lane AND at least one lane below low-water in pinned capacity file (paused exactly false, finite 0<=low<=high water marks, finite non-negative review-age fields)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "lanes paused or no approved plan pinned; every lane at or above low-water (refill only under low-water, fill to high-water); oldest unreviewed older than the review-age limit in the capacity file (reviews first)"
inputs: ["approved plan slice @sha (OPS-PLAN-DAY or OPS-PLAN-HOUR output)", "claimable queue: plans/job_instances/ at the pinned sha", "lane capacity file @path+sha pinned at mint: lane names, high/low-water minutes, review-age limit, oldest-unreviewed age and paused flag (the one source ops_checks reads; missing fields refuse)"]
output: "one dispatch record JSON: plan_sha, assignments (instance, lane, estimate_min) joined to the real queue, and per-lane before/after claimed minutes"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks dispatch: approved:true plan only, ids only from instances shape honouring plan-row lane, assignment lane = instance lane/default_lane (missing refuses), paused exactly false, finite review-age, capacity 0<=low<=high, strict JSON (NaN/Infinity/duplicate keys refuse), every below-low lane accounted, positive estimates = instance = catalog type estimate, total queue join (duplicate ids/unparseable/claimed bad estimates refuse), extra keys refuse, scope overlap by shared non-empty values; note lane_totals bound to record after_min, duplicate key lines refuse, exact instance= line r5: queue join parses instance front matter strictly (duplicate YAML keys refuse) and normalizes scope values before overlap; an empty, missing or absent catalog directory refuses instead of skipping the catalog estimate join; the queue join is total over the instances directory (non-.md instance files refuse, a .MD file cannot hide claimed work) and the pick gate refuses frozen:true and claimed_by already set on a CLAIMABLE row; the note duplicate key scan tolerates leading whitespace, so leading-space duplicate plan_sha, blockers and instance lines refuse."
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.pass", "source=[plan slice @full-sha from OPS-PLAN-HOUR, queue sha, capacity file @path+full-sha]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/plan/<instance_id>-dispatch.json, plans/hq/<own_inbox>/<instance_id>-submit.md]", "may_create_paths=[/plan_sha, /assignments, /lanes] for the new dispatch record; target_paths=[]", "resolve={plan_file, plan_sha, capacity_file, capacity_sha, own_inbox} with plan_sha/capacity_sha full-length 64-hex sha256 of the pinned files"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-dispatch.json", "check": "python3 plans/core/jobs/ops_checks.py dispatch plans/hq/plan/<instance_id>-dispatch.json --instances-dir plans/job_instances --plan <plan_file> --plan-sha <plan_sha> --lanes <capacity_file> --capacity-sha <capacity_sha> --catalog plans/job_types"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --contains plan_sha=<plan_sha>,lane_totals=,blockers= --dispatch-record plans/hq/plan/<instance_id>-dispatch.json"}]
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
Fill to high-water, refill only under low-water. Dependencies and the review-age limit outrank lane hunger. Lane names, water marks and the review-age limit live only in the pinned capacity file; this type carries no numbers.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the approved plan slice at its pinned full sha (naming instance ids) and the claimable queue in dependency order
2. the pinned capacity file at its pinned full sha: lanes, high/low-water minutes, review-age limit, oldest-unreviewed age, paused flag

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim-time gate: plan and capacity full sha pins match the files, paused is false, review-age fields present, at least one lane below low-water, oldest unreviewed inside the review-age limit; lanes paused or no plan refuses here (2 min).
3. Assign in dependency order until each receiving lane reaches high-water or the queue empties: only instances named in the plan slice, CLAIMABLE with dependencies DONE, unique and scope-disjoint (empty scope collides unless scope_disjoint declares it; also against already-claimed work), estimate copied from the instance (3 min).
4. Write the dispatch record (plan_sha, assignments, per-lane before/after with before computed from CLAIMED/RUNNING work) and run ops_checks dispatch, which re-joins every assignment to the plan, queue and capacity file; submit note carries exact instance=<instance_id>, plan_sha=, lane_totals=<lane:after_min,...> bound to the record, and blockers= (each key exactly once) (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, dispatch record, submit note); the new record JSON keys stay inside `may_create_paths` (/plan_sha, /assignments, /lanes), `target_paths` empty.
- every assignment is named in the pinned plan slice, exists in the queue, is CLAIMABLE, dependencies DONE, not FROZEN, unique, scope-disjoint (empty scope collides without scope_disjoint); invented, absent-from-plan or duplicate instances refused
- lane in the pinned capacity file, estimate numeric and equal to the instance estimate; string estimates refused
- per lane before_min equals the CLAIMED/RUNNING minutes ops_checks computes, before under low-water, before+assigned equals after, after at or under high-water and not below it while a fitting dependency-ready claimable instance in the plan remains unassigned; negative before/after, paused true, missing review-age fields and short sha pins refused
- r5: strict instance front matter (duplicate YAML keys refuse), scope values normalized before overlap, catalog directory present and non-empty, every file in the instances directory is a .md instance in the join, assigned rows not frozen and claimed_by unset, note key lines counted with leading whitespace tolerated

## 5. Report + git stamp
Subject: `<instance_id> lanes filled`
Trailers: `Job-Type: OPS-DISPATCH@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A lane cannot take its next dependency-ready instance: record the blocker by name; never assign around a gate to fill minutes.
