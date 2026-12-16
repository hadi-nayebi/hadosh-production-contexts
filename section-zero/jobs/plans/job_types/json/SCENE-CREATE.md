---
type_id: SCENE-CREATE
title: "Create empty scene container"
group: json
subgroup: production
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100, PDF-SEGMENT, BEAT-CREATE, SCHEMA-CHANGE, SCHEMA-MIGRATE and UNIT-CREATE instances DONE at source shas (beat range from PDF-SEGMENT segments.json segment beat run, beat containers from BEAT-CREATE, setting from PDF-FINAL100 panel_map; no recorded-void branch); unit file exists at sha with .unit.scenes[] and .unit.beats[]"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["unit JSON at source sha", "PDF-FINAL100 instance DONE at sha (panel_map setting, pdf_final_instance file)", "PDF-SEGMENT segments.json at sha (segment beat run = beat_ids source)", "BEAT-CREATE beat containers in unit beats[] at sha", "scene id, beat range and setting in scope"]
output: "exactly one new scene entry in flat scenes[] with pinned id, beat range, setting and state empty or provisional; no beat, scene or key outside target_paths changed"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "run every deliverable check; plant wrong beat range, wrong setting, filled state and empty note, each must refuse; pass only if all planted refuse and real checks pass"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, before_file, scene_id, scene_idx (append index = before scenes length, resolved at mint), beat_ids, beat_scene_id_paths (comma-joined quoted per-beat pointers \"/unit/beats/<idx>/scene_id\" for exactly beat_ids, resolved at mint), setting, state, pdf_final_instance, lead_inbox]
compartment: scene
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "scene_entry", "path": "<unit_file>", "check": "jq -e --arg id <scene_id> --arg setting <setting> --arg state <state> --argjson ids <beat_ids> '[.unit.scenes[]|select(.id==$id)]|length==1 and (.[0]|keys|sort)==[\"background\",\"beat_ids\",\"elements\",\"id\",\"placeholder_for\",\"setting\",\"state\",\"visual\"] and .[0].setting==$setting and .[0].state==$state and ($state==\"empty\" or $state==\"provisional\") and .[0].beat_ids==$ids' <unit_file>"}, {"kind": "beat_ids_exact", "path": "<unit_file>", "check": "jq -e --arg id <scene_id> --argjson ids <beat_ids> '([.unit.beats[].id]) as $all | ($ids|length>0) and ([.unit.beats[]|select(.scene_id==$id)|.id]==$ids) and ([$ids[] as $b|$all|index($b)] as $ix | $ix==[range($ix[0];$ix[0]+($ids|length))]) and ([.unit.scenes[]|select(.id!=$id)|.beat_ids[]|select(. as $b|$ids|index($b))]|length==0)' <unit_file>"}, {"kind": "no_dangling", "path": "<unit_file>", "check": "jq -e '([.unit.scenes[].id]) as $s | ([.unit.beats[]|select(.scene_id!=null)|select(.scene_id as $x|$s|index($x)|not)]|length==0) and ([.unit.scenes[] as $sc | $sc.beat_ids[] as $b | [.unit.beats[]|select(.id==$b)] | select(length!=1 or .[0].scene_id!=$sc.id)]|length==0)' <unit_file>"}, {"kind": "empty_state", "path": "<unit_file>", "check": "jq -e --arg id <scene_id> '[.unit.scenes[]|select(.id==$id)][0]|(.background==\"void\") and (.elements==[]) and (.placeholder_for==null) and (.visual==null)' <unit_file>"}, {"kind": "diff_scope", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py diff-scope --before <before_file> --after <unit_file> --paths '[\"/unit/scenes/<scene_idx>\",<beat_scene_id_paths>]' --require-change"}, {"kind": "pdf_gate", "path": "<pdf_final_instance>", "check": "grep -Eq '^type_id: PDF-FINAL100$' <pdf_final_instance> && grep -Eq '^lifecycle: DONE$' <pdf_final_instance>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result && grep -Eq '^result: ([A-Za-z0-9_-]+ ){4}[A-Za-z0-9_-]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
Create exactly one empty scene container in the unit's flat scenes[]. Ready only when the depends_on PDF-FINAL100 instance is DONE at the source sha, otherwise HELD with held_on naming that exact instance, seal BLOCKED, take other work. A superseded PDF sha is a sha mismatch, never a reason to proceed.
## 2. Context
Instance front matter with scene_id, beat_ids, setting and state filled at mint; unit JSON at source sha; PDF-FINAL100 output (pdf_final_instance DONE, bound by the pdf_gate deliverable; no recorded-void branch), PDF-SEGMENT segments.json beat run and BEAT-CREATE beat containers; structure and visual standards injected whole (background belongs to the scene, void is its invisible state). If any instance_fill token is unresolved, stop: minting was defective, do not guess values.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Diff-scope: scene_idx and beat_scene_id_paths are resolved at mint (append index; one /unit/beats/<idx>/scene_id pointer per beat in beat_ids), so diff_scope allows only the new scene entry and those scene_id leaves — a beat text/audio edit in the same commit refuses. Scene entry key set is exact (background, beat_ids, elements, id, placeholder_for, setting, state, visual) — the one agreed scene shape UNIT-FILL-PDF fills in place (background, placeholder_for, visual already present, null until filled), so a fill adds and removes no key; an extra or missing key refuses. before_file is the unit file at source sha, materialised at claim. No recorded-void branch: PDF-FINAL100 DONE at sha or HELD.
## 3. Steps
1. Claim fresh-head first-commit-wins: commit claimed_by/claimed_at before work; if the claim commit loses the head race, re-read and take other work. (~1 min)
2. Read the unit file at source sha; confirm flat scenes[] and beats[], the scene_id is absent, and every beat in beat_ids exists in order. (~2 min)
3. Append the scene entry with pinned id, beat_ids, setting, state empty or provisional, background void (one spelling), no elements, placeholder_for null, visual null; set scene_id on exactly the beats in range, touching no other beat, scene or key. (~3 min)
4. Run every deliverable check plus planted refusals: wrong range, wrong setting, filled state, extra scene key, beat text edit outside scene_id leaves, one-word result note must each refuse. (~1 min)
5. Seal final commit touching exactly target_files (unit file, job file, hq note), read back at remote head byte-identical. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); no key added or removed outside the new scene entry and its beats' scene_id.
- Every deliverable check passes on the sealed files; planted wrong-range, wrong-setting, filled-state, extra-key, beat-text-edit and one-word-note inputs refuse.
- Empty-play is not claimed by this type; it is proven by the unit-level check that owns the compiler run.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:SCENE-CREATE@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report scene id, beat range, setting, state, source sha, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED with cause. Kill at 20 min: never merge partial, name step and cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
