---
type_id: SCENE-FILL
title: "Fill one scene: beat range, background state, camera and motion"
group: json
subgroup: visual-line-pdf-ready
version: 2
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "scene", "atomic", "pdf-approved"]
ready_when: "the unit's PDF is stamped final (pdfscore.py <unit> stamped_final == true) AND the unit file has beats[] AND the scene id exists in scenes[] (SCENE-CREATE DONE) AND the unit file is on the scene schema (SCHEMA-MIGRATE DONE: scenes[], beat.scene_id, beat visuals/choreo) whose scene checks exist in check_all (SCHEMA-CHANGE DONE)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit file still on the pre-scene schema; unit PDF not stamped final; scene already filled at this PDF sha; another open claim whose target_paths overlap this one's on the same unit file (path-disjoint claims may run together once the queue's JSON path merge lands; until then the same unit file is serialized)"
inputs: ["unit file @sha", "the unit's final PDF @sha (pages for this scene)", "video + unit standards{} groups visual, structure", "asset registry (background pointers)"]
output: "one scenes[] entry filled: contiguous beat range, background pointer or void state with visible true|false, camera (with camera moves anchored {anchor, off} to words inside the range), light, material, grammar, background motion; scene_id set on every beat in the range"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/compartments/check_all.py --config <video config> exits 0, then a non-maker re-reads the PDF pages for this scene and records yes/no per field (range, background state, camera) in the review commit"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.scene", "source=[final PDF @sha, unit file @sha]", "target_files=[<unit file>]", "target_paths=[/unit/scenes/<k>, /unit/beats/<a..b>/scene_id]", "may_create_paths=[/unit/scenes/<k>/*]", "resolve={video config, unit file, lead inbox, and every index token in target_paths}"]
info_flow: "assets+PDF->JSON"
compartment: scene
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/scenes/<k>", "check": "python3 plans/core/compartments/check_all.py --config <video config>"}, {"kind": "json_path", "path": "<unit file>#/unit/beats/<a..b>/scene_id", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/scenes/<k>", "check": "python3 plans/core/compartments/check_all.py --config <video config>"}, {"kind": "json_path", "path": "<unit file>#/unit/beats/<a..b>/scene_id", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f"}]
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
Fill one scene of one unit from its final PDF. A scene is the visual compartment over a contiguous beat range: it owns background, camera, light, material and grammar. The background is an element with a visible/invisible state; the void is that state, never an image. A scene stores no time: its edges are the beats it covers, so an audio swap re-times it by calculation. Camera moves are scene depth: they live in scenes[<k>].camera, anchored to words of beats in the range.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit's final PDF pages for this scene (visual narration beside each panel)
2. unit file scenes[] and beats[] (ids, order, current scene_id)
3. plans/context/COMPARTMENT_HIERARCHY.md (scene and background rules)
4. injected standards groups visual, structure (video first, unit appended)
5. asset registry entries named by the PDF

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. From the PDF pages list the first and last beat id of this scene and the background, camera, light, material, grammar and motion the panels describe; a value with no PDF source is written as a finding, not guessed (2 min).
3. Write scenes[<k>]: range, background pointer or {visible:false}, camera and its moves (each anchored to a word in the range with a named off), light, material, grammar, motion, each referencing a named standard where one exists (3 min).
4. Set scene_id on beats a..b only; target_paths name exactly those indices (1 min).
5. Run check_all.py and jobs.py check; expect exit 0 on both (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- check_all.py exit 0
- jobs.py check exit 0 (diff inside target_paths)
- every value in scenes[<k>] cites a PDF panel or a named standard
- no time value stored in the scene
- check_all.py: exit 0: one scene per beat, contiguous ranges, no scene straddles units, background is a registered pointer or void
- jobs.py: exit 0: diff inside target_paths only

## 5. Report + git stamp
Subject: `<instance_id> fill scene from final PDF`
Trailers: `Job-Type: SCENE-FILL@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: scene k, beat range, background state, findings with no PDF source

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- PDF does not show a value the scene needs → finding in the submit note naming the panel; the field stays empty and check_all flags it; never invent.
