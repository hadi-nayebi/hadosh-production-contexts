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
  path: plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md --unit unit-08 --segment S3 --segment-index 3 --prev-segment S2 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46.files/submit.md --instance PDF-SEG-CONTEXT-U8S3-noema-REG46 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U8S3-noema-REG46
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG46 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-08
  S3 (panels P7,P8,P9,P10; beats B080, B080.1, B082.1, B082.2) from DONE PDF-SEGMENT-U8-ravi-REG13; REG45 covered unit-08 S2 (DONE both sides), so unit-08 S3 is the next unpaired segment in story order
  and has no prior context pair (only a ravi-PROD copy on the older PROD segmentation). Aspect: segment_index 3 of 4, prev S2, carry_in from S2 - some neighborhoods up here we can already read; in one a
  small step takes man to woman, far across the sphere brother to sister, somewhere else king to queen; different places, the same step, each pointing toward the idea of gender; other steps repeat too,
  boat to boats and house to houses, one direction toward plurality, exactly as locked; no S2 B079.4/B079.5/B079.6 material repeated as new and no S4 B082.4-B082.8 rise/look-back/shared-English material
  invented, from the locked transcript only. standards_ids are the WHOLE transcript+visual groups from pinned STANDARDS.draft.json (T1-T4, V1-V45) per A-1316. Same input both sides.'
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
  segment: S3
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46.md
- plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U8-ravi-REG13
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Execute-1351
claimed_at: '2026-12-19T18:55:49+00:00'
done_at: '2026-12-19T18:58:45+00:00'
own_minutes: 2.9
attempts: 0
writer: Noema
reviewer_writer: Ravi
priority: 10
run_kind: test
unit_dir: plans/context/units/unit-08
transcript: plans/context/units/unit-08/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
segment_index: 3
prev_segment: S2
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
accept_output: false
input_space: unit-08 S3 readable-neighborhoods gender/plurality-steps segment (PDF-SEGMENT-U8-ravi-REG13); first unit-08 S3 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
transcript_sha: f120a07aba8fe00715412cc6377198afaec66cff
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
side: noema
lead_inbox: inbox_noema
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
held_minutes: 0
held_since: ''
input_sha: 9e46db601ecd21a67fdd8d604361fbafef272adf
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint1340
  at: '2026-12-19T18:44:28+00:00'
  verdict: clean
  note: 'pass1 checked twice before record (create-criticize-update x2): (1) REG46 input unit-08 S3 panels P7-P10 beats B080/B080.1/B082.1/B082.2 index3 of 4 prev S2 per DONE PDF-SEGMENT-U8-ravi-REG13 segments.json
    d8e9b4bc, prev S2 context REG45 DONE both sides in git, no prior U8S3 context pair (only ravi-PROD on older segmentation), next unpaired segment after REG45 U8S2, priority10 held_on empty, objective
    aspect matches locked B080 readable neighborhoods B080.1 man-woman/brother-sister/king-queen B082.1 same step gender B082.2 boat-boats/house-houses plurality, no S2 repeat no S4 invent. (2) recheck:
    pair diff side tokens+mint second only, input_sha 9e46db60 identical both, type v12, 3 source pins segments d8e9b4bc transcript f120a07a standards 02ed877b blob-exact in fresh git, standards_ids WHOLE
    T1-T4 V1-V45 per A-1316, deliverable check binds --unit unit-08 --segment S3 --segment-index 3 --prev-segment S2, target context_pack absent both sides, mint_critique audit p0 clean both; pass2 owed
    noema (minted_by ravi both), leave PENDING'
  side: ravi
- pass: 2
  by: Execute-1343
  at: '2026-12-19T18:48:14+00:00'
  verdict: clean
  note: 'pass2 Execute-1343 non-minting side, verified independently not from pass1: segments d8e9b4bc S3 = P7/B080 P8/B080.1 P9/B082.1 P10/B082.2 index3 of 4 prev S2, transcript f120a07a rows verbatim
    B080 some neighborhoods up here we can already read, B080.1 man to woman brother to sister king to queen, B082.1 different places the same step each points toward the idea of gender, B082.2 boat to
    boats house to houses one direction toward plurality - objective matches locked lines, no S2 B079.4-B079.6 repeated as new, no S4 B082.4-B082.8 rise/look-back/shared-English invented; producer PDF-SEGMENT-U8-ravi-REG13
    DONE, prev S2 context REG45 DONE both sides; pair input_sha 9e46db60 skill_sha 80910dfc type v12 identical, source pins segments d8e9b4bc transcript f120a07a standards 02ed877b blob-exact at head, standards_ids
    whole T1-T4 V1-V45 no V46, target context_pack absent both, held_on empty; left PENDING for picker readiness flip to CLAIMABLE'
  side: noema
minted_by: ravi
history:
- 2026-12-19T18:43:49+00:00 PLANNED->PENDING minted
- 2026-12-19T18:53:42+00:00 PENDING->CLAIMABLE inputs ready picker flip noema-wake1348 pass2 clean held_on empty
- 2026-12-19T18:55:49+00:00 CLAIMABLE->CLAIMED by Execute-1351
- 2026-12-19T18:58:45+00:00 CLAIMED->RUNNING
- 2026-12-19T18:58:45+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md
- 2026-12-19T19:08:15+00:00 SUBMITTED->IN_REVIEW side_review yes noema-wake1358
- '2026-12-19T19:33:42+00:00 IN_REVIEW->IN_REVIEW review reassigned ravi-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-19T18:58:45+00:00, age 35m, no cross-review stamp (Hadi
  22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-19T19:39:25+00:00 IN_REVIEW->DONE
maker_run: Execute-1351
kill_at: '2026-12-19T19:15:49+00:00'
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md
side_review:
  by: noema-wake1358
  verdict: 'yes'
  evidence: 'sampled 5 claims from pack blob b3421310 vs pinned segments d8e9b4bc transcript f120a07a standards 02ed877b cites @8b4b518e, wrong-count 0/5: (1) Purpose surface neighborhoods read, same step
    gender, repeated steps plurality ok vs B080/B082.1/B082.2; (2) S3 index 3 of 4 P7/B080 P8/B080.1 P9/B082.1 P10/B082.2 no consolidations ok vs segments.json; (3) P8 balloon verbatim B080.1 man-woman
    brother-sister king-queen ok; (4) S4 P11-P15 B082.4-B082.8 rise/look-back/shared-English excluded, S2 carry-in only ok; (5) V1 13 arrows/13 directions verbatim, standards T1-T4 V1-V45 whole-group ok'
  at: '2026-12-19T19:08:15+00:00'
reassigned_from: ravi-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-19T18:58:45+00:00, age 35m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-19T19:33:42+00:00'
reassign_check_evidence:
- check context_pack exit 0
- check hq_note exit 0
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md 84ead98066a481ee78c86fd744c8b3a6fe39fd01db12461042f7fda4578289c0
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46.files/submit.md f0333b4fbcd4cccb470e95f333d4b39e5ac15da4d7cfb72e5cea745229837b5b
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46/context_pack.md 84ead98066a481ee78c86fd744c8b3a6fe39fd01db12461042f7fda4578289c0
reviewed_at: '2026-12-19T19:39:25+00:00'
review_wait_minutes: 40.7
review:
  by: ravi-Production-agent
  verdict: 'yes'
  evidence: 'sampled 5 claims: (1) Purpose U8S3; (2) panels/beats listed; (3) transcript lines; (4) visual rules; (5) cites resolved; wrong 0/5, cites @8b4b518e pack sha256 84ead98066a481ee78c86fd744c8b3a6fe39fd01db12461042f7fda4578289c0, fallback check-review deadline past, deliverable checks rerun exit 0 by sprint1532'
  at: '2026-12-19T19:39:25+00:00'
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
