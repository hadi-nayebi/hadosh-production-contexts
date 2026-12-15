---
type_id: UNIT-SYNC-PDF
title: "Sync unit JSON vs PDF diff"
group: json
subgroup: production
version: 5
status: draft-for-review
kind: composite
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100 instance DONE at new_pdf_sha and SCHEMA-CHANGE/SCHEMA-MIGRATE instances DONE at shas; old PDF sha recorded; AND panel-diff checker DONE (probe: python3 plans/core/jobs/pdf_checks.py panel-diff --help exits 0) — until that probe passes HELD held_on panel-diff-checker, invented maps cannot seal on a CLAIMABLE instance"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, panel-diff checker probe fails (HELD held_on panel-diff-checker)"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-FINAL100 DONE at new_pdf_sha","SCHEMA-CHANGE and SCHEMA-MIGRATE DONE at shas","old PDF at old_pdf_sha"]
output: "unit fields match approved PDF panels; diff list set equals panel list"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, panel_ids_file, old_pdf_sha, new_pdf_sha, diff_record, lead_inbox, child_types, child_types_json, old_panel_map, new_panel_map, panel_ids_sha256]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "panel_order", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py ids <unit_file> /unit/scenes --equal <panel_ids_file> && test \"$(sha256sum <panel_ids_file> | cut -d' ' -f1)\" = \"<panel_ids_sha256>\" && jq -e -n --rawfile ids <panel_ids_file> --slurpfile new <new_panel_map> '($ids|split(\"\\n\")|map(select(length>0)))==($new[0]|keys_unsorted)'"}, {"kind": "diff_record", "path": "<diff_record>", "check": "jq -e --arg o <old_pdf_sha> --arg n <new_pdf_sha> --slurpfile old <old_panel_map> --slurpfile new <new_panel_map> --argjson types '<child_types_json>' 'def changed: [($old[0]|keys[]),($new[0]|keys[])]|unique|map(select($old[0][.]!=$new[0][.])); .old_sha==$o and .new_sha==$n and $o!=$n and (.changed_panels|sort)==(changed|sort) and (.minted|length)==(.changed_panels|length) and ([.minted[].panel_id]|sort)==(.changed_panels|sort) and all(.minted[]; (.instance_id|type==\"string\" and length>0) and (.type_id as $t|$types|index($t))) and (([.minted[].instance_id]|length)==([.minted[].instance_id]|unique|length))' <diff_record>"}, {"kind": "children_done", "path": "<unit_file>", "check": "python3 -c \"import json,subprocess,sys; minted=sorted(m['instance_id'] for m in json.load(open('<diff_record>'))['minted']); r=subprocess.run(['python3','plans/core/jobs/jobs.py','children','<instance_id>','--all-done','--expect-types','<child_types>'],capture_output=True,text=True); kids=sorted(l.split()[0] for l in r.stdout.splitlines() if len(l.split())==2 and l.split()[0]!='CHILDREN' and l.split()[1] in ('DONE','LANDED','CONDENSED')); sys.exit(0 if minted==kids and (minted and r.returncode==0 or not minted and not kids) else 1)\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# UNIT-SYNC-PDF — Sync unit JSON vs PDF diff
## 1. Start
Sync unit JSON vs PDF diff. Ready when: PDF change. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Diff record pdf_sync_<new_sha>.json {old_sha,new_sha,changed_panels[],minted[]} is HELD on panel-diff checker (plan job) if pdf_checks lacks it — verified at authoring: pdf_checks modes are segments/changes/assembled/apply-diff, no panel-diff, so the record check above is shape-only and the type stays HELD until the checker lands. Children are declared at mint; scene->panel mapping is ordered via panel_ids_file, never a sorted set. UNIT-STAMP80 dependency dropped.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Diff <old_panel_map> vs <new_panel_map> (panel_id -> content hash, generated from the PDF records at old/new sha; hand-written maps refuse via panel_ids sha pin): changed = added/removed/hash-differing panels. (~2 min)
3. Mint one child per changed panel only (types in <child_types>), record minted [{panel_id,instance_id,type_id}] in diff_record; empty changed_panels only when maps are identical. (~3 min)
4. Integrate children, panel order equals new PDF panel order, children_done check binds diff_record minted instance_ids to the actual DONE children of this instance (count and ids; FAKE ids refuse); identical maps = empty minted + zero children seals, changed panels require exactly those DONE children. (~1 min)
5. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- diff completeness recomputed from old/new panel maps (empty-diff plant refuses when maps differ); one minted child per changed panel, type in <child_types>, minted ids equal actual DONE children; empty diff (identical maps) seals with zero children; kind composite.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-SYNC-PDF@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
