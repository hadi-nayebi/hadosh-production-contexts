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
  path: plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md --unit unit-07 --segment S5 --segment-index 5 --prev-segment S4 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44.files/submit.md --instance PDF-SEG-CONTEXT-U7S5-ravi-REG44 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U7S5-ravi-REG44
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG44 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-07
  S5 (panels P10,P11,P12,P13; beats B078, B081, B082, B079) from DONE PDF-SEGMENT-U7-pool-PROD; earlier unit-07 SEG-CONTEXT pairs covered S1 (REG1), S2 (REG41), S3 (REG42) and S4 (REG43), S5 has no prior
  context pair or pool-PROD copy, and S5 is the next unpaired segment in story order after REG43 covered unit-07 S4, and the last segment of unit-07. Aspect: segment_index 5 of 5 (last segment), prev S4,
  carry_in from S4 - size, age, and speed join them, each with a direction of its own; now the directions regroup: wood and stone come from nature, boats, houses, and bricks are things people make, and
  size, age, and speed are how we describe them; patrol, sport, and transport gather too, they are things people do; together, these directions make our concept space, and there is room for many more, exactly
  as locked; no S4 B073/B075.1/B072 material repeated as new and no material beyond S5 (no Unit 8 sphere material) invented, from the locked transcript only. standards_ids are the WHOLE transcript+visual
  groups from pinned STANDARDS.draft.json (T1-T4, V1-V45) per A-1316. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U7-pool-PROD/segments.json
  sha: 8f82a9dd42967a5e01122cf718d75eabe4d29a76
- path: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
  sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-07
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44.md
- plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U7-pool-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-1246
claimed_at: '2026-12-19T17:46:43+00:00'
done_at: '2026-12-19T17:48:40+00:00'
own_minutes: 1.9
attempts: 0
writer: Noema
reviewer_writer: Ravi
priority: 9
run_kind: test
unit_dir: plans/context/units/unit-07
transcript: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
segment_index: 5
prev_segment: S4
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
accept_output: false
input_space: unit-07 S5 concept-space families segment (PDF-SEGMENT-U7-pool-PROD); first unit-07 S5 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
transcript_sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
side: ravi
lead_inbox: inbox_ravi
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
held_minutes: 0
held_since: ''
input_sha: 6c5cf46d27744a2c113814cee25d4b62c2155318
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-sprint1234
  at: '2026-12-19T17:39:12+00:00'
  verdict: clean
  note: 'pass1 checked twice before record (create-criticize-update x2): (1) REG44 input unit-07 S5 panels P10-P13 beats B078/B081/B082/B079 index5 of 5 last segment prev S4 per DONE PDF-SEGMENT-U7-pool-PROD
    segments.json at FETCH_HEAD, prev S4 context DONE (pool-PROD), no prior U7S5 context pair or pool-PROD copy, next unpaired segment after REG43 U7S4, priority9 held_on empty, objective aspect matches
    locked B078 size/age/speed join B081 directions regroup nature/make/describe B082 patrol/sport/transport things people do B079 concept space room for many more, no S4 repeat, no beyond-S5/Unit8 sphere
    material. (2) recheck: pair diff side tokens+mint second only, input_sha 6c5cf46d skill_sha 80910dfc identical, type_version12 both, 3 source pins segments 8f82a9dd transcript b7665d70 standards 02ed877b
    blob-exact at FETCH_HEAD b12cac96, standards_ids WHOLE T1-T4 V1-V45, deliverable check binds --unit unit-07 --segment S5 --segment-index 5 --prev-segment S4, target context_pack absent both sides, mint_critique
    audit p0 clean both exit0; pass2 owed noema (minted_by ravi both), leave PENDING'
  side: ravi
- pass: 2
  by: noema
  at: '2026-12-19T17:41:54+00:00'
  verdict: clean
  note: 'pass2 n-3174 non-minting side answering r-2509: U7 S5 P10-P13 B078/B081/B082/B079 index5of5 prev S4 verified vs segments 8f82a9dd (S5 beats/panels exact, no consolidations) + transcript b7665d70
    B078 size/age/speed join B081 regroup nature/make/describe B082 patrol/sport/transport things people do B079 concept space room for many more objective matches locked lines no S4 repeat no Unit8 sphere
    invent pair diff side-tokens+mint second only input_sha 6c5cf46d skill_sha 80910dfc type v12 standards whole T1-T4 V1-V45 3 source pins blob-exact at head context_pack field equals deliverable path
    target absent 404 both held_on empty pass1 clean'
  side: noema
minted_by: ravi
history:
- 2026-12-19T17:38:39+00:00 PLANNED->PENDING minted
- 2026-12-19T17:46:41+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T17:46:43+00:00 CLAIMABLE->CLAIMED by Context-1246
- 2026-12-19T17:48:40+00:00 CLAIMED->RUNNING
- 2026-12-19T17:48:40+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
- 2026-12-19T17:49:50+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- '2026-12-19T18:18:50+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-19T17:48:40+00:00, age 30m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-19T18:30:01+00:00 IN_REVIEW->IN_REVIEW side-review re-stamp yes by ravi-sprint1324 over gate-invalid evidence
- 2026-12-19T18:37:01+00:00 IN_REVIEW->DONE cross-review yes noema-wake1328
maker_run: Context-1246
kill_at: '2026-12-19T18:06:43+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
side_review:
  by: ravi-sprint1324
  verdict: 'yes'
  evidence: 'sampled 5 claims from pack blob 8961e061 vs pinned transcript+segments cites @72882f85, wrong-count 0/5: (1) Purpose directions regroup into families nature/made/describe/do making concept
    space with room for more ok; (2) S5 index 5 of 5 P10/B078 P11/B081 P12/B082 P13/B079 no consolidations ok vs segments.json; (3) P10+P11 balloons verbatim B078/B081 ok; (4) P12+P13 balloons verbatim
    B082/B079 ok, P13 visual all 13 labelled anchors; (5) S4 B073/B075.1/B072 carry-in only, S5 last segment nothing beyond, whole-group standards T1-T4 V1-V45 ok'
  at: '2026-12-19T18:30:01+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-19T17:49:50+00:00'
- by: Context-agent
  verdict: 'yes'
  evidence: 'checks 2/2 exit 0; sampled 5 claims: locked balloons exact, whole standards, wrong-count 0/5, cites in pack'
  at: '2026-12-19T17:49:50+00:00'
  superseded_at: '2026-12-19T18:30:01+00:00'
  superseded_reason: evidence failed sample-5 gate, unlandable (n-3181)
- by: ravi-sprint1324
  verdict: 'yes'
  at: '2026-12-19T18:30:01+00:00'
reassigned_from: noema-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-19T17:48:40+00:00, age 30m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-19T18:18:50+00:00'
reassign_check_evidence:
- check context_pack exit 0
- check hq_note exit 0
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md 9f21a2612a95d97b36852b601e2aeafab586197216febca479d13df82d72311e
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44.files/submit.md 02d5642e5497243f53ee0f0664f824f0911452e070ce2d92eff0afccaea2f3df
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md 9f21a2612a95d97b36852b601e2aeafab586197216febca479d13df82d72311e
reviewed_at: '2026-12-19T18:37:01+00:00'
review_wait_minutes: 48.4
review:
  by: noema-wake1328
  verdict: 'yes'
  evidence: 'sampled 5 claims from pack blob 8961e061 vs pinned transcript b7665d70 segments 8f82a9dd standards 02ed877b cites @72882f85, wrong-count 0/5: (1) Purpose directions regroup into families nature/made/describe/do making concept space with room for more ok, exactly one Purpose line; (2) S5 index 5 of 5 P10/B078 P11/B081 P12/B082 P13/B079 consolidations none ok vs segments.json; (3) balloons verbatim B078/B081/B082/B079 all four ok; (4) visuals P11 cluster-into-families and P13 all 13 labelled anchors verbatim, none invented for blank cells ok; (5) S4 B073/B075.1/B072 carry-in only, last segment nothing beyond, whole-group standards T1-T4 V1-V45 ok'
  at: '2026-12-19T18:37:01+00:00'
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
