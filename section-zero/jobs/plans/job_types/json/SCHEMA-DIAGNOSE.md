---
type_id: SCHEMA-DIAGNOSE
title: "Name the exact schema gap behind a checker refusal or a missing field"
group: json
subgroup: schema
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "schema", "diagnose"]
ready_when: "a concrete symptom exists: a checker refusal, a field a type needs that the schema lacks, or two types disagreeing on one path"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no named symptom (speculative schema work); the fix is already diagnosed (that is SCHEMA-CHANGE)"
inputs: ["the symptom verbatim (refusal text / missing path / disagreeing types)", "compartments schema + checker source @sha", "the type files that touch the path"]
output: "one diagnosis note: exact step and cause, the smallest schema change that makes the symptom impossible, every type/file it touches, and what stays unchanged"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "a non-maker reproduces the symptom from the note alone and confirms the proposed change is the smallest one that removes it"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[symptom, checker source @sha, touching type files @sha]", "target_files=[plans/hq/schema/<instance_id>-diagnosis.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/schema/<instance_id>-diagnosis.md", "check": "bash -c \"for h in symptom cause smallest-change touched planted-test instance-count cost; do grep -q ^\\$h: plans/hq/schema/<instance_id>-diagnosis.md || exit 1; done\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# SCHEMA-DIAGNOSE — Name the exact schema gap behind a checker refusal or a missing field

## 1. Start
Diagnose before fixing: this job changes no schema and no JSON. Its output is the input SCHEMA-CHANGE is minted from.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the checker code path that produced the symptom
2. every type whose deliverables name the path

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record the fresh head sha; reproduce the symptom with the named command and fixture, capturing the exact refusal text (3 min).
3. Trace to the exact step/field against standards S1/S3; name the cause in one line (3 min).
4. Write the smallest change + touched list + planted test SCHEMA-CHANGE must add, with instance count and cost estimate (3 min).
5. Run the checks; hand to the lead (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- note carries symptom:, cause:, smallest-change:, touched:, planted-test:, instance-count: and cost:
- no schema or JSON file changed by this instance (target_paths empty by design)
- instance count and cost feed SCHEMA-CHANGE ready_when

## 5. Report + git stamp
Subject: `<instance_id> schema diagnosed`
Trailers: `Job-Type: SCHEMA-DIAGNOSE@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- cause is in a type, not the schema: say so; the fix is a type edit, no SCHEMA-CHANGE minted.
