---
type_id: ASSET-RELINK
title: "Point one JSON element at a replaced asset, nothing else moves"
group: json
subgroup: assets
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "asset", "relink"]
ready_when: "the replacement asset is registered and approved (ASSET-REGISTER DONE) AND the element naming the old asset is identified by unit + JSON path"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "replacement not registered; more than one element in scope (one instance per element); unit locked at stage 100 and this is not an A/B instance"
inputs: ["unit file @sha", "asset registry entry for old and new asset", "the element's JSON path"]
output: "the element references the new asset id/path; every anchor, offset and sibling element byte-identical; old asset left registered (retirement is ASSET-PACK's call)"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the eq and diff-scope checks prove the diff is exactly the one reference path; python3 plans/core/compartments/check_all.py exits 0 for the unit; reviewer confirms the new asset is the approved replacement, not a lookalike"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.path (element_path = RFC6901 JSON pointer to the asset-reference leaf, e.g. /unit/beats/0/visual/asset; never dotted syntax, never a parent pointer)", "source=[unit file @sha, registry @sha]", "target_files=[<unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[<element_path>]", "resolve={video_config, unit_before_sha256=<sha256 of unit_before at mint>, unit_file, element_path, old_asset, new_asset, registry_file, lead_inbox, unit_before=<unit file extracted at the source sha, never worker-supplied>, unit_before_sha=<source sha>, unit=scope.unit}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#<element_path>", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> <element_path> <new_asset>"}, {"kind": "json_path", "path": "<unit_file>#<element_path>", "check": "python3 plans/core/jobs/json_checks.py diff-scope --before <unit_before> --after <unit_file> --paths <element_path> --require-change --leaf"}, {"kind": "json_path", "path": "<unit_before>#<element_path>", "check": "python3 plans/core/jobs/json_checks.py eq <unit_before> <element_path> <old_asset>"}, {"kind": "file", "path": "<registry_file>", "check": "jq -e --arg n <new_asset> --arg o <old_asset> '([.assets[]|select(.id==$n and .status==\"approved\")]|length==1) and ([.assets[]|select(.id==$o)]|length==1) and ([.assets[]|select(.id==$n)|.role]==[.assets[]|select(.id==$o)|.role]) and ([.assets[]|select(.id==$n)|.medium]==[.assets[]|select(.id==$o)|.medium]) and ($n!=$o) and ([.assets[]|select(.id==$n)][0] as $na|[.assets[]|select(.id==$o)][0] as $oa| ([\"width\",\"height\",\"duration_s\"]|all(. as $k|(($na|has($k))==($oa|has($k))) and ((($na|has($k))|not) or ($na[$k]==$oa[$k] and ($na[$k]|type==\"number\") and $na[$k]>0)))) and (if ([\"image\",\"video\",\"blender\",\"motion\"]|index($na.medium)) then (($na|has(\"width\")) and ($na|has(\"height\"))) else true end) and (if ([\"audio\",\"video\"]|index($na.medium)) then ($na|has(\"duration_s\")) else true end))' <registry_file>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"grep -qw '<instance_id>' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qw '<unit>' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qw '<old_asset>' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qw '<new_asset>' plans/hq/<lead_inbox>/<instance_id>-submit.md\""}, {"kind": "file", "path": "<unit_before>", "check": "bash -c \"echo '<unit_before_sha256>  <unit_before>' | sha256sum -c -\""}]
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

# ASSET-RELINK — Point one JSON element at a replaced asset, nothing else moves

## 1. Start
A relink changes one reference. If timing, size or position must change with the new asset, that is BEAT-VISUAL-ADD / BEAT-CHOREO-ADD work, not this job.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the registry entries for old and new asset (same role, approved)
2. the element and its anchors in the unit file

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record the fresh head sha; extract unit_before at the source sha; re-verify the new asset is registered approved with the same role (2 min).
3. Swap the reference at the one RFC6901 leaf pointer element_path; old_asset must differ from new_asset (2 min).
4. Run check_all with the video config; confirm the diff is exactly the one path (3 min).
5. Write the submit note naming instance, unit, old and new asset (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- diff is exactly the one reference leaf path (diff-scope --leaf check)
- check_all exits 0 for the unit
- new asset re-verified registered approved at swap time

## 5. Report + git stamp
Subject: `<instance_id> asset relinked`
Trailers: `Job-Type: ASSET-RELINK@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- new asset dimensions/duration break the element: stop, HELD on a visual-add instance; never stretch here.
- Registry schema is status: approved everywhere (plan_check and here); approved:true rows refuse. Dimensions/duration must match the old asset exactly in the registry check, and absent width/height (image/video/blender/motion) or duration_s (audio/video) on either asset refuses instead of defaulting to zero; dimensions never recorded, or a different fit, is HELD naming the tolerance decision, never silently relinked. check_all exit 3 (usage/unreadable) is a mint defect: fix resolve and re-mint, never seal.
