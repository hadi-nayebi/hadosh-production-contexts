---
type_id: PDF-APPLY
title: "Apply one feedback item"
group: pdf
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-STAMP80 instance DONE at sha naming feedback item and Hadi ref"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-STAMP80 instance DONE at sha", "feedback item id", "Hadi ref"]
output: "feedback item closed, before/after diff only allowed panels, new PDF sha recorded"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, pdf_file, before_sha, item_id, hadi_ref, lead_inbox]
compartment: unit
info_flow: "transcript->PDF"
deliverables: [{"kind": "apply_diff", "path": "<pdf_file>", "check": "python3 plans/core/jobs/pdf_checks.py apply-diff <pdf_file> --before-sha <before_sha> --item <item_id>"}, {"kind": "hadi_ref", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <hadi_ref> plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# PDF-APPLY — Apply one feedback item
## 1. Start
Apply one feedback item. Ready when: PDF-STAMP80. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. apply one item; re-render affected pages. (~3 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- item closed with before/after; no other changes.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-APPLY@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
