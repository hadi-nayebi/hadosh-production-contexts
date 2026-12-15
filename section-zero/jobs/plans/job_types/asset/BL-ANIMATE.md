---
type_id: BL-ANIMATE
title: "Named action states for one registered object"
group: asset
subgroup: blender
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "BL-MODEL DONE and registered at sha AND ASSET-PLAN row states[] non-empty; blend_checks plan job DONE (else HELD held_on blend_checks)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "animation record with frame range"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, blend_file, record_file, model_sha, states, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "test -s <blend_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.model_sha==\"<model_sha>\") and (.states|length>0 and all(.[];(.name!=null) and (.frames>0) and (.max_delta>0) and (.fake_user==true)))' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
compartment: unit
info_flow: "PDF->assets"
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "test -s <blend_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.blend_sha|test(\"^[0-9a-f]{64}$\")) and (.model_sha==\"<model_sha>\") and (.states|length>0 and all(.[];(.name!=null) and (.frames>0) and (.max_delta>0) and (.fake_user==true)))' <record_file>"}, {"kind": "record_sha", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> blend_sha <blend_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
git_schema: {}
written_by: Noema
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
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
maker_run: ""
held_since: ""
held_minutes: 0
---
# BL-ANIMATE — Named action states for one registered object
## 1. Start
Named action states for one registered object. Ready when: BL-MODEL DONE and registered at sha AND ASSET-PLAN row states[] non-empty; blend_checks plan job DONE (else HELD held_on blend_checks). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD on blend_checks plan job (n-1751).
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes hq note. (~1 min)
2. Rig here (moved from BL-MODEL); each state = named action, intrinsic frame length, fake-user, never bound to scene timeline; playback = unit-JSON anchor + named offset; output NEW actions blend + record, registered model untouched; one instance per state above 3 states. (~8 min)
2. Rig here (moved from BL-MODEL); each state = named action, intrinsic frame length, fake-user, never bound to scene timeline; playback = unit-JSON anchor + named offset; output NEW actions blend + record (blend_sha/model_sha/states), registered model untouched; one instance per state above 3 states. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Every state moves (max_delta>0, static refused), fake-user set; HELD on blend_checks states probe until it lands.
- Review contact strip per state beside panel /10, <8 rejects.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BL-ANIMATE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
