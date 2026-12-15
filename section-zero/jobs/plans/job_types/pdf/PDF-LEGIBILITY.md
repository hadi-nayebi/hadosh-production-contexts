---
type_id: PDF-LEGIBILITY
title: "Legibility proof phone size"
group: pdf
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-ASSEMBLE instance DONE at sha; reader is not maker"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-ASSEMBLE instance DONE at sha"]
output: "legibility checklist naming every panel pass or fail with rule and fix type, bound to PDF sha"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, checklist_file, pdf_sha, panel_ids, lead_inbox]
compartment: unit
info_flow: "transcript->PDF"
deliverables: [{"kind": "checklist", "path": "<checklist_file>", "check": "jq -e --arg sha <pdf_sha> --argjson ids <panel_ids> '.pdf_sha==$sha and ([.panels[].panel_id]|sort)==($ids|sort) and ([.panels[]|select(.verdict==\"fail\")|select(.fix_type==null)]|length==0)' <checklist_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# PDF-LEGIBILITY — Legibility proof phone size
## 1. Start
Legibility proof phone size. Ready when: PDF-ASSEMBLE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. read at phone size; balloon coverage; contrast. (~3 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- legibility checklist pass/fail with panels named.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-LEGIBILITY@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
