---
type_id: UNIT-FILL-PDF
title: "Fill unit visual from PDF"
group: json
subgroup: production
version: 8
ab_role: none
ab_existing: refuse
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100 instance DONE at source sha emitting panel_map {scene_id:{panel_id,setting,background,asset_id (null when the panel names no asset yet)}} at sha AND SCENE-CREATE instances DONE at sha for every scene_id in panel_map; unit file present at sha; AND panel_map emitted by a named producer record at sha — until the PDF-ASSEMBLE panel_map producer lands, HELD held_on panel-map-producer, hand-written maps cannot seal on a CLAIMABLE instance"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, or panel_map has no producer record at sha (HELD held_on panel-map-producer)"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-FINAL100 instance DONE at sha emitting panel_map at sha", "SCENE-CREATE instances DONE at sha for every panel_map scene_id", "unit JSON at sha"]
output: "every scene/visual field either matches its mapped PDF panel or is a named placeholder citing that panel; no field outside target_paths changed"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, panel_map, scene_count, threshold (max scenes per instance, a number filled at mint; check refuses scene_count above it), lead_inbox]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "panel_fields", "path": "<unit_file>", "check": "jq -e --slurpfile map <panel_map> --argjson n <scene_count> --argjson threshold <threshold> '(.unit.scenes|length)==$n and $n<=$threshold and ([.unit.scenes[].id]|sort)==($map[0]|keys|sort) and ([$map[0][]|.background]|all(.==\"void\")) and ([.unit.scenes[]|.id as $id|$map[0][$id] as $p|select(.setting!=$p.setting or .background!=$p.background or (if .state==\"placeholder\" then (.placeholder_for!=$p.panel_id or .visual!=null) else ($p.asset_id==null or .visual.asset_id!=$p.asset_id) end))]|length==0)' <unit_file>"}, {"kind": "placeholders_named", "path": "<unit_file>", "check": "jq -e --slurpfile map <panel_map> '[.unit.scenes[]|select(.state==\"placeholder\")|.id as $id|select(.placeholder_for!=$map[0][$id].panel_id)]|length==0' <unit_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result && grep -Eq '^result: ([A-Za-z0-9_-]+ ){4}[A-Za-z0-9_-]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# UNIT-FILL-PDF — Fill unit visual from PDF
## 1. Start
Fill unit visual fields from the approved PDF. Ready only when the depends_on PDF-FINAL100 instance is DONE at the source sha, the panel map is present at sha, and SCENE-CREATE instances are DONE at sha for every scene_id in the panel map; otherwise HELD naming the missing instance, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. panel_map producer does not exist yet: PDF-FINAL100 emits no panel_map (r9-1), so the type is HELD held_on panel-map-producer until PJ-PANELMAP-1 lands the PDF-ASSEMBLE panel_map record and PJ-PANELMAP-2 repoints this type at it, dropping setting/background/asset_id from the map (ratified r-869); interim background domain is void only (V6), panel_fields refuses any other map background and scene producer is SCENE-CREATE, both named in ready_when. Scenes arrive in the one agreed shape (background, beat_ids, elements, id, placeholder_for, setting, state, visual); this type fills background/placeholder_for/visual in place and adds or removes no key. Placeholder means asset missing only: setting/background still filled from map, state placeholder, placeholder_for exactly its own scene's panel_id, visual null. A filled scene must cite the mapped panel asset exactly (visual.asset_id == panel_map asset_id, non-null); an invented visual, a placeholder citing another scene's panel, and a non-placeholder scene with empty visual all refuse. A/B (Hadi 2026-12-15 21:07, AB_MODEL row): ab_role none, ab_existing refuse — this type fills the base unit file from the stamped PDF, which does not fork; if a variant fork is open on the unit, refuse/HELD naming the fork instead of filling either side, and a variant unit is filled only after the fork resolves (its own instance against its own stamped PDF). threshold is a number (max scenes per instance) filled at mint and enforced by the panel_fields check (scene_count <= threshold); split into more instances before mint when the unit exceeds it.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. For each scene in panel_map order: set setting/background from its mapped panel; where the panel names no asset yet (asset_id null), set state placeholder with placeholder_for citing its own panel id and visual null; where asset_id is named, set visual.asset_id to exactly that asset. Sized per scene: scene_count must not exceed the minted threshold (check-enforced); if it does, stop — the instance was mis-minted, split before claim instead of rushing. (~7 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Every deliverable check passes; planted field contradicting its panel, invented visual asset, placeholder citing another scene's panel, non-placeholder empty visual, scene_count above threshold and one-word result note each refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-FILL-PDF@v8 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
