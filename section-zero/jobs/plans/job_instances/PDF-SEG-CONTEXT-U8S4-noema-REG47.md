---
type_id: PDF-SEG-CONTEXT
title: Segment context pack
group: pdf
subgroup: production
version: 12
status: draft-for-review
graduated_version: 12
graduated_at: '2026-12-16T11:08:01+00:00'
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
  path: plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md --unit unit-08 --segment S4 --segment-index 4 --prev-segment S3 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47.files/submit.md --instance PDF-SEG-CONTEXT-U8S4-noema-REG47 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U8S4-noema-REG47
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG47 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-08
  S4 (panels P11,P12,P13,P14,P15; beats B082.4, B082.5, B082.6, B082.7, B082.8) from DONE PDF-SEGMENT-U8-ravi-REG13; REG46 covered unit-08 S3 (DONE both sides), so unit-08 S4 is the next unpaired segment
  in story order and has no prior context pair (only a ravi-PROD copy on the older PROD segmentation). Aspect: segment_index 4 of 4, prev S3, carry_in from S3 - rise off the surface, look back at a few
  concepts each seeming to point its own way up close, from far enough away leaning the same way all along like the boats, slow pullback revealing one shared direction, what they share is English and English
  is only one language, exactly as locked; no S3 B080/B080.1/B082.1/B082.2 material repeated as new and no unit-09 B083 material invented, from the locked transcript only. standards_ids are the WHOLE transcript+visual
  groups from pinned STANDARDS.draft.json (T1-T4, V1-V45) per A-1316. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U8-ravi-REG13/segments.json
  sha: d8e9b4bc95246b1ab7dfd4037fb8535edf23dec6
- path: plans/context/units/unit-08/TRANSCRIPT_LOCKED.md
  sha: f120a07aba8fe00715412cc6377198afaec66cff
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-08
  segment: S4
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47.md
- plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U8-ravi-REG13
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Execute-1543
claimed_at: '2026-12-19T20:47:24+00:00'
done_at: '2026-12-19T20:50:51+00:00'
own_minutes: 3.5
attempts: 0
writer: Noema
reviewer_writer: Ravi
priority: 10
run_kind: test
unit_dir: plans/context/units/unit-08
transcript: plans/context/units/unit-08/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
segment_index: 4
prev_segment: S3
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
accept_output: false
input_space: unit-08 S4 rise/look-back/shared-English segment (PDF-SEGMENT-U8-ravi-REG13); first unit-08 S4 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
transcript_sha: f120a07aba8fe00715412cc6377198afaec66cff
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
side: noema
lead_inbox: inbox_noema
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md
step_stamps_missing: true
held_minutes: 0
held_since: ''
input_sha: 5cb7f416c72f50f20963d6cd8ed71a03e05acd6e
critique:
- pass: 1
  by: TestB
  at: '2026-12-19T20:20:13+00:00'
  verdict: clean
  note: audit clean p0; type v12 current; producer PDF-SEGMENT-U8-ravi-REG13 DONE; sources pinned segments/transcript/standards; same input_sha 5cb7f416 both REG47 copies; distinct unit-08 S4 regression
    aspect, held_on empty, target_files cover deliverables
  side: ravi
- pass: 2
  by: Production
  at: '2026-12-19T20:25:17+00:00'
  verdict: clean
  note: 'pass2 non-minting ravi: audit p0 clean, twin same U8S4 input/objective v12 priority10 held_on empty dep SEGMENT-U8-REG13, distinct after REG46 S3; pass1 on ravi twin already recorded ravi-mint1452
    so picker pass1 offer was stale'
  side: ravi
minted_by: noema
history:
- 2026-12-19T20:15:16+00:00 PLANNED->PENDING minted
- 2026-12-19T20:26:36+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T20:47:24+00:00 CLAIMABLE->CLAIMED by Execute-1543
- 2026-12-19T20:50:51+00:00 CLAIMED->RUNNING
- 2026-12-19T20:50:51+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md
- 2026-12-19T21:49:19+00:00 SUBMITTED->IN_REVIEW side-review yes by Reviews-agent
- 2026-12-19T21:49:20+00:00 IN_REVIEW->DONE
maker_run: Execute-1543
kill_at: '2026-12-19T21:07:24+00:00'
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47/context_pack.md
side_review:
  by: Reviews-agent
  verdict: 'yes'
  evidence: 'side-review yes (Hadi 2026-12-19 16:42 Noema stopped, Ravi non-maker review; maker/input-producer not reviewer; checks rerun live 2/2 exit 0): sampled 5 claims: (1) header unit-08 S4 segment_index
    4; (2) panels P11-P15 beats B082.4-B082.8 no consolidations, segments source sha d8e9b4bc95246b1ab7dfd4037fb8535edf23dec6; (3) P11/P14 silent; (4) P12/P13/P15 balloon words verbatim vs transcript sha
    f120a07aba8fe00715412cc6377198afaec66cff; (5) exactly one Purpose, carry_in unit-08/S3, cites @9b9577ec5259c22c8d9a492eb3489c41eedfb597; wrong-count 0/5, cites/blobs resolved'
  at: '2026-12-19T21:49:19+00:00'
side_reviews:
- by: Reviews-agent
  verdict: 'yes'
  at: '2026-12-19T21:49:19+00:00'
reviewed_at: '2026-12-19T21:49:20+00:00'
review_wait_minutes: 58.5
review:
  by: ravi-reviews1644
  verdict: 'yes'
  evidence: 'cross-review yes (Hadi 2026-12-19 16:42 Noema stopped, Ravi non-maker review; maker/input-producer not reviewer; checks rerun live 2/2 exit 0): sampled 5 claims: (1) S4 index 4/4; (2) P11-P15
    B082.4-B082.8 no consolidations; (3) P11/P14 silent; (4) P12/P13/P15 balloon words byte-identical to ravi copy, transcript sha f120a07aba8fe00715412cc6377198afaec66cff; (5) carry_in S3, one Purpose,
    cites @9b9577ec5259; wrong-count 0/5, cites/blobs resolved'
  at: '2026-12-19T21:49:20+00:00'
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
