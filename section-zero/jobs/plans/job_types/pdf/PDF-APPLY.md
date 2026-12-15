---
type_id: PDF-APPLY
title: "Apply one feedback item"
group: pdf
subgroup: production
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-STAMP80 instance DONE at sha naming feedback item and verdict ref"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-STAMP80 instance DONE at sha", "feedback item id", "verdict ref"]
output: "feedback item closed, before/after diff only allowed pages, new PDF sha recorded in record file (pdf_sha key); before_sha produced by PDF-ASSEMBLE sha record, 64-hex format"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "non-maker samples the applied change against the feedback item text itself (item_id from PDF-STAMP80): allowed-page diff must be the item change, not arbitrary text; plus 5 report claims, pass only if <=1/5 wrong"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, pdf_file, record_file, before_file, before_sha, allowed_pages, item_id, verdict_ref, lead_inbox]
compartment: unit
info_flow: "transcript->PDF"
deliverables: [{"kind": "apply_diff", "path": "<pdf_file>", "check": "python3 plans/core/jobs/pdf_checks.py apply-diff <pdf_file> --before-sha <before_sha> --item <item_id> --before-file <before_file> --allowed-pages <allowed_pages>"}, {"kind": "sha_record", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> pdf_sha <pdf_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result,verdict_ref,item_id --expect verdict_ref=<verdict_ref>,item_id=<item_id> && grep -qx \"instance: <instance_id>\" plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Eq '^result: ([A-Za-z]+ ){4,}[A-Za-z]+$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Apply one item; re-render only allowed_pages; write record file with pdf_sha: full sha256 of new PDF; submit note carries exact lines instance:/item_id:/verdict_ref: bound by container note --expect plus grep -qx, and result: with five or more words; before_sha and before_file come from the same PDF-ASSEMBLE producer record (apply-diff recomputes sha256(before_file) == before_sha, a copied-after before file with fake sha refuses). (~3 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted diff outside allowed_pages, unchanged sha, before-file copy-of-after with fake before_sha, sha record mismatch, verdict_ref/item_id mismatch, prose-only instance mention, result: x and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-APPLY@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
