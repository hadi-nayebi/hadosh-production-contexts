---
type_id: ASSET-REGISTER
title: "Register asset manifest/provenance"
group: asset
subgroup: readiness
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "minted by ASSET-PACK parent; producer child for same plan_row DONE at sha; asset file present at asset_path; registry file present at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [asset, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["ASSET-PACK parent mint (plan_row)", "producer child DONE at sha for plan_row", "asset file at asset_path", "registry at sha", "plan_sha + pdf_sha from parent"]
output: "one registry entry {id=plan_row, status:registered, medium, role, unit, pdf_sha, plan_sha, asset_path, asset_sha256, producer_instance, provenance, measured} appended once; sha256(asset_path) recomputed receiver-side; placement/look fields (anchor/scale/alpha/colour/variant/fallback) never in registry"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, registry_file, plan_row, medium, role, unit, pdf_sha, plan_sha, asset_path, producer_instance, image_min_px, lead_inbox]
compartment: unit
info_flow: "PDF->assets"
deliverables: [{"kind": "registry_entry", "path": "<registry_file>", "check": "jq -e --arg id <plan_row> --arg unit <unit> --arg pdf <pdf_sha> --arg plan <plan_sha> --arg path <asset_path> --arg prod <producer_instance> --argjson minpx <image_min_px> '[.entries[]|select(.id==$id)] as $e | ($e|length)==1 and $e[0].status==\"registered\" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf and $e[0].plan_sha==$plan and $e[0].asset_path==$path and $e[0].producer_instance==$prod and ($e[0].medium|type==\"string\" and length>0) and ($e[0].role|type==\"string\" and length>0) and ($e[0].asset_sha256|test(\"^[0-9a-f]{64}$\")) and ($e[0].provenance|type==\"object\" and length>0) and ($e[0].measured|type==\"object\" and length>0) and (($e[0].medium!=\"image\") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx)) and ([$e[0]|keys[]|select(.==\"anchor\" or .==\"scale\" or .==\"alpha\" or .==\"colour\" or .==\"variant\" or .==\"fallback\")]|length)==0' <registry_file> && test \"$(sha256sum <asset_path> | cut -d' ' -f1)\" = \"$(jq -r --arg id <plan_row> '.entries[]|select(.id==$id)|.asset_sha256' <registry_file>)\""}, {"kind": "diff_scope", "path": "<registry_file>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <registry_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result,plan_row --expect plan_row=<plan_row> && grep -Eq '^result: ([^ ]+ ){2,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
---
# ASSET-REGISTER — Register asset manifest/provenance
## 1. Start
Register asset manifest/provenance. Ready when: asset produced. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero stop); claim names plan_row <plan_row> so two rows never append unserialised — registry writes serialise per registry_file; claimed_by/at commit before work. Mint rule: target_files includes registry_file + instance file + note path; may_create_paths names exactly the one new entry path /entries/<plan_row> (CREATE only). (~1 min)
2. Append exactly one entry {id:<plan_row>, status:registered (never approved — ASSET-PACK-REVIEW approves), medium, role, unit, pdf_sha, plan_sha, asset_path, asset_sha256=sha256(asset_path) recomputed here, producer_instance, provenance{...V9 keys}, measured{width,height,...}}; no anchor/scale/alpha/colour/variant/fallback (scene JSON owns placement/look). Visual V8: image measured width/height >= image_min_px; V10 content proof is producer's, measured recorded here. (~3 min)
3. Seal final commit; readback at remote head recomputes sha256(asset_path) and compares entry asset_sha256 (`git show FETCH_HEAD:<registry_file>` + sha256sum); note carries instance/result/plan_row lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Entry once, status registered, bound to plan_row/unit/pdf_sha/plan_sha/producer; fake 64-hex sha refuses (recomputed); unchanged-registry no-op refuses (entry absent); banana status/placement fields refuse; empty note refuses.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:ASSET-REGISTER@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
