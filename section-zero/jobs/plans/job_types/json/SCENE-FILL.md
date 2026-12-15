---
type_id: SCENE-FILL
title: "Fill one scene: beat range, background, visible state"
group: json
subgroup: visual-line-PDF-ready
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; lanes.yaml maps it to each lead's side chats
filter_tags: ["json", "visual-line", "scene", "atomic", "pdf-ready"]
ready_when: "unit PDF at 100% and unit file with beats[] exists"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit PDF below 100%; scene already filled for this beat range; another claim on the same scene"
inputs: ["unit file at sha", "approved unit PDF (scene's pages)", "standards groups: visual, structure"]
output: "one scenes[] entry filled: beat range, background pointer or void state, visible/invisible, background motion; each covered beat's scene_id set"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker: check_all exit 0; every beat in range has this scene_id and no beat outside it does; background is a pointer or the void state, never an inline decision"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.scene", "target_files=[<unit file>]", "target_paths=[/scenes/<n>, /beats/*/scene_id]", "source=[unit PDF @sha, unit file @sha]"]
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
done_at: ""
own_minutes: ""
attempts: 0
---

# SCENE-FILL — Fill one scene: beat range, background, visible state

## 1. Start
Fill one scene in a unit file from the approved PDF. A scene is a visual compartment over a beat range; the background is an element with a visible/invisible state, and the void is that state, not an image.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. approved unit PDF pages for this scene (visual descriptions beside panels)
2. unit file beats[] (ids and order)
3. plans/context/COMPARTMENT_HIERARCHY.md (scene/background rules)
4. injected standards groups: visual, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the PDF scene: beat range, background, motion; list the beat ids covered (2 min).
3. Write the scenes[] entry: id, beat range, background pointer or void, visible state, background motion from named standards (3 min).
4. Set scene_id on each covered beat; no other beat changes (1 min).
5. Run check_all.py on the unit file; expect exit 0 (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- check_all.py exit 0 on the unit file
- beats in range carry this scene_id; beats outside do not
- background is a registered pointer or the void state; no timing value stored in the scene

## 5. Report + git stamp
Subject: `<instance_id> fill scene from approved PDF`
Trailers: `Job-Type: SCENE-FILL@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
