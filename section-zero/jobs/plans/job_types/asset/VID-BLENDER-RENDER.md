---
type_id: VID-BLENDER-RENDER
title: "Render one approved Blender scene setup to a clip"
group: asset
subgroup: video
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "video", "blender", "render"]
ready_when: "the Blender scene file is registered approved at its full sha with its model, material, light-camera and animation children DONE at sha (BL-MODEL, BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE, BL-STILL) and the approved reference still from BL-STILL is registered with path, sha, frame_s and camera (the BL-STILL record camera, a plain object name) AND the plan row names length, frame size frame_w x frame_h, fps and the frame range AND the visual standards carry image_min_std, video_check_samples, render_ref_min_ssim (V12) and render_min_samples (V14)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "any BL child not DONE; the render would change the scene (that is a BL-* job); render time estimate over the bucket (split into frame ranges, one instance per range, each range its own scope); another instance holds an overlapping range on the same blend and camera; the still/registry names no camera (mint HELD, never invent one)"
inputs: ["approved .blend @sha", "asset plan row", "visual standards{}", "approved reference still from BL-STILL (same camera; its record names the camera)"]
output: "one rendered clip at exactly the plan frame size with real content plus a render record (blend sha, still sha, camera, frame range, engine, samples, time); the .blend is never modified"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "the checks pass; that the clip was rendered from this blend is proven mechanically only at the still's instant (ssim) and through the record ties; everything else about origin is reviewer-only: a non-maker plays it beside the panel and against the cut's camera and motion; below the cut never registers"
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.asset", "scope.scene", "scope.segment=frames <frame_start>-<frame_end> (the range is the claim scope)", "source=[.blend @full sha, reference still @sha, asset plan row @sha]", "target_files=[<clip_file>, <render_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=asset_plan.row.asset_id, frame_start, frame_end (from the plan row or the split), fps=asset_plan.row.fps, frame_w=asset_plan.row.frame_w, frame_h=asset_plan.row.frame_h, camera=asset_registry.still.camera (the BL-STILL record camera; mint HELD if absent or not a plain object name), render_dir=<video assets dir>/video, clip_file=<render_dir>/<asset_id>.f<frame_start>-<frame_end>.mp4, render_record=<render_dir>/<asset_id>.f<frame_start>-<frame_end>.render.yaml, clip_min_s=asset_plan.row.min_s, clip_max_s=asset_plan.row.max_s, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, video_check_samples=standards.visual.video_check_samples, blend_file=asset_registry.blend.path, blend_sha=source sha of the .blend (full 64 hex), ref_still=asset_registry.still.path, ref_still_at_s=asset_registry.still.frame_s, render_ref_min_ssim=standards.visual.render_ref_min_ssim, render_min_samples=standards.visual.render_min_samples, lead_inbox}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <clip_file> --min <clip_min_s> --max <clip_max_s>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w <image_min_w> --min-h <image_min_h>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w <frame_w> --min-h <frame_h> --exact"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py content <clip_file> --min-std <image_min_std> --samples <video_check_samples>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py motion <clip_file> --samples <video_check_samples>"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <render_record> --require blend_sha,still_sha,camera,frame_range,fps,engine,samples,render_seconds && python3 plans/core/jobs/asset_checks.py record-eq <render_record> --equal 'camera=<camera>'"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <render_record> --numeric samples:1:4096,render_seconds:0:360 --pattern engine=^(CYCLES|BLENDER_EEVEE_NEXT)$;frame_range=^[0-9]+-[0-9]+$;camera=^[A-Za-z][\\w.-]*$"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py render-record <render_record> <clip_file> --range <frame_start>-<frame_end> --fps <fps> --min-samples <render_min_samples>"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py range-disjoint <render_record> --dir <render_dir>"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <render_record> blend_sha <blend_file>"}, {"kind": "file", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-file <blend_file> --sha <blend_sha>", "input": true}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <render_record> still_sha <ref_still>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py ssim <clip_file> <ref_still> --at <ref_still_at_s> --min <render_ref_min_ssim>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'"}]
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

# VID-BLENDER-RENDER — Render one approved Blender scene setup to a clip

## 1. Start
Render only; the scene is already approved. Blender runs with --disable-autoexec. Motion blur off for stills.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the .blend and its BL children's records
2. the plan row
3. visual standards
4. the tools note for the Blender path

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Open with --disable-autoexec, confirm the scene's frame range covers <frame_start>-<frame_end>, fps == <fps> and output size (2 min).
3. Render frames <frame_start>-<frame_end> only (≤6 min; longer = split into ranges before claiming).
4. Encode at <fps>, write the render record (full blend_sha and still_sha, camera == <camera> from the BL-STILL record, frame_range, fps, engine, samples, render_seconds), run checks; the note names `next: ASSET-REGISTER` (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- length within bounds; size at least image_min_px AND exactly the plan row frame frame_w x frame_h (aspect follows; a minimum-size clip against a larger plan frame fails)
- real content in every sampled frame; real motion (not a frozen render)
- render record: camera == <camera> (provenance + record-eq, plain object name), engine named, samples at least render_min_samples, render_seconds capped at 360 (6-min render step; 361 refuses, split before claiming) above 0, frame_range == the minted range with start below end, fps == minted fps == clip fps, (end-start+1)/fps == clip duration
- no sibling render of the same blend and camera overlaps this range; a camera-less record, and an overlapping same-blend sibling naming no camera, both refuse (range-disjoint)
- record carries the full blend and still shas; the blend is a real .blend and still hashes to the source sha at seal (never modified)
- frame at the still's time resembles the approved still (camera/subject); origin beyond that instant is reviewer-only
- inbox note names the instance, the result and next: ASSET-REGISTER

## 5. Report + git stamp
Subject: `<instance_id> rendered`
Trailers: `Job-Type: VID-BLENDER-RENDER@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Render would exceed the bucket: kill, split by frame range, never raise the limit without a diagnosed reason.
