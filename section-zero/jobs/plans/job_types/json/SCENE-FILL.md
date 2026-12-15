---
type_id: SCENE-FILL
title: "Fill one scene: beat range, background state, camera and motion"
group: json
subgroup: visual-line-pdf-ready
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "scene", "atomic", "pdf-approved"]
ready_when: "HELD, not ready and counted held in census, until SCHEMA-CHANGE adopts plans/core/jobs/scene_check.py (landed with planted tests: pinned range exact, noncontiguous and unregistered background refuse, exact filled record, anchors to real words inside the range, background exact {pointer, visible} registered background-kind or void, no stored time under renamed forms, duplicate JSON keys refused) before any instance mints; then PDF-FINAL100 DONE at sha AND SCENE-CREATE DONE for scope.scene AND SCHEMA-MIGRATE DONE, those producing instances named DONE at the pinned shas, AND the visual standards carry anchor_off_max_s (V36)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "scene_check.py absent (HELD naming SCHEMA-CHANGE); unit PDF not stamped final; scene already filled at this PDF sha; overlapping target_paths claim on the same unit file"
inputs: ["unit file @sha", "final PDF @sha (pages for this scene)", "standards visual, structure", "asset registry @sha (background entries carry id, kind: background, status)"]
output: "one scenes[] entry filled as exactly {id, beat_ids, background, setting, state, camera, light, material, grammar, motion}: beat_ids exactly the pinned range in order; background exactly {pointer: <registered background-kind asset id or void>, visible: true|false} with void carrying visible false and a registered pointer visible true; camera a non-empty list of moves exactly {anchor: <beat_id>:<word in that beat>, off: bounded number within anchor_off_max_s or std:<name>, move: <words>}; light, material, grammar, motion, setting, state non-empty strings; scene_id set on exactly the beats in beat_ids; no stored time under any key spelling"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/scene_check.py <unit_file> --scene <scene_id> --registry <asset_registry> --beat-ids <beat_ids> --off-max <anchor_off_max_s> exits 0 (pinned range exact, exact filled record, scene_id on exactly those beats, camera anchors to real words inside the range with bounded offsets, background exact shape registered background-kind or void, duplicate registry ids and duplicate JSON keys refused, no stored time renamed or string forms) and scene-note with the same pinned range binds the strict note to the unit file; check_all has zero scene checks and is not a deliverable proof; then a non-maker re-reads the PDF pages and records yes/no per field"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene", "source=[PDF-FINAL100 DONE instance @sha, SCENE-CREATE DONE instance @sha, SCHEMA-MIGRATE DONE instance @sha, unit file @sha, asset registry @sha]", "target_files=[<unit_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/scenes/<scene_index>, /unit/beats/<beat_index>/scene_id for each named beat index in the range, expanded at mint]", "may_create_paths=[/unit/scenes/<scene_index>/*]", "resolve={unit_file, lead_inbox, scene_id, scene_index, beat_ids=csv of the pinned range beat ids in order, beat_indices, asset_registry, before_dir, after_dir, anchor_off_max_s=standards.visual.anchor_off_max_s (V36)}"]
info_flow: "assets+PDF->JSON"
compartment: scene
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/scenes/<scene_index>", "check": "python3 plans/core/jobs/scene_check.py <unit_file> --scene <scene_id> --registry <asset_registry> --beat-ids <beat_ids> --off-max <anchor_off_max_s>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file> --before-dir <before_dir> --after-dir <after_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require scene,range,background,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/review_checks.py scene-note plans/hq/<lead_inbox>/<instance_id>-submit.md <unit_file> --scene <scene_id> --beat-ids <beat_ids>"}]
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
3. Fill scenes[<scene_index>] as exactly {id, beat_ids, background, setting, state, camera, light, material, grammar, motion} with beat_ids exactly the pinned range in order and scene_id on exactly the named beat indices (4 min); background exactly {pointer, visible}, void with visible false; camera moves {anchor, off, move} anchor to real words inside the range, off bounded by anchor_off_max_s or std:<name>; no stored time under any spelling.
4. Run scene_check with the pinned --beat-ids and --off-max until exit 0 (2 min); note instance, scene: <scene_id>, range: <beat_ids csv>, background: <pointer or void>, result exactly as in the unit file, strict known-key lines only; scene-note binds the note to the unit and the pinned range; check_all is not scene proof and is not run as a deliverable.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- HELD until SCHEMA-CHANGE adopts scene_check.py (planted tests include pinned-range, noncontiguous range and unregistered background refusals); no instance mints before then and census counts this type held, not ready; scene-note alone is never read as range/registry proof
- scene_check exit 0 with pinned --beat-ids/--off-max: filled range exactly the pinned range in order, exact filled record with camera/light/material/grammar/motion present and correctly typed, anchors to real words inside the range, background exact {pointer, visible} registered background-kind or void visible false, duplicate registry ids and duplicate JSON keys refused, no stored time under renamed/string forms, duplicated beat records and adjacent scenes claiming the same beats refused
- jobs.py check diff-scope exit 0 with resolved before/after dirs, strict JSON and duplicate YAML front-matter keys refused
- hq note strict known keys at <instance_id>-submit.md: scene, range and background equal the unit file values and the pinned range (scene-note), positive negation-aware result, asset_checks note --no-failed --exact-keys exit 0; the filled scene carries beat_ids explicitly

## 5. Report + git stamp
Subject: `<instance_id> scene filled`
Trailers: `Job-Type: SCENE-FILL@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- scene_check.py missing at claim: HELD naming SCHEMA-CHANGE, counted held not ready in census, take other work; never mint around the missing checker.
