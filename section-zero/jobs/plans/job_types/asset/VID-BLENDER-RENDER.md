---
type_id: VID-BLENDER-RENDER
title: "Render one approved Blender scene setup to a clip"
group: asset
subgroup: video
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "video", "blender", "render"]
ready_when: "the Blender scene file is registered approved with its model, material, light-camera and animation children DONE at sha (BL-MODEL, BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE, BL-STILL) and the approved reference still from BL-STILL is registered at sha AND the plan row names length and frame size"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "any BL child not DONE; the render would change the scene (that is a BL-* job); render time estimate over the bucket (split into frame ranges, one instance each)"
inputs: ["approved .blend @sha", "asset plan row", "visual standards{}", "approved reference still from BL-STILL (same camera)"]
output: "one rendered clip at frame size with real content plus a render record (blend sha, frame range, engine, samples, time); the .blend is never modified"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "the checks pass; a non-maker plays it beside the panel and against the cut's camera and motion; below the cut never registers"
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.asset", "scope.scene", "source=[.blend @sha]", "target_files=[<clip_file>, <render_record>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={clip_file=<video assets dir>/video/<asset_id>.mp4, render_record=<video assets dir>/video/<asset_id>.render.yaml, clip_min_s=asset_plan.row.min_s, clip_max_s=asset_plan.row.max_s, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, video_check_samples=standards.visual.video_check_samples, blend_file=asset_registry.blend.path, ref_still=asset_registry.still.path, ref_still_at_s=asset_registry.still.frame_s, render_ref_min_ssim=standards.visual.render_ref_min_ssim, lead_inbox}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <clip_file> --min <clip_min_s> --max <clip_max_s>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w <image_min_w> --min-h <image_min_h> --exact"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py aspect <clip_file> --w <image_min_w> --h <image_min_h>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py content <clip_file> --min-std <image_min_std> --samples <video_check_samples>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py motion <clip_file> --samples <video_check_samples>"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <render_record> --require blend_sha,frame_range,engine,samples,render_seconds"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <render_record> --numeric samples:1:4096,render_seconds:0:3600 --pattern engine=^(CYCLES|BLENDER_EEVEE_NEXT)$;frame_range=^[0-9]+-[0-9]+$"}, {"kind": "file", "path": "<render_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha <render_record> blend_sha <blend_file>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py ssim <clip_file> <ref_still> --at <ref_still_at_s> --min <render_ref_min_ssim>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md\""}]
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
2. Open with --disable-autoexec, confirm frame range and output size (2 min).
3. Render (≤6 min; longer = split into ranges before claiming).
4. Encode, write render record, run checks; hand to ASSET-REGISTER (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- length within bounds
- exactly frame size and aspect
- real content, sampled frames all pass (no black mid-clip)
- real motion (not a frozen render)
- render record names blend sha and it matches the real .blend
- frame at the still's time resembles the approved still (camera/subject)
- render record values are real (engine named, samples and render_seconds in sane bounds, frame_range a numeric range)

## 5. Report + git stamp
Subject: `<instance_id> rendered`
Trailers: `Job-Type: VID-BLENDER-RENDER@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Render would exceed the bucket: kill, split by frame range, never raise the limit without a diagnosed reason.
