---
type_id: BL-LIGHT-CAMERA
title: "Light one Blender scene and set its camera to the panel"
group: asset
subgroup: blender
version: 10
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
output: "a NEW lit .blend file (the registered source is never edited in place; the lit file registers as its own asset), one still at exactly frame_w x frame_h proving the look, and a light/camera record naming the lit blend full sha, lens, camera position/rotation (named bounds), light_count (1..16), light_types and light_energies lists (one entry per light, mixed rigs included), and render_engine (CYCLES or BLENDER_EEVEE_NEXT only), samples and color_management so the still is reproducible; the record carries no score or critique key in any case, indentation, quoting, list-item or decorated (table/link/underscore/HTML/strikethrough/double-code-span/zero-width/explicit-question/nested-flow) form, and duplicate keys refuse in every record checker"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every check passes; a non-maker puts the still beside its panel and scores it out of 10 with a one-line critique in a reviewer-owned verdict file plans/hq/<lead_inbox>/<asset_id>.lc-verdict.md (score: N, critique: words) committed by the review instance whose target_files=[plans/hq/<lead_inbox>/<asset_id>.lc-verdict.md, plans/job_instances/<review_instance_id>.md] (never in the maker target_files); below 8 the reviewer rejects; the maker record carries no score (provenance, record-values and record-sha-full --forbid score,critique and light-record all refuse a score or critique key in any case, indented, quoted or list-item form, duplicate keys refused in every record checker including record-sha-full, flow-mapping keys ({score: 10} top level or under a review key, {lens_mm: 999}) included in duplicate/forbidden scans in every record checker and the submit note, decorated key forms (table, link, underscore, HTML-tag, strikethrough, double-code-span, zero-width spelling, YAML explicit-question key and nested flow mapping) included in duplicate/forbidden scans in every record checker and the submit note, render_engine CYCLES or BLENDER_EEVEE_NEXT only); the submit note --no-failed --forbid score,critique,status refuses a failure word anywhere in result, not only at its start, plus extra status/score lines, indented duplicate keys and contradictory verdict/state/lifecycle FAILED lines; real 3D depth and note result truth beyond the FAILED-result refusal are reviewer-only (a flat fake or banana result passes content/note shape, not the eye); headless blend readback (camera name, lens, light types and energies bound to objects in the blend) and a check-render still tie gate ready_when/instance_fill HELD until blend_checks lands, named here so the gap is visible, not hidden; deliverable 1 is blend-header (plain or gzip/zstd) until then, replacing the head grep that refused compressed blends"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "lifecycle=HELD", "held_on=blend_checks plan job (headless blend readback + check-render still tie with planted tests); mint HELD never CLAIMABLE, OPS-INSTANCE-CREATE flips to CLAIMABLE only when both checks exist", "source=[.blend @sha, asset registry row @sha, asset plan row @sha]", "target_paths=[] may_create_paths=[] (blend/still/record files, no JSON) target_files=[<blend_file>, <still_file>, <lc_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=asset_plan.row.asset_id, blend_file=<video assets dir>/video/<asset_id>-lit.blend, still_file=<video assets dir>/images/<asset_id>-lc.png, lc_record=<video assets dir>/video/<asset_id>.lightcamera.yaml, verdict_file=plans/hq/<lead_inbox>/<asset_id>.lc-verdict.md (reviewer-owned, review instance target_files only), frame_w=asset_plan.row.frame_w, frame_h=asset_plan.row.frame_h, image_min_std=standards.visual.image_min_std, lead_inbox}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<blend_file>", "check": "python3 plans/core/jobs/asset_checks.py blend-header <blend_file>"}, {"kind": "file", "path": "<still_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <still_file> && python3 plans/core/jobs/asset_checks.py dims <still_file> --min-w <frame_w> --min-h <frame_h> --exact"}, {"kind": "file", "path": "<still_file>", "check": "python3 plans/core/jobs/asset_checks.py content <still_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <lc_record> --require blend_sha,lens_mm,camera,camera_pos,camera_rot,light_count,light_types,light_energies,render_engine,samples,color_management --forbid score,critique"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <lc_record> --numeric lens_mm:10:300,light_count:1:16,samples:1:4096 --forbid score,critique"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py light-record <lc_record>"}, {"kind": "file", "path": "<lc_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <lc_record> blend_sha <blend_file> --forbid score,critique"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next,asset --words result:3 --no-failed --equal 'next=ASSET-REGISTER;asset=<asset_id>' --forbid score,critique,status"}]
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
claimed_head: ""
---

# BL-LIGHT-CAMERA — Light one Blender scene and set its camera to the panel

## 1. Start
Lights and camera only. Geometry, materials and motion belong to their own types; never fix them here. Minted HELD on blend_checks; OPS-INSTANCE-CREATE flips HELD to CLAIMABLE only when blend_checks (headless readback + check-render still tie) exists with planted tests — no worker flips it.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the registered .blend and its asset registry row at sha
2. the plan row and panel
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Open a copy with --disable-autoexec after re-hashing the source copy against the registry row sha in source (mismatch: HELD, never light an unregistered descendant); read the panel camera intent (2 min).
3. Set lights and camera; render one still at exactly frame_w x frame_h, motion blur off; record render_engine (CYCLES or BLENDER_EEVEE_NEXT), samples and color_management in the record so the still is reproducible (5 min).
4. Write the light/camera record (light_count 1..16, light_types and light_energies one entry per light with no trailing commas, camera_pos within +/-1000 per axis, camera_rot within +/-6.2832 rad per axis, render settings, full blend_sha, no score/critique key in any form, no duplicate keys); run every check; the note names result and `next: ASSET-REGISTER` and carries no status/score line (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- minted HELD on the blend_checks plan job (headless readback binding camera name, lens, light types and energies to blend objects + check-render still tie) until both checks exist; never CLAIMABLE before then; OPS-INSTANCE-CREATE is who flips HELD to CLAIMABLE
- lit blend is a new blend file passing blend-header (plain BLENDER or gzip/zstd compressed; the old head grep refused compressed blends), source untouched and re-hashed against its registry row before copying, registry row bound in source at sha
- still is a real single still (still-ext: one decoded frame, codec matches extension — an mp4 or animated gif renamed .png refuses) at exactly frame size (dims --exact; the redundant aspect deliverable is dropped, exact dims already prove aspect)
- record names lit blend full sha, lens, bounded strict numeric camera position/rotation, light_count 1..16 with light_types and light_energies of the same length (sun energy capped at 20, other lights at 100000), render_engine CYCLES or BLENDER_EEVEE_NEXT only (old BLENDER_EEVEE and banana refuse), samples/color_management with sane values (samples -5 refuses), no score/critique key in any case, indentation, quoting, list-item or decorated (table/link/underscore/HTML/strikethrough/double-code-span/zero-width/explicit-question/nested-flow) form, duplicate keys refused in provenance, record-values, light-record and record-sha-full, nan/inf refused; the reviewer score lives in the reviewer-owned verdict file, never the maker record
- inbox note names the instance, asset, result and next: ASSET-REGISTER, duplicate note keys refused in any case/indentation/list form, extra status/score lines refused (--forbid score,critique,status), a FAILED result refuses on the submit note (--no-failed); result truth beyond that is reviewer-only, named in review_method

## 5. Report + git stamp
Subject: `<instance_id> scene lit, camera set`
Trailers: `Job-Type: BL-LIGHT-CAMERA@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Look cannot reach the panel with light/camera alone: HELD naming the BL-MODEL or BL-MATERIAL row it needs; never fake depth with a flat plane.
