---
type_id: OPS-CONDENSE
title: "Condense finished work into lessons, standards and type fixes"
group: ops
subgroup: condense
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: condenser
side_chats: ["condenser"]
filter_tags: ["ops", "condense", "lessons"]
ready_when: "instances reached DONE since the last condense, or a Hadi ruling landed that no standard carries yet"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing finished and no new ruling; the lesson would restate an existing one (add the Applied-by row instead)"
inputs: ["DONE instances since last condense", "new Hadi rulings", "lessons board"]
output: "condensed record: minutes per type vs estimate, lessons added with Applied-by rows, standards updated, type fixes named"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the record format gate passes; a non-maker checks one lesson row exists in the board tables"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.window", "source=[DONE instances @sha, rulings]", "target_files=[plans/hq/plan/<instance_id>-condense.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-condense.md", "check": "bash -c \"grep -Eq '^minutes: .+' plans/hq/plan/<instance_id>-condense.md && grep -Eq '^(lesson|standard|type-fix): .+' plans/hq/plan/<instance_id>-condense.md\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# OPS-CONDENSE — Condense finished work into lessons, standards and type fixes

## 1. Start
What we consolidate stays consolidated: a ruling that lives only in chat is a ruling we will break.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. finished instances and their minutes
2. the lessons board and standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Collect DONE instances; compare minutes with estimates per type (3 min).
3. Write lessons with Applied-by rows in the board tables; fold rulings into standards (4 min).
4. Name type fixes for the next version; write the record (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- minutes vs estimate recorded per type
- every new lesson has its Applied-by row in the table, not an inbox list
- rulings carried by a standard or named as owed

## 5. Report + git stamp
Subject: `<instance_id> work condensed`
Trailers: `Job-Type: OPS-CONDENSE@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A mistake class recurred: condense is not the fix; mint REV-GATE-BUILD for it and name it here.
