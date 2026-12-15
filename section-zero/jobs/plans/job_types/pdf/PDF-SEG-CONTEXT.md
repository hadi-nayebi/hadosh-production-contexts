---
type_id: PDF-SEG-CONTEXT
title: "Segment context pack"
group: pdf
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-SEGMENT instance DONE at source sha; segments.json and locked transcript present at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-SEGMENT instance DONE at sha", "segments.json at sha", "locked transcript at sha"]
output: "context pack file where every claim carries cite: <source> @<sha> and carry_in: line names previous segment state"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_dir, transcript, standards_file, context_pack, lead_inbox]
compartment: segment
info_flow: "transcript->PDF"
deliverables: [{"kind": "segments", "path": "<unit_dir>/segments.json", "check": "python3 plans/core/jobs/pdf_checks.py segments <unit_dir>/segments.json --transcript <transcript> --standards <standards_file>"}, {"kind": "context_pack", "path": "<context_pack>", "check": "grep -Eq '^cite: .+ @[0-9a-f]{7,40}$' <context_pack> && grep -q '^carry_in:' <context_pack>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# PDF-SEG-CONTEXT — Segment context pack
## 1. Start
Build the segment context pack. Ready only when PDF-SEGMENT instance is DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Harvest reference frames, invariant-rig rules and standards; write context pack with every claim as cite: <source> @<sha> and a carry_in: line naming previous segment state. (~5 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted uncited pack, missing carry_in and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-CONTEXT@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
