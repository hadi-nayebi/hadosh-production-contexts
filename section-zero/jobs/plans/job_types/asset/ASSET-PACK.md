---
type_id: ASSET-PACK
title: "Composite: produce and register every planned asset for one unit"
group: asset
subgroup: pack
version: 3
status: draft-for-review
kind: composite
children: ["ASSET-REGISTER", "ASSET-PACK-REVIEW", "AUD-MUSIC-FIND", "AUD-SFX-FIND", "AUD-EDIT", "IMG-GENERATE", "IMG-EDIT", "IMG-FIND", "VID-BLENDER-RENDER", "VID-FIND", "VID-EDIT", "BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "BL-STILL", "MG-ELEMENT", "MG-LABEL", "MG-RIG", "MG-EFFECT", "DATA-FIND"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["asset", "pack", "composite"]
ready_when: "PDF-FINAL100 DONE for this unit AND ASSET-PLAN DONE with source sha equal to the final PDF sha (production never starts from a stamp-80 plan)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no asset plan on the final PDF sha (a stamp-80 plan must be re-sourced first); an ASSET-PACK for this unit already open"
inputs: ["asset plan @sha", "asset registry @sha", "video + unit standards{}"]
output: "one producing child per non-reuse plan row (minted in dependency order, each naming its exact input) plus one ASSET-REGISTER per produced asset and one ASSET-PACK-REVIEW last; closes when every plan id is in the registry as approved"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "children --all-done exits 0 and the jq coverage check proves every plan row is covered (produced approved, or reuse approved); ASSET-PACK-REVIEW (non-maker) is the terminal child"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "audio", "structure"]
instance_fill: ["scope.unit", "source=[asset plan @sha, asset registry @sha]", "target_files=[plans/job_instances/, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_plan, asset_registry, lead_inbox}"]
info_flow: "PDF->assets"
compartment: unit
deliverables: [{"kind": "file", "path": "plans/job_instances/", "check": "python3 plans/core/jobs/jobs.py children <instance_id> --all-done"}, {"kind": "file", "path": "<asset_registry>", "check": "jq -e --slurpfile p <asset_plan> '([.assets[]|select(.approved==true)|.id]) as $ok | all($p[0].assets[]; (.reuse // .id) as $want | $ok|index($want))' <asset_registry>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# ASSET-PACK — Composite: produce and register every planned asset for one unit

## 1. Start
Own minutes cover minting and closing only; production is in the children. Close order is explicit: ASSET-PACK-REVIEW is the terminal child; this parent writes nothing to the registry and closes by reading it.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the asset plan rows and their producers
2. open instances for this unit (jobs.py list --unit)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint one producing child per non-reuse row, inputs named; Blender chains model -> material -> light-camera -> animate/still in that order (3 min).
3. As each produced asset lands, mint its ASSET-REGISTER (1 min).
4. When every register is DONE, mint ASSET-PACK-REVIEW; after it is DONE run both checks and close (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every child DONE, ASSET-PACK-REVIEW last
- every plan row covered: produced id registered approved, or reuse id approved in the registry
- superseded assets left registered; retirement only via AB-RETIRE

## 5. Report + git stamp
Subject: `<instance_id> unit asset pack complete`
Trailers: `Job-Type: ASSET-PACK@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child ESCALATED: the composite holds naming that child; it never closes around a hole.
- Plan changed (PDF sha moved): INVALIDATED, a new ASSET-PLAN first.
