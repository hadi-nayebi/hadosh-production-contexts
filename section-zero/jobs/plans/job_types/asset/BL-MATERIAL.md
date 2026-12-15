---
type_id: BL-MATERIAL
title: "Surface material of one registered object"
group: asset
subgroup: blender
version: 5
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
side_chats: [builder]
inputs: ["BL-MODEL DONE and registered at sha (model_sha)", "texture inputs at sha named in source (IMG producer rows)", "ASSET-PLAN row + panel cite at sha"]
output: "material record {blend_sha, model_sha, materials[], textures[{path,sha256,licence_name,source_url,author}], colour_standard}; textures exactly the minted texture_files with recomputed shas and S4/S5 provenance; material slots proven by blend_checks material-probe (HELD until built)"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, blend_file, record_file, model_sha, texture_files, texture_files_json, colour_standard, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha \"$(jq -r .blend_sha <record_file>)\""}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.blend_sha|type==\"string\" and test(\"^[0-9a-f]{64}$\")) and (.model_sha==\"<model_sha>\") and (.materials|type==\"array\" and length>0 and all(.[];type==\"string\" and length>0 and (test(\"default\";\"i\")|not))) and (.colour_standard==\"<colour_standard>\") and (.textures==<texture_files_json>) and all(.textures[]; (.sha256|test(\"^[0-9a-f]{64}$\")) and (.licence_name|length>0) and (.source_url|test(\"^https://\")) and (.source_url|ascii_downcase|test(\"example\\\\.(com|org|net)\")|not) and (.author|length>0))' <record_file>"}, {"kind": "record_sha", "path": "<record_file>", "check": "test \"$(jq -r .blend_sha <record_file>)\" = \"$(sha256sum <blend_file> | cut -d' ' -f1)\""}, {"kind": "record", "path": "<record_file>", "check": "jq -r '.textures[]|[.path,.sha256]|@tsv' <record_file> | while IFS=$(printf '\\t') read -r p s; do test \"$(sha256sum \"$p\"|cut -d' ' -f1)\" = \"$s\" || exit 1; done"}, {"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/blend_checks.py material-probe <blend_file> --record <record_file> --no-default"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'"}]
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
1. Pull fresh head, then python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> and commit claimed_by/claimed_at before work; a second claim exits non-zero (jobs.py claim refuses non-CLAIMABLE), so the loser takes other work; resolve every instance_fill placeholder from plan row/standards; target_files=[<blend_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]; target_paths=[] may_create_paths=[/] (record JSON newly created; no existing JSON edited). (~1 min)
2. Assign surface materials only (world = BL-LIGHT-CAMERA, background = scene JSON); output NEW material blend + record, registered model never edited in place; textures are <texture_files> inputs named in source at sha with S4/S5 provenance, this type only assigns; a texture with no provenance = HELD held_on texture provenance; colour management is the minted <colour_standard> token from the visual standard (absent standard key = mint stops / HELD, never worker-chosen), no per-job choice. Record is JSON with full blend_sha; textures[] lists exactly the minted <texture_files_json> (path, sha256, licence_name, source_url, author per texture, S4/S5) and deliverable checks compare it to the mint and recompute each texture sha; colour_standard copied from the minted token, not chosen. Material slots inside the blend are proven only by blend_checks material-probe (slots match record materials, none default) — named as a deliverable now, instance stays HELD held_on blend_checks until it exists, invented material names never seal. (~8 min)
3. Run all deliverable checks, hand to ASSET-REGISTER, seal; read back at remote head and compare: test "$(git show <remote_head>:<record_file> | jq -r .blend_sha)" = "$(sha256sum <blend_file> | cut -d' ' -f1)"; mismatch = not landed, fix before note; write inbox note with instance:/result:/next: lines (result 3+ words, next: ASSET-REGISTER). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- No default material; model_sha matches registered model; instance HELD on blend_checks material probe until it lands.
- Blend header + record sha tie pass (blend-file + record_sha deliverables); material probe still HELD on blend_checks.
- Non-maker still beside panel /10, <8 rejects; first-of-family Hadi checkpoint at 8.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BL-MATERIAL@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
