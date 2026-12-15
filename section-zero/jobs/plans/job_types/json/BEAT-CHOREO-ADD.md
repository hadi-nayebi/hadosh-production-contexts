---
type_id: BEAT-CHOREO-ADD
title: "Add one motion, pulse or camera item anchored to a word"
group: json
subgroup: visual-line-asset-ready
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; lanes.yaml maps it to each lead's side chats
filter_tags: ["json", "visual-line", "beat", "choreo", "atomic", "asset-ready"]
ready_when: "beat has its visual elements placed and audio words present"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "target element not on the beat; no word anchor available; motion already defined for this element and word"
inputs: ["unit file at sha", "approved unit PDF (motion intent)", "standards groups: visual, structure"]
output: "one choreography item on the beat: target element, motion/pulse/camera kind, word anchor + named offset, duration from a named standard"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker: check_all exit 0; anchor word exists in the beat transcript; duration/offset name a standard, never a bare number copied from another beat"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.beat", "target_files=[<unit file>]", "target_paths=[/beats/<n>/choreo/<m>]", "source=[unit PDF @sha, unit file @sha]"]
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
done_at: ""
own_minutes: ""
attempts: 0
---

# BEAT-CHOREO-ADD — Add one motion, pulse or camera item anchored to a word

## 1. Start
Add exactly one motion, pulse or camera item to one beat, anchored to a spoken word. Choreography is a decision in JSON; the compiler renders it, the asset never carries it.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. approved unit PDF panel (motion intent and emphasis)
2. beat transcript words (anchor candidates)
3. elements already on the beat (targets)
4. injected standards groups: visual, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Choose target element, kind, anchor word and named offset/duration standards (3 min).
3. Write the choreo item; no element or audio field changes (2 min).
4. Run check_all.py; expect exit 0 (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- check_all.py exit 0; anchor word present in beat transcript
- exactly one choreo item added; diff inside target_paths
- offset and duration reference named standards

## 5. Report + git stamp
Subject: `<instance_id> add choreography item to beat`
Trailers: `Job-Type: BEAT-CHOREO-ADD@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
