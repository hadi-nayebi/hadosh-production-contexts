---
type_id: BL-ANIMATE
title: "Named action states for one registered object"
group: asset
subgroup: blender
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "BL-MODEL DONE and registered at sha AND ASSET-PLAN row states[] non-empty AND visual standard action_min_max_delta present (minted as min_max_delta); blend_checks plan job DONE with states probe (else HELD held_on blend_checks)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["BL-MODEL DONE and registered at sha (model_sha)", "ASSET-PLAN row states[] with panel cites at sha", "visual standard action_min_max_delta (minted min_max_delta floor)", "blend_checks states probe (plan job DONE; else HELD)"]
output: "animation record with frame range"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, blend_file, record_file, model_sha, object_name, states, states_csv, min_max_delta, lead_inbox]
compartment: unit
info_flow: "PDF->assets"
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha \"$(jq -r .blend_sha <record_file>)\""}, {"kind": "record", "path": "<record_file>", "check": "jq -e --argjson states <states> '(.blend_sha|type==\"string\" and test(\"^[0-9a-f]{64}$\")) and (.model_sha==\"<model_sha>\") and (.states|type==\"array\" and length>0 and length<=3 and all(.[];(.name|type==\"string\" and length>0) and (.frames|type==\"number\" and .==floor and .>0) and (.max_delta|type==\"number\" and .>=<min_max_delta>) and (.fake_user==true))) and ([.states[].name]|sort)==($states|sort)' <record_file>"}, {"kind": "record_sha", "path": "<record_file>", "check": "test \"$(jq -r .blend_sha <record_file>)\" = \"$(sha256sum <blend_file> | cut -d' ' -f1)\""}, {"kind": "states_probe", "path": "<blend_file>", "check": "python3 plans/core/jobs/blend_checks.py states <blend_file> --object <object_name> --states <states> --require-fake-user --min-max-delta <min_max_delta> --record <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER;result=states <states_csv> delivered'"}]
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
Named action states for one registered object. Ready when: BL-MODEL DONE and registered at sha AND ASSET-PLAN row states[] non-empty AND visual action_min_max_delta minted as min_max_delta; blend_checks plan job DONE with its states probe (else HELD held_on blend_checks, never CLAIMABLE on maker-reported max_delta/fake_user). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD on blend_checks plan job (n-1751).
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Pull fresh head, then python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> and commit claimed_by/claimed_at before work; a second claim exits non-zero (jobs.py claim refuses non-CLAIMABLE), so the loser takes other work; resolve every instance_fill placeholder from plan row/standards; target_files=[<blend_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]; target_paths=[] may_create_paths=[/] (record JSON newly created; no existing JSON edited). A row with >3 states is split by the minter into one instance per state before mint; <states> is a JSON array of state names defined at mint and <states_csv> is those names sorted, comma-joined, minted from the same row (never maker-typed at seal); <min_max_delta> is minted from visual action_min_max_delta and a missing standard HELDs at mint; an instance whose <states> has >3 names is HELD held_on split, never claimed. (~1 min)
2. Rig here (moved from BL-MODEL); each state = named action, intrinsic frame length, fake-user, never bound to scene timeline; playback = unit-JSON anchor + named offset; output NEW actions blend + record (blend_sha/model_sha/states), registered model untouched; one instance per state above 3 states. Record is JSON; blend_sha is the full sha256 of the finished blend file (never a prefix); state names exactly the minted <states>; each max_delta is the probe-measured value and at least <min_max_delta> (a practically static action below the floor is refused, not rounded up). (~8 min)
3. Run all deliverable checks, hand to ASSET-REGISTER, seal; read back at remote head and compare: test "$(git show <remote_head>:<record_file> | jq -r .blend_sha)" = "$(sha256sum <blend_file> | cut -d' ' -f1)"; mismatch = not landed, fix before note; write inbox note with instance:/result:/next: lines where result is exactly 'states <states_csv> delivered' (record-eq checked against the minted states, so any other three words refuse) and next: ASSET-REGISTER. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Every state moves at or above the minted floor: blend_checks states probe (deliverable states_probe; the probe itself runs blender -b --disable-autoexec) reopens the blend headless and proves action names == <states> on <object_name>, fake_user set on each, and measured max_delta >= <min_max_delta> matching the record; missing/static/non-fake-user/record-mismatch exits 3. HELD on blend_checks until that probe lands, so un-HELDing adds proof instead of trusting maker numbers.
- Blend header + record sha tie pass (blend-file + record_sha deliverables); record max_delta below <min_max_delta> refuses in the record jq even before the probe runs.
- Review contact strip per state beside panel /10, <8 rejects.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BL-ANIMATE@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
