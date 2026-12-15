---
type_id: SCENE-FILL
title: "Fill one scene: beat range, background state, camera and motion"
group: json
subgroup: visual-line-pdf-ready
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "scene", "atomic", "pdf-approved"]
ready_when: "HELD, not ready and counted held in census, until SCHEMA-CHANGE adopts plans/core/jobs/scene_check.py (landed with planted tests: noncontiguous b1,b3 and unregistered background refuse, contiguous range, scene_id exactly on range beats, anchors inside, background registered or visible false, no stored time) before any instance mints; then PDF-FINAL100 DONE at sha AND SCENE-CREATE DONE for scope.scene AND SCHEMA-MIGRATE DONE, those producing instances named DONE at the pinned shas"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "scene_check.py absent (HELD naming SCHEMA-CHANGE); unit PDF not stamped final; scene already filled at this PDF sha; overlapping target_paths claim on the same unit file"
inputs: ["unit file @sha", "final PDF @sha (pages for this scene)", "standards visual, structure", "asset registry @sha (background pointers)"]
output: "one scenes[] entry filled carrying beat_ids explicitly (the contiguous range, in beat order — the field scene-note reads): background registered pointer or void state visible true|false, camera moves anchored {anchor, off} to words inside the range, light, material, grammar, background motion; scene_id set on exactly the beats in beat_ids; no stored time"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/scene_check.py <unit_file> --scene <scene_id> --registry <asset_registry> exits 0 (contiguous range, scene_id on exactly those beats, anchors inside range, background registered or visible false, no stored time) and scene-note binds the note to the unit file; check_all has zero scene checks and is not a deliverable proof; then a non-maker re-reads the PDF pages and records yes/no per field"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene", "source=[PDF-FINAL100 DONE instance @sha, SCENE-CREATE DONE instance @sha, SCHEMA-MIGRATE DONE instance @sha, unit file @sha, asset registry @sha]", "target_files=[<unit_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/scenes/<scene_index>, /unit/beats/<beat_index>/scene_id for each named beat index in the range, expanded at mint]", "may_create_paths=[/unit/scenes/<scene_index>/*]", "resolve={unit_file, lead_inbox, scene_id, scene_index, beat_ids=csv of the pinned range beat ids in order, beat_indices, asset_registry, before_dir, after_dir}"]
info_flow: "assets+PDF->JSON"
compartment: scene
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/scenes/<scene_index>", "check": "python3 plans/core/jobs/scene_check.py <unit_file> --scene <scene_id> --registry <asset_registry>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file> --before-dir <before_dir> --after-dir <after_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require scene,range,background,result --words result:3 && python3 plans/core/jobs/review_checks.py scene-note plans/hq/<lead_inbox>/<instance_id>-submit.md <unit_file> --scene <scene_id>"}]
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

# SCENE-FILL — Fill one scene: beat range, background state, camera and motion

## 1. Start
Fill one scene from its final PDF. Background is an element with visible/invisible state; the void is that state, never an image. A scene stores no time. HELD naming SCHEMA-CHANGE until scene_check.py lands with planted tests; a named check that cannot run never ships as ready.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. final PDF pages for this scene
2. unit file scenes[] and beats[]
3. injected standards visual, structure
4. asset registry entries named by the PDF

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Snapshot before_dir/after_dir from resolve (1 min): copy unit file to <before_dir> before any edit.
3. Fill scenes[<scene_index>] including its beat_ids field (exactly the pinned range, in order) and scene_id on exactly the named beat indices (4 min); anchors {anchor, off} name words inside the range and standards for offsets.
4. Run scene_check until exit 0 (2 min); note scene: <scene_id>, range: <beat_ids csv>, background: <registered pointer or void> exactly as in the unit file; scene-note binds the note only and is not range/registry proof (contiguity and registered-or-void are scene_check's planted tests); check_all is not scene proof and is not run as a deliverable.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- HELD until SCHEMA-CHANGE adopts scene_check.py (planted tests include noncontiguous range and unregistered background refusals); no instance mints before then and census counts this type held, not ready; scene-note alone is never read as range/registry proof
- scene_check exit 0: contiguous range, scene_id exactly on range beats, anchors inside, background registered or visible false, no stored time
- jobs.py check diff-scope exit 0 with resolved before/after dirs
- hq note scene, range and background equal the unit file values (scene-note binds note to unit only); unbound note values refuse; the filled scene carries beat_ids explicitly

## 5. Report + git stamp
Subject: `<instance_id> scene filled`
Trailers: `Job-Type: SCENE-FILL@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- scene_check.py missing at claim: HELD naming SCHEMA-CHANGE, counted held not ready in census, take other work; never mint around the missing checker.
