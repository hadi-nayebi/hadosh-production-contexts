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
  path: plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md --unit unit-09 --segment S5 --segment-index 5 --prev-segment S4 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37" --root . && test "$(grep -c ''^- Purpose: ''
    plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md)" = 1'
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-SEG-CONTEXT-U9S5-ravi-PROD-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-SEG-CONTEXT-U9S5-ravi-PROD-submit.md --instance PDF-SEG-CONTEXT-U9S5-ravi-PROD --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U9S5-ravi-PROD
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'PDF-SEG-CONTEXT context pack unit-09 S5 (beats B086.6) from graduated PDF-SEGMENT U9 output (identical both sides at confirmation); production run (Hadi 03:13 D21: graduated type, all remaining
  instances for this video minted; one run, side-chat agent review, no both-sides cross-run); output kept as real draft, not shown to Hadi before Unit 6 stamped'
source:
- path: plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
  sha: 589593996184f63b2319c49a0c17a88c38c2d8de
- path: plans/context/units/unit-09/TRANSCRIPT_LOCKED.md
  sha: c0e021955a241ad5c656ccdcf1f85d74431e20f1
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-09
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD.md
- plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
- plans/hq/inbox_ravi/PDF-SEG-CONTEXT-U9S5-ravi-PROD-submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U9-ravi-R6
- PDF-SEG-CONTEXT-U9S4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
done_at: '2026-12-16T11:45:33+00:00'
own_minutes: 1.2
attempts: 1
writer: Ravi
reviewer_writer: Ravi
side: ravi
priority: 53
run_kind: production
unit_dir: plans/context/units/unit-09
transcript: plans/context/units/unit-09/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
segment_index: 5
prev_segment: S4
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37
lead_inbox: inbox_ravi
history:
- 2026-12-16T08:25:31+00:00 PLANNED->PENDING minted
- 2026-12-16T08:26:46+00:00 PENDING->HELD waiting PDF-SEG-CONTEXT-U9S4-ravi-PROD
- '2026-12-16T08:32:17+00:00 HELD->ESCALATED producer held twice: PDF-SEG-CONTEXT-U9S4-ravi-PROD'
- '2026-12-16T09:37:21+00:00 ESCALATED->CLAIMABLE attempt 1: ENG-CHAINWAIT-0440 engine fix: readiness no longer escalates a chain held on live input producers (MAIN-0440a); back to HELD on its producer'
- 2026-12-16T09:37:23+00:00 CLAIMABLE->HELD waiting PDF-SEG-CONTEXT-U9S4-ravi-PROD
- 2026-12-16T11:43:48+00:00 HELD->CLAIMABLE inputs ready
- 2026-12-16T11:44:19+00:00 CLAIMABLE->CLAIMED by TestB-0643
- 2026-12-16T11:45:33+00:00 CLAIMED->RUNNING
- 2026-12-16T11:45:33+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
- 2026-12-16T11:57:39+00:00 SUBMITTED->IN_REVIEW by noema-queueR206
- 2026-12-16T11:57:39+00:00 IN_REVIEW->DONE
held_since: '2026-12-16T09:37:23+00:00'
held_count: 2
chain_strikes: 1
attempt_history:
- id: PDF-SEG-CONTEXT-U9S5-ravi-PROD
  by: ''
  at: '2026-12-16T09:37:21+00:00'
  verdict: killed/reactivated
  cause: 'ENG-CHAINWAIT-0440 engine fix: readiness no longer escalates a chain held on live input producers (MAIN-0440a); back to HELD on its producer'
changes:
- 'ENG-CHAINWAIT-0440 engine fix: readiness no longer escalates a chain held on live input producers (MAIN-0440a); back to HELD on its producer'
claimed_by: TestB-0643
claimed_at: '2026-12-16T11:44:19+00:00'
kill_at: '2026-12-16T12:04:19+00:00'
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
skill_sha: f3229ad058d438069458475f7cd86f74be709f92bc3f9d1b5493740948ad2a51
seal_output: /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-PROD/context_pack.md
reviewed_at: '2026-12-16T11:57:39+00:00'
review_wait_minutes: 12.1
review:
  by: noema-queueR206
  verdict: 'yes'
  evidence: 'hq_note exit 0, purpose-count=1, context_pack exit 1 only cite-root unprovisioned no clone; sample 5 claims 0 wrong: B086.6 narration verbatim in locked transcript, visual note matches, purpose
    present, standards cited, segment S5 panel P12'
  at: '2026-12-16T11:57:39+00:00'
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
