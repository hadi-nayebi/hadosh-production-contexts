---
type_id: TX-AMEND
title: "Apply Hadi-approved wording change"
group: transcript
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "source carries Hadi approval message reference and exact approved text at sha; locked transcript present at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [transcript, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["Hadi approval message reference", "exact approved text", "locked transcript at sha", "dependents fan-out by source sha"]
output: "locked text matches approval; changelog entry; dependents invalidated list"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript]
instance_fill: [objective, source, scope, target_files, target_paths, transcript_file, approved_text_file, changelog_file, hadi_ref, approval_record]
compartment: unit
info_flow: "transcript"
deliverables: [{"kind": "approval_record", "path": "<approval_record>", "check": "jq -e --arg ref <hadi_ref> '.hadi_ref==$ref and (.approved_text|length>0) and (.source==\"hadi-message\")' <approval_record>"}, {"kind": "approved_text", "path": "<transcript_file>", "check": "grep -F -f <approved_text_file> <transcript_file>"}, {"kind": "changelog", "path": "<changelog_file>", "check": "grep -q <hadi_ref> <changelog_file>"}, {"kind": "invalidated_list", "path": "plans/hq/inbox_noema/<instance_id>-submit.md", "check": "grep -q 'invalidated:' plans/hq/inbox_noema/<instance_id>-submit.md && grep -q '[^[:space:]]' plans/hq/inbox_noema/<instance_id>-submit.md"}]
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
# TX-AMEND — Apply Hadi-approved wording change
## 1. Start
Apply one Hadi-approved wording change to one unit. Ready only when source carries the Hadi approval message reference and exact approved text; without a verified approval record matching hadi_ref HELD naming it; an invented reference with no record refuses. Locked words change only as A/B alternate unless the approval explicitly unlocks.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Apply approved text exactly as alternate, or into locked file only if approval unlocks; write changelog entry citing hadi_ref; list dependents invalidated by source-sha fan-out in submit note. (~6 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted unapproved wording, missing changelog ref and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:TX-AMEND@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
