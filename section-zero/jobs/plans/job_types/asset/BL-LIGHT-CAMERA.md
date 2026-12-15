---
type_id: BL-LIGHT-CAMERA
title: "Light one Blender scene and set its camera to the panel"
group: asset
subgroup: blender
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "blender", "light", "camera"]
ready_when: "instance_fill mints lifecycle HELD with held_on naming the blend_checks plan job (headless blend readback AND check-render still tie, both with planted tests); never minted CLAIMABLE until both checks exist, then BL-MODEL/BL-MATERIAL DONE at sha, the asset registry row for the source blend bound in source at sha, and asset plan row pinned"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "model or material not registered approved; the look needs new geometry (BL-MODEL) or a new material (BL-MATERIAL); motion is being set here (that is BL-ANIMATE)"
inputs: ["registered .blend @sha (model + material done)", "asset registry row @sha for the source blend", "asset plan row @sha with panel cite", "visual standards{}"]
output: "a NEW lit .blend file (the registered source is never edited in place; the lit file registers as its own asset), one still at exactly frame_w x frame_h proving the look, and a light/camera record naming the lit blend full sha, lens, camera position/rotation, light_count (1..16), light_types list and light_energies list (one entry per light, mixed rigs included)"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every check passes; a non-maker puts the still beside its panel and scores it out of 10 with a one-line critique in a reviewer-owned verdict file plans/hq/<lead_inbox>/<asset_id>.lc-verdict.md (score: N, critique: words) committed by the review instance whose target_files=[plans/hq/<lead_inbox>/<asset_id>.lc-verdict.md, plans/job_instances/<review_instance_id>.md] (never in the maker target_files); below 8 the reviewer rejects; the maker record carries no score; real 3D depth is the reviewer call (a flat fake passes content, not the eye); headless blend readback (camera and light objects with types and energies matching the record) and a check-render still tie gate ready_when/instance_fill HELD, named here so the gap is visible, not hidden"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "lifecycle=HELD", "held_on=blend_checks plan job (headless blend readback + check-render still tie with planted tests); mint HELD never CLAIMABLE, OPS-INSTANCE-CREATE flips to CLAIMABLE only when both checks exist", "source=[.blend @sha, asset registry row @sha, asset plan row @sha]", "target_paths=[] may_create_paths=[] (blend/still/record files, no JSON) target_files=[<blend_file>, <still_file>, <lc_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=asset_plan.row.asset_id, blend_file=<video assets dir>/video/<asset_id>-lit.blend, still_file=<video assets dir>/images/<asset_id>-lc.png, lc_record=<video assets dir>/video/<asset_id>.lightcamera.yaml, verdict_file=plans/hq/<lead_inbox>/<asset_id>.lc-verdict.md (reviewer-owned, review instance target_files only), frame_w=asset_plan.row.frame_w, frame_h=asset_plan.row.frame_h, image_min_std=standards.visual.image_min_std, lead_inbox}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<blend_file>", "check": "bash -c \"head -c 7 <blend_file> | grep -q BLENDER\""}, {"kind": "file", "path": "<still_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <still_file> --min-w <frame_w> --min-h <frame_h> --exact"}, {"kind": "file", "path": "<still_file>", "check": "python3 plans/core/jobs/asset_checks.py aspect <still_file> --w <frame_w> --h <frame_h>"}, {"kind": "file", "path": "<still_file>", "check": "python3 plans/core/jobs/asset_checks.py content <still_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <lc_record> --require blend_sha,lens_mm,camera,camera_pos,camera_rot,light_count,light_types,light_energies"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <lc_record> --numeric lens_mm:10:300,light_count:1:16"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py light-record <lc_record>"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <lc_record> blend_sha <blend_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER;asset=<asset_id>'"}]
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

# BL-LIGHT-CAMERA — Light one Blender scene and set its camera to the panel

## 1. Start
Lights and camera only. Geometry, materials and motion belong to their own types; never fix them here.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the registered .blend and its asset registry row at sha
2. the plan row and panel
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Open a copy with --disable-autoexec; read the panel camera intent (2 min).
3. Set lights and camera; render one still at exactly frame_w x frame_h, motion blur off (5 min).
4. Write the light/camera record (light_count 1..16, light_types and light_energies one entry per light, strict numeric camera_pos/camera_rot, full blend_sha); run every check; the note names result and `next: ASSET-REGISTER` (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- minted HELD on the blend_checks plan job (readback + check-render still tie) until both checks exist; never CLAIMABLE before then
- lit blend is a new valid .blend file, source untouched, registry row bound in source at sha
- still at exactly frame size and aspect (frame size wins over the standards minimum)
- record names lit blend full sha, lens, strict numeric camera position/rotation (1.2.3 and .. refused), light_count 1..16 with light_types and light_energies lists of the same length; the reviewer score lives in the reviewer-owned verdict file, never the maker record
- inbox note names the instance, asset, result and next: ASSET-REGISTER

## 5. Report + git stamp
Subject: `<instance_id> scene lit, camera set`
Trailers: `Job-Type: BL-LIGHT-CAMERA@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Look cannot reach the panel with light/camera alone: HELD naming the BL-MODEL or BL-MATERIAL row it needs; never fake depth with a flat plane.
