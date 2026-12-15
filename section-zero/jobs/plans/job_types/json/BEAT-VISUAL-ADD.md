---
type_id: BEAT-VISUAL-ADD
title: "Add one visual element to one beat"
group: json
subgroup: visual-line-asset-ready
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; lanes.yaml maps it to each lead's side chats
filter_tags: ["json", "visual-line", "beat", "element", "atomic", "asset-ready"]
ready_when: "approved unit PDF, beat exists with audio, asset registered"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "asset not registered; element already present on this beat; beat has no audio take (anchors cannot resolve)"
inputs: ["unit file at sha", "registered asset pointer + metadata", "approved unit PDF panel for this beat", "standards group: visual"]
output: "one visual element on the beat: asset pointer, metadata, layer, position, appear/leave anchors (word/beat-open/voice-end + named offset)"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "non-maker: check_all exit 0; anchors resolve inside the unit; element matches the PDF panel description; no absolute time stored"
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.unit", "scope.beat", "target_files=[<unit file>]", "target_paths=[/beats/<n>/visuals/<m>]", "source=[unit PDF @sha, asset registry entry @sha]"]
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

# BEAT-VISUAL-ADD — Add one visual element to one beat

## 1. Start
Add exactly one visual element to one beat. Every timing is an anchor plus a named offset; audio is the only stored time, so an audio swap re-times this element by calculation.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. approved unit PDF panel + written visual description for this beat
2. beat entry: transcript words (anchor candidates)
3. asset registry entry (pointer, sha, metadata)
4. injected standards group: visual

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Pick appear/leave anchors from the beat's words and offsets from named standards (2 min).
3. Write the element: pointer, layer, position, anchors; nothing else on the beat changes (2 min).
4. Run check_all.py; expect exit 0 and anchors resolving (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- check_all.py exit 0; anchors resolve inside the same unit
- exactly one element added; JSON diff inside target_paths
- no absolute time value stored on the element

## 5. Report + git stamp
Subject: `<instance_id> add visual element to beat`
Trailers: `Job-Type: BEAT-VISUAL-ADD@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
