---
type_id: MG-RIG
title: "Parameterised rig (arrows, fan, sphere) from keyed standards"
group: asset
subgroup: motion
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-RIG) names panel cite and kind, BL-MODEL/MG-LABEL DONE when row depends, visual standards rig_arrow_count/rig_labels_early/rig_labels_later present (missing key STOP)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "rig record with invariant checks"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, rig_file, rig_arrow_count, rig_labels_max, lead_inbox]
compartment: unit
info_flow: "PDF->assets"
deliverables: [{"kind": "rig", "path": "<rig_file>", "check": "jq -e '(.kind|IN(\"arrows\",\"fan\",\"sphere\")) and (.arrow_count==<rig_arrow_count>) and (.labels|length<=<rig_labels_max>) and (has(\"times\")|not)' <rig_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "rig", "path": "<rig_file>", "check": "jq -e '(.kind|IN(\"arrows\",\"fan\",\"sphere\")) and (.arrow_count==<rig_arrow_count>) and (.labels|length<=<rig_labels_max>) and (has(\"times\")|not)' <rig_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
hadi_verdict: false
maker_run: ""
held_since: ""
held_minutes: 0
---
# MG-RIG — Parameterised rig (arrows, fan, sphere) from keyed standards
## 1. Start
Parameterised rig (arrows, fan, sphere) from keyed standards. Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-RIG) names panel cite and kind, BL-MODEL/MG-LABEL DONE when row depends, visual standards rig_arrow_count/rig_labels_early/rig_labels_later present (missing key STOP). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. No held checker named; rig record check runs today.
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes hq note. (~1 min)
2. Build rig for one row+kind; arrow count and label caps read from keyed visual standards at claim (never hard-coded in type); no stored times; fan tips span 3 axes, not coplanar; proof still dims/content. (~7 min)
3. Run checks, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Count equals standard, kind valid, labels within cap, no stored times; logic planted 7/7 in n-1754.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-RIG@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
