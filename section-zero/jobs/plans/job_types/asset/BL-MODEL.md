---
type_id: BL-MODEL
title: "Model geometry of one object (no rig)"
group: asset
subgroup: blender
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN DONE at sha for this unit with a blender row whose producer is BL-MODEL; blend_checks plan job DONE (else HELD held_on blend_checks)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha (blender row producer BL-MODEL, panel cite)", "standards visual+structure injected whole"]
output: "model blend + record {blend_sha, object, panel_cite, dims, parts, origin, source_kind modelled|found, found provenance keys when found}; geometry proven by blend_checks geometry-probe (HELD until built)"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, blend_file, record_file, object_name, panel_cite, dims_tol, licence_allow, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha \"$(jq -r .blend_sha <record_file>)\""}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.blend_sha|type==\"string\" and test(\"^[0-9a-f]{64}$\")) and (.object==\"<object_name>\") and (.dims|type==\"array\" and length==3 and all(.[];type==\"number\" and .>0)) and (.parts|type==\"array\" and length>0 and all(.[];type==\"string\" and length>0)) and (.origin|type==\"array\" and length==3 and all(.[];type==\"number\")) and (.panel_cite==\"<panel_cite>\") and (.source_kind|IN(\"modelled\",\"found\")) and (.source_kind!=\"found\" or ((.licence_name|IN(<licence_allow>)) and (.source_url|type==\"string\" and test(\"^https://\")) and (.source_url|ascii_downcase|test(\"example\\\\.(com|org|net)\")|not) and (.author|type==\"string\" and length>0)))' <record_file>"}, {"kind": "record_sha", "path": "<record_file>", "check": "test \"$(jq -r .blend_sha <record_file>)\" = \"$(sha256sum <blend_file> | cut -d' ' -f1)\""}, {"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/blend_checks.py geometry-probe <blend_file> --object <object_name> --record <record_file> --tol <dims_tol>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'"}]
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
# BL-MODEL — Model geometry of one object (no rig)
## 1. Start
Model geometry of one object (no rig). Ready when: ASSET-PLAN DONE at sha for this unit with a blender row whose producer is BL-MODEL; blend_checks plan job DONE (else HELD held_on blend_checks). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD on blend_checks plan job until it lands (n-1751); no unrunnable check is named.
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Pull fresh head, then python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> and commit claimed_by/claimed_at before work; a second claim exits non-zero (jobs.py claim refuses non-CLAIMABLE), so the loser takes other work; resolve every instance_fill placeholder from plan row/standards; target_files=[<blend_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]; target_paths=[] may_create_paths=[/] (record JSON newly created; no existing JSON edited). (~1 min)
2. Model geometry only (rig -> BL-ANIMATE, states -> ASSET-PLAN row states[] with cites); metres, base centre, +Z up per visual standard; found-model branch records S4/S5 provenance; local-space rows carry the standard arrow mounts. Write record with blend_sha/object/panel_cite (exact minted cite)/dims/parts/origin/source_kind; found-model branch sets source_kind found plus licence_name/source_url/author (S4/S5, check-required, example hosts refuse); licence_name must be in <licence_allow>, filled at mint from the injected structure standard S4 licence_allow as a quoted jq list (e.g. "cc0","cc-by") — never hardcoded in the type, never widened at mint, modelled branch source_kind modelled. Geometry truth is proven only by blend_checks geometry-probe (object exists, measured dims/origin match record within <dims_tol>) — named as a deliverable now, instance stays HELD held_on blend_checks until it exists, dims [999,999,999] never seals on self-report. Record is JSON; blend_sha is the full sha256 of the finished blend file (never a prefix). (~8 min)
3. Run all deliverable checks, hand to ASSET-REGISTER, seal; read back at remote head and compare: test "$(git show <remote_head>:<record_file> | jq -r .blend_sha)" = "$(sha256sum <blend_file> | cut -d' ' -f1)"; mismatch = not landed, fix before note; write inbox note with instance:/result:/next: lines (result 3+ words, next: ASSET-REGISTER). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- dims all >0 (flat/coplanar refused by record check until blend_checks probe lands; instance HELD on blend_checks, never passed on jobs.py check alone).
- Blend header + record sha tie pass (blend-file + record_sha deliverables); geometry probe still HELD on blend_checks.
- Hero rows: non-maker clay still beside panel scored /10, <8 rejects.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BL-MODEL@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
