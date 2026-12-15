---
type_id: BL-STILL
title: "Render one still from a lit blend at a named frame"
group: asset
subgroup: blender
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "BL-LIGHT-CAMERA DONE and lit blend registered at sha, BL-ANIMATE DONE when frame inside motion, plan row names panel/frame_w/frame_h/frame, lc_still reference still at sha, and visual standards image_min_std/render_ref_min_ssim"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["BL-LIGHT-CAMERA DONE, lit blend registered at sha (blend_sha)", "BL-ANIMATE DONE when frame inside motion", "ASSET-PLAN row panel/frame_w/frame_h/frame + lc_still reference at sha", "visual standards image_min_std/render_ref_min_ssim"]
output: "still image dimensions and content pass"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, still_file, record_file, blend_file, blend_sha, asset_id, lc_still, frame_w, frame_h, frame, image_min_std, render_ref_min_ssim, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "image", "path": "<still_file>", "check": "python3 plans/core/jobs/asset_checks.py still-format <still_file> && python3 plans/core/jobs/asset_checks.py dims <still_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <still_file> --min-std <image_min_std> && python3 plans/core/jobs/asset_checks.py ssim <still_file> <lc_still> --at 0 --min <render_ref_min_ssim>"}, {"kind": "record", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <record_file> --require asset_id,blend_sha,frame,camera,engine,samples,frame_w,frame_h,approval && python3 plans/core/jobs/asset_checks.py record-eq <record_file> --equal 'asset_id=<asset_id>;frame=<frame>;frame_w=<frame_w>;frame_h=<frame_h>' && python3 plans/core/jobs/asset_checks.py record-values <record_file> --numeric samples:1:4096 --pattern 'engine=^(CYCLES|BLENDER_EEVEE_NEXT)$;approval=^(approved|pending)$'"}, {"kind": "blend", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha <blend_sha>"}, {"kind": "record_sha", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> blend_sha <blend_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'"}]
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
# BL-STILL — Render one still from a lit blend at a named frame
## 1. Start
Render one still from a lit blend at a named frame. Ready when: BL-LIGHT-CAMERA DONE and lit blend registered at sha, BL-ANIMATE DONE when frame inside motion, plan row names panel/frame_w/frame_h/frame, lc_still reference still at sha, and visual standards image_min_std/render_ref_min_ssim. Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. No held checker: still-format/dims --exact/content/ssim/blend-file/record-sha-full exist.
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Pull fresh head, then python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> and commit claimed_by/claimed_at before work; a second claim exits non-zero (jobs.py claim refuses non-CLAIMABLE), so the loser takes other work; resolve every instance_fill placeholder from plan row/standards; target_files=[<still_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]; target_paths=[] may_create_paths=[] (no JSON target); record_file must not end .json (it is key:value); at mint verify frame_w and frame_h >= image_min_px from the visual standard (exact dims check consumes frame_w/frame_h). (~1 min)
2. Open a copy with --disable-autoexec, set frame, motion blur off, render exact size, write record, never save the blend. Record is key:value lines (asset_id/blend_sha/frame/camera/engine/samples/frame_w/frame_h/approval), never JSON; approval is approved|pending only. (~8 min)
3. Run all deliverable checks (still-format, dims --exact, content, ssim, provenance, record-eq, blend-file, record-sha-full), hand to ASSET-REGISTER, seal; read back at remote head and compare record blend_sha against sha256sum of <blend_file> (record-eq blend_sha=<sha256 of blend_file>); mismatch = not landed, fix before note; write inbox note with instance:/result:/next: lines (result 3+ words, next: ASSET-REGISTER). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Blend header at minted blend_sha and record blend_sha tie pass (blend-file + record-sha-full); approval in approved|pending; asset_id matches minted <asset_id>.
- Exact dims, non-blank content; non-maker scores still beside panel in verdict file, <8 rejects.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BL-STILL@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
