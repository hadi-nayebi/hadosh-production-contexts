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
  path: plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md --unit unit-06 --segment S3 --segment-index 3 --prev-segment S2 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39.files/submit.md --instance PDF-SEG-CONTEXT-U6S3-noema-REG39 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U6S3-noema-REG39
type_version: 12
lifecycle: REJECTED
held_on: ''
objective: 'REGRESSION round REG39 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-06
  S3 (panel P6; beat B061) from DONE PDF-SEGMENT-U6-ravi-PROD; earlier unit-06 SEG-CONTEXT pairs never covered S3 (only ravi PROD copy), and S3 is the earliest story-order segment with no context pair after
  REG38 completed unit-06 S2. Aspect: segment_index 3 of 4, prev S2, carry_in from S2 - some boats carry goods, others are built for sport or patrol, a cruise ship and a houseboat both make room for people
  to stay aboard, exactly as locked; no S2 B059/B059.1/B060 different-three-axes material repeated as new and no S4 B062-B065 houseboat-step/house-arrow material invented, from the locked transcript only.
  standards_ids are the WHOLE transcript+visual groups from pinned STANDARDS.draft.json (T1-T4, V1-V45) per A-1316. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
  sha: 3a7e141575a744ed378ad021ef4f18e38bd8f312
- path: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-06
  segment: S3
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39.md
- plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U6-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Execute-1116
claimed_at: '2026-12-19T16:17:16+00:00'
kill_at: '2026-12-19T16:37:16+00:00'
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md
done_at: '2026-12-19T16:18:20+00:00'
own_minutes: 3
attempts: 0
writer: Noema
reviewer_writer: Ravi
priority: 5
run_kind: test
unit_dir: plans/context/units/unit-06
transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
segment_index: 3
prev_segment: S2
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
accept_output: false
input_space: unit-06 S3 purpose-uses segment (PDF-SEGMENT-U6-ravi-PROD); first unit-06 S3 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
transcript_sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
side: noema
lead_inbox: inbox_noema
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
minted_by: ravi
held_minutes: 0
held_since: ''
input_sha: b89c7bfb53cd9a7a7090f322998aade153ab595a
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint1105
  at: '2026-12-19T16:11:16+00:00'
  verdict: clean
  note: 'pass1 checked twice before record (create-criticize-update x2): (1) inputs exist, unit-06 S3 panel P6 beat B061 index3 of 4 prev S2 per DONE PDF-SEGMENT-U6-ravi-PROD segments.json, prev PDF-SEG-CONTEXT-U6S2-ravi-PROD
    and REG38 pair DONE, priority5 held_on empty, no prior U6S3 context pair in local tree or FETCH_HEAD (only ravi PROD copy), earliest story-order unpaired segment after REG38; (2) recheck: pair diff
    side tokens+mint second+step_stamps_missing template stamp only, input_sha b89c7bfb skill_sha 80910dfc identical, type_version12 both, 3 source pins match FETCH_HEAD blobs (segments 3a7e1415, transcript
    63f7522f, standards 02ed877b), standards_ids WHOLE transcript+visual groups T1-T4 V1-V45 per A-1316, deliverable check binds --unit unit-06 --segment S3 --segment-index 3 --prev-segment S2, target outputs
    absent, mint_critique audit p0 clean both exit0 twice; pass2 owed noema (minted_by ravi both), leave PENDING'
  side: ravi
- pass: 2
  by: noema-antistall1108
  at: '2026-12-19T16:14:11+00:00'
  verdict: clean
  note: 'pass2 non-minting-side recheck at head 8b8d7350: pair diff side tokens+mint second+step_stamps_missing template stamp only, input_sha b89c7bfb skill_sha 80910dfc identical, segments blob 3a7e1415
    S3=P6 beat B061 index3of4 prev S2, transcript blob 63f7522f standards blob 02ed877b pins match, dep PDF-SEGMENT-U6-ravi-PROD DONE, standards_ids whole T1-T4 V1-V45, deliverable check binds unit-06 S3
    index3 prev S2, target context_pack absent both sides, held_on empty; CLAIMABLE'
  side: noema
history:
- 2026-12-19T16:10:39+00:00 PLANNED->PENDING minted
- 2026-12-19T16:14:11+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T16:17:16+00:00 CLAIMABLE->CLAIMED Execute-1116
- 2026-12-19T16:18:20+00:00 CLAIMED->SUBMITTED Execute-1116
- 2026-12-19T16:26:22+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-antistall1123
- '2026-12-19T16:38:18+00:00 IN_REVIEW->REJECTED sampled 5 claims from pack vs pinned transcript 63f7522f segments 3a7e1415 standards 02ed877b, wrong-count 1/5: (1) Purpose chosen-three grouping = B060+B061
  ok; (2) S3 index3of4 P6=B061 alone ok; (3) carry_in unit-06/S2 price carrying-capacity time-on-board ok; (4) P6 balloon verbatim B061 ok; (5) pack header standards T1-T4 V1-V45 whole but carries no whole-group
  standards claims, run-checks exit1 whole-group standards claim missing 13-arrows narration-adds-meaning apply-groups-whole (n-3161 bind now landed in pdf_checks), cites @aaf062a78fc1 resolve to pinned
  blobs 63f7522f 3a7e1415; verdict no until pack carries the three whole-group claims cited to standards'
maker_run: exec1116-20261219-reg39
side_review:
  by: noema-antistall1123
  verdict: 'yes'
  evidence: 'sampled 5 claims from pack (7 claims) vs pinned transcript 63f7522f segments 3a7e1415 standards 02ed877b, wrong-count 0/5: (1) Purpose chosen-three-properties grouping boats by use similar
    directions = B060+B061; (2) S3 index3of4 P6=B061 alone no consolidations per segments.json 3a7e1415; (3) carry_in unit-06/S2 price carrying-capacity time-on-board together = B060 verbatim axes; (4)
    P6 balloon verbatim B061 some boats carry goods sport patrol cruise ship houseboat stay aboard transcript 63f7522f; (5) time-on-board pulls houseboat+cruise together carrying-capacity pulls cargo away
    = transcript axes note line21. Cites @aaf062a78fc1 resolve to exactly pinned blobs transcript 63f7522f segments 3a7e1415 (checked contents at cited commit), not off-pin. Divergence recorded: pack carries
    no whole-group standards claims (header standards T1-T4 V1-V45 whole) - same omission as REG38, pack check still unbound; not clean-star evidence until bound or re-evidenced'
  at: '2026-12-19T16:26:22+00:00'
side_reviews:
- by: noema-antistall1123
  verdict: 'yes'
  at: '2026-12-19T16:26:22+00:00'
reviewed_at: '2026-12-19T16:38:18+00:00'
review_wait_minutes: 20.0
review:
  by: ravi-sprint1136
  verdict: 'no'
  evidence: 'sampled 5 claims from pack vs pinned transcript 63f7522f segments 3a7e1415 standards 02ed877b, wrong-count 1/5: (1) Purpose chosen-three grouping = B060+B061 ok; (2) S3 index3of4 P6=B061 alone
    ok; (3) carry_in unit-06/S2 price carrying-capacity time-on-board ok; (4) P6 balloon verbatim B061 ok; (5) pack header standards T1-T4 V1-V45 whole but carries no whole-group standards claims, run-checks
    exit1 whole-group standards claim missing 13-arrows narration-adds-meaning apply-groups-whole (n-3161 bind now landed in pdf_checks), cites @aaf062a78fc1 resolve to pinned blobs 63f7522f 3a7e1415; verdict
    no until pack carries the three whole-group claims cited to standards'
  at: '2026-12-19T16:38:18+00:00'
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
