---
type_id: PDF-ASSEMBLE
title: "Assemble unit PDF"
group: pdf
subgroup: production
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-SEG-IMAGE instances DONE at shas for every segment AND UNIT-SCORE instance DONE at sha (page 1 score/changes/gaps producer)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-SEG-IMAGE instances DONE at shas for every segment in segment_ids", "UNIT-SCORE instance DONE at sha"]
output: "assembled PDF opens, page count from panels_per_page, page 1 carries score changes gaps, sha256 recorded in record file (pdf_sha key) for LEGIBILITY/FRESH binding"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, pdf_file, record_file, expected_pages, segment_ids, lead_inbox]
compartment: unit
info_flow: "transcript->PDF"
deliverables: [{"kind": "pdf", "path": "<pdf_file>", "check": "python3 plans/core/jobs/pdf_checks.py assembled <pdf_file> --pages <expected_pages> --require-page1 score,changes,gaps"}, {"kind": "sha_record", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> pdf_sha <pdf_file>"}, {"kind": "segment_coverage", "path": "<record_file>", "check": "grep -Fxq 'segment_ids: <segment_ids>' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# PDF-ASSEMBLE — Assemble unit PDF
## 1. Start
Assemble unit PDF. Ready when: PDF-SEG-IMAGE for every segment AND UNIT-SCORE (page 1 producer); assembling before the score exists is refused at claim, not improvised. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Assemble PDF in segment_ids story order, each segment exactly once; page 1 carries the score value, changes and gaps copied from the UNIT-SCORE record (producer DONE at sha, named in depends_on) - marker words alone are not the values, reviewer samples page 1 against that record; expected_pages = 1 + ceil(panel_count / panels_per_page) derived at mint, panels_per_page from injected visual standards, STOP if that standard is missing; write record file with pdf_sha: full sha256 line and segment_ids: <segment_ids> exact line (JSON array literal, story order). Declared segment order is machine-checked; that the PDF pages truly follow it is reviewer-judged against the segment images. (~6 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted wrong page count, page 1 missing score/changes/gaps, sha record not matching PDF, duplicate/missing/reordered segment_ids line and empty note refuse; planted duplicate-segment assembly at the same page count passed v3 (no segment coverage check existed).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-ASSEMBLE@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
