---
type_id: MG-LABEL
title: "Label set for one scene from locked narration"
group: asset
subgroup: motion
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-LABEL) lists labels with anchor ids and stage, locked unit transcript at sha, anchor elements DONE, visual standards label_font/label_min_px/label_min_contrast/label_states; labels checker plan job DONE (else HELD held_on labels-check)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "label record text exact"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, transcript, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, label_file, transcript_sha, label_min_px, max_labels, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "labels", "path": "<label_file>", "check": "jq -e '(.labels|length>0 and length<=<max_labels>) and ([.labels[].id]|length==(unique|length)) and (.labels|all(.[];(.size_px>=<label_min_px>) and (.states|length>0))) and (.transcript_sha==\"<transcript_sha>\")' <label_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "labels", "path": "<label_file>", "check": "jq -e '(.labels|length>0 and length<=<max_labels>) and ([.labels[].id]|length==(unique|length)) and (.labels|all(.[];(.size_px>=<label_min_px>) and (.states|length>0))) and (.transcript_sha==\"<transcript_sha>\")' <label_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# MG-LABEL — Label set for one scene from locked narration
## 1. Start
Label set for one scene from locked narration. Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-LABEL) lists labels with anchor ids and stage, locked unit transcript at sha, anchor elements DONE, visual standards label_font/label_min_px/label_min_contrast/label_states; labels checker plan job DONE (else HELD held_on labels-check). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD on labels checker plan job (n-1753).
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, transcript, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes hq note. (~1 min)
2. Labels only from locked narration words, anchor ids from plan row, count within stage max, size/contrast/states from visual standards; render phone-width proof over scene still. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Unique ids, size floor, states present, count within max; HELD on labels checker until built, logic planted 7/7 in n-1753.
- Non-maker phone-legibility verdict >=8 for a new look.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-LABEL@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
