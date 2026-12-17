---
type_id: PDF-SEG-CONTEXT
title: Segment context pack
group: pdf
subgroup: production
version: 12
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: depends_on PDF-SEGMENT instance DONE at source sha; pdf_checks segments <unit_dir>/segments.json --transcript <transcript> --standards <standards_file> exits 0 at source sha; locked transcript
  present at sha; previous segment PDF-SEG-CONTEXT instance DONE at sha when segment_index > 1
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
side_chats:
- builder
- reviewer
inputs:
- PDF-SEGMENT instance DONE at sha
- segments.json at sha
- locked transcript at sha
output: 'context pack file: header unit/segment/segment_index equals scope, every claim line ends cite: <repo-path> @<sha> resolving in git, carry_in: none only at segment_index 1 else names previous segment
  in same unit, exactly one cited ''- Purpose: <story purpose> cite: <repo-path> @<sha>'' claim (r-933: DRAFT copies purpose verbatim from the pack, a pack without one forces a structural purpose downstream);
  proven by pdf_checks context plus the purpose-count grep in the deliverable check'
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: sample 5 claims from the pack (not the report), resolve each cite at its sha; pass only if <=1/5 wrong, with evidence
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
instance_fill:
- objective
- source
- scope (scope.unit canonical unit-NN, two digits, e.g. unit-06; U6/unit-6/unit-006 refuse at seal)
- target_files
- target_paths
- unit_dir
- transcript
- standards_file
- context_pack
- segment_index
- prev_segment
- git_root (fill '.' — the picking lane's sync root; NEVER a machine absolute path
- mint refuses it queueR159; pdf_checks resolves $SZ_GIT_ROOT/.git ancestors
- lane sync provisions the cited repo)
- standards_ids (space-joined ids, e.g. T1 T2 V5 V7; the deliverable check quotes it so the space form stays one argument)
- lead_inbox
ab_role: none
ab_existing: refuse
compartment: segment
info_flow: transcript->PDF
deliverables:
- kind: context_pack
  path: plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md --unit unit-04 --segment S1 --segment-index 1 --prev-segment none --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37" --root . && test "$(grep -c ''^- Purpose: ''
    plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md)" = 1'
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-CONTEXT-U4S1-noema-CAL-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-CONTEXT-U4S1-noema-CAL-submit.md --instance PDF-SEG-CONTEXT-U4S1-noema-CAL --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U4S1-noema-CAL
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'PDF-SEG-CONTEXT context pack unit-04 S1 (beats B036 B037) from the approved-page segmentation; CALIBRATION (deviation C173, Hadi 2026-12-16 12:53 + 13:54; no star, no production): expected output
  is the same kind as approved Unit 4 page 2 (unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d7, panels P1-P4): fully raster comic panels, hand-lettered speech balloons drawn on the art (no typed captions under
  panels), warm illustrated workshop set continuous with Units 1-4, per-panel footer ''Pn · Bnnn · spoken … · frame …''. Scored against that page by a non-maker.'
source:
- path: plans/plan/calibration/C173/unit-04-approved-S1-segments.json
  sha: a4f216bcbb90da61da2a590e40bc0bc9297466ee
- path: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
  sha: d69ac59501487d46cd37bf0628a1c75f516fa998
- path: plans/context/STANDARDS.draft.json
  sha: adc2efa65dbe670ad9ad9750bf4a9a50335ef394
- path: plans/context/units/unit-04-APPROVED-v7.pdf
  sha: 706cbec7149886cda5eea1fecb4657dc37e8ca79
- path: plans/context/units/unit-04/desc_v7.json
  sha: 75b3bcaea632df45f8ab7e5d751d062bc989ebe4
scope:
  video: section-zero
  unit: unit-04
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL.md
- plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
- plans/hq/inbox_noema/PDF-SEG-CONTEXT-U4S1-noema-CAL-submit.md
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Execute-0325
claimed_at: '2026-12-17T08:31:40+00:00'
done_at: '2026-12-17T08:33:21+00:00'
own_minutes: 1.7
attempts: 1
writer: Noema
reviewer_writer: Ravi
side: noema
priority: 30
run_kind: test
lead_inbox: inbox_noema
calibration: C173
unit_dir: plans/context/units/unit-04
transcript: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
segment_index: 1
prev_segment: none
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37
input_sha: 8060e3ba565c4fefa6b60505d98e1fa4f7ec7fe4
history:
- 2026-12-17T04:24:55+00:00 PLANNED->PENDING minted
- 2026-12-17T04:27:11+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T04:27:11+00:00 CLAIMABLE->CLAIMED by Forward-2326
- 2026-12-17T04:50:13+00:00 CLAIMED->KILLED passed kill_at 2026-12-17T04:47:11+00:00 (20 min)
- 2026-12-17T05:08:32.933970+00:00 KILLED->CLAIMABLE reactivated objquest34: cause no-seal lane timeout (attempts 0, no context_pack/submit landed, inputs pinned depends_on []); change different worker,
    Forward-2326 excluded, Execute lane next claim; never unchanged
- 2026-12-17T08:31:40+00:00 CLAIMABLE->CLAIMED by Execute-0325
- 2026-12-17T08:33:21+00:00 CLAIMED->RUNNING
- 2026-12-17T08:33:21+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
- 2026-12-17T08:37:15+00:00 SUBMITTED->IN_REVIEW by ravi-Context-agent
- 2026-12-17T08:37:15+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T08:51:40+00:00'
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
killed_count: 1
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
reviewed_at: '2026-12-17T08:37:15+00:00'
review_wait_minutes: 3.9
review:
  by: ravi-Context-agent
  verdict: 'yes'
  evidence: checks 2/2 context pack B036 B037 P1-P4 Context 0335
  at: '2026-12-17T08:37:15+00:00'
---
# PDF-SEG-CONTEXT — Segment context pack
## 1. Start
Build the segment context pack. Ready only when PDF-SEGMENT instance is DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: <scope.unit>/<scope.segment> in the deliverable check substitute from mint scope at mint (jobs.py resolve scope.*); a minted check still carrying a <scope.*> token is a mint defect, stop. ab_role none / ab_existing refuse: one pack per segment per source sha; refuse when a variant fork is open on the segment. target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Harvest reference frames, fixed camera/rig rules named in injected visual standards, and standards; pack shape: header lines unit:/segment:/segment_index: equal to scope (unit canonical unit-NN only; pdf_checks context refuses any other spelling in header or --unit), a 'standards: <ids>' line whose token set equals minted standards_ids (space-joined, from injected transcript+visual groups, e.g. standards_ids = 'T1 T2 V5 V7' and the pack line reads 'standards: T1 T2 V5 V7'; the deliverable check quotes "<standards_ids>" so the space form is one argument, never unquoted argv splitting), carry_in: none at segment_index 1 else carry_in: <unit>/<prev_segment> <state> (first token exact), exactly one '- Purpose: <story purpose> cite: <repo-path> @<sha>' claim naming what the segment does in the story (never structural 'Segment S1 holds beats...' wording; DRAFT copies this line verbatim as panel purpose, r-933), then each other claim as one '- <claim> cite: <repo-path> @<sha>' line (repo-path is relative to the repository root, e.g. section-zero/jobs/plans/...; it must exist at that commit in <git_root>). Every non-empty line is a named header line or a cited '- ' claim; uncited prose refuses (r4). prev_segment fill is 'none' at index 1, else previous segment id; mint STOP if missing. (~5 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; pdf_checks context refuses fake cite, uncited claim, non-claim prose line, duplicate header, carry_in substring (U10/seg-10 for U1/seg-1), standards ids != minted set (X9 Z9 plant), header segment != scope, non-canonical unit spelling in header or --unit (U6/unit-6/unit-006 plants, r7); CRLF pack passes; empty note refuses; good pack with space-joined standards_ids substituted into the quoted check exits 0 (r5: unquoted space form exited 2 'unrecognized arguments'); pack with no Purpose claim or two Purpose claims refuses (r-933 plants: Ravi U8S1 R5 pack purpose count 0, Noema U8S1 R5 pack count 1).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-CONTEXT@v12 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
