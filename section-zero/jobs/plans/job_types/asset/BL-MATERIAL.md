---
type_id: BL-MATERIAL
title: "Surface material of one registered object"
group: asset
subgroup: blender
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "BL-MODEL DONE and registered at sha for this asset id; blend_checks plan job DONE (else HELD held_on blend_checks)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "material record with provenance"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, blend_file, record_file, model_sha, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "test -s <blend_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.blend_sha|test(\"^[0-9a-f]{7,64}$\")) and (.model_sha==\"<model_sha>\") and (.materials|length>0 and all(.[];test(\"default\";\"i\")|not)) and (.colour_standard!=null)' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "test -s <blend_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.blend_sha|test(\"^[0-9a-f]{7,64}$\")) and (.model_sha==\"<model_sha>\") and (.materials|length>0 and all(.[];test(\"default\";\"i\")|not)) and (.colour_standard!=null)' <record_file>"}, {"kind": "record_sha", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> blend_sha <blend_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# BL-MATERIAL — Surface material of one registered object
## 1. Start
Surface material of one registered object. Ready when: BL-MODEL DONE and registered at sha for this asset id; blend_checks plan job DONE (else HELD held_on blend_checks). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD on blend_checks plan job (n-1751).
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes hq note. (~1 min)
2. Assign surface materials only (world = BL-LIGHT-CAMERA, background = scene JSON); output NEW material blend + record, registered model never edited in place; textures are inputs named in source at sha, this type only assigns; colour management from visual standard, no per-job choice. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- No default material; model_sha matches registered model; instance HELD on blend_checks material probe until it lands.
- Non-maker still beside panel /10, <8 rejects; first-of-family Hadi checkpoint at 8.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BL-MATERIAL@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
