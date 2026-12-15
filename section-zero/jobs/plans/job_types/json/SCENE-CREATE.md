---
type_id: SCENE-CREATE
title: "Create empty scene container"
group: json
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100 instance DONE at source sha, or recorded void decision in source; unit file exists at sha with flat scenes[] and beats[]"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [Execute, Reviews]
inputs: ["unit JSON at source sha", "PDF-FINAL100 instance DONE at sha or recorded void decision", "scene id, beat range and setting in scope"]
output: "exactly one new scene entry in flat scenes[] with pinned id, beat range, setting and state empty or provisional; no beat, scene or key outside target_paths changed"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "run every deliverable check; plant wrong beat range, wrong setting, filled state and empty note, each must refuse; pass only if all planted refuse and real checks pass"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, scene_id, beat_range, setting, state]
compartment: scene
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "scene_entry", "path": "<unit_file>", "check": "jq -e --arg id <scene_id> --arg setting <setting> --arg state <state> '[.scenes[]|select(.id==$id)]|length==1 and .[0].setting==$setting and .[0].state==$state' <unit_file>"}, {"kind": "beat_range", "path": "<unit_file>", "check": "jq -e --arg id <scene_id> --argjson lo <beat_lo> --argjson hi <beat_hi> '[.scenes[]|select(.id==$id)][0].beat_range==[$lo,$hi] and ([.beats[]|select(.scene_id==$id)]|length)==($hi-$lo+1)' <unit_file>"}, {"kind": "empty_state", "path": "<unit_file>", "check": "jq -e --arg id <scene_id> '[.scenes[]|select(.id==$id)][0]|(.background==null or .background==\"void\") and (.elements==[] or .elements==null)' <unit_file>"}, {"kind": "hq_note", "path": "plans/hq/inbox_noema/<instance_id>-submit.md", "check": "test -s plans/hq/inbox_noema/<instance_id>-submit.md && grep -q '[^[:space:]]' plans/hq/inbox_noema/<instance_id>-submit.md"}]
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
# SCENE-CREATE — Create empty scene container
## 1. Start
Create exactly one empty scene container in the unit's flat scenes[]. Ready only when the depends_on PDF-FINAL100 instance is DONE at the source sha, or the source records the void decision; otherwise HELD with held_on naming that exact instance or decision, seal BLOCKED, take other work. A superseded PDF sha is a sha mismatch, never a reason to proceed.
## 2. Context
Instance front matter with scene_id, beat_range, setting and state filled at mint; unit JSON at source sha; PDF-FINAL100 output or void decision; structure and visual standards injected whole (background belongs to the scene, void is its invisible state). If any instance_fill token is unresolved, stop: minting was defective, do not guess values.
## 3. Steps
1. Claim fresh-head first-commit-wins: commit claimed_by/claimed_at before work; if the claim commit loses the head race, re-read and take other work. (~1 min)
2. Read the unit file at source sha; confirm flat scenes[] and beats[], the scene_id is absent, and every beat in beat_range exists in order. (~2 min)
3. Append the scene entry with pinned id, beat_range, setting, state empty or provisional, background void or null, no elements; set scene_id on exactly the beats in range, touching no other beat, scene or key. (~3 min)
4. Run every deliverable check plus planted refusals: wrong range, wrong setting, filled state, empty note must each refuse. (~1 min)
5. Seal final commit touching exactly target_files (unit file, job file, hq note), read back at remote head byte-identical. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); no key added or removed outside the new scene entry and its beats' scene_id.
- Every deliverable check passes on the sealed files; planted wrong-range, wrong-setting, filled-state and empty-note inputs refuse.
- Empty-play is not claimed by this type; it is proven by the unit-level check that owns the compiler run.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:SCENE-CREATE@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report scene id, beat range, setting, state, source sha, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED with cause. Kill at 20 min: never merge partial, name step and cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
