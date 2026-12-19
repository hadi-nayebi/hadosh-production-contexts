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
  path: plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md --unit unit-10 --segment S3 --segment-index 3 --prev-segment S2 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34.files/submit.md --instance PDF-SEG-CONTEXT-U10S3-ravi-REG34 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U10S3-ravi-REG34
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG34 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-10
  S3 (panels P11,P12,P13,P14,P15; beats B091.3 | B091.4 | B091.5 | B094 | B094.3) from DONE PDF-SEGMENT-U10-ravi-PROD; earlier unit-10 SEG-CONTEXT pairs are S1 CONF, S1 REG2 and S2 REG33, never S3 (only
  ravi PROD copy). Aspect: segment_index 3 of 6, prev S2, carry_in from S2 - every invention starts as an idea, ideas can be new, useful, clever (newness, usefulness, cleverness; three ness lines join and
  combine), take away the words and what is left is ness itself, the quality of being, all these ness steps point the same way, the direction boat borrowed to make boatness, exactly as locked; no S2 boat/house
  family material repeated as new and no S4 B094.2/B088 material invented, from the locked transcript only. standards_ids are the WHOLE transcript+visual groups from pinned STANDARDS.draft.json (T1-T4,
  V1-V45) per A-1316. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
  sha: 18763a19995b606cddc1575562bf0c8c6fd9fe07
- path: plans/context/units/unit-10/TRANSCRIPT_LOCKED.md
  sha: 42c28f334711b98ded90e4fd08584503609501c6
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-10
  segment: S3
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34.md
- plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U10-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-0925
claimed_at: '2026-12-19T14:25:56+00:00'
done_at: '2026-12-19T14:27:23+00:00'
own_minutes: 1.4
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
priority: 4
run_kind: test
unit_dir: plans/context/units/unit-10
transcript: plans/context/units/unit-10/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md
segment_index: 3
prev_segment: S2
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
lead_inbox: inbox_ravi
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
accept_output: false
input_space: unit-10 S3 invention-idea-ness segment (PDF-SEGMENT-U10-ravi-PROD); first unit-10 S3 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
transcript_sha: 42c28f334711b98ded90e4fd08584503609501c6
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
step_stamps_missing: true
minted_by: ravi
held_minutes: 0
held_since: ''
input_sha: e2d7d8e69275ce956fae704a6ec502a9ada058df
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint0914
  at: '2026-12-19T14:17:19+00:00'
  verdict: clean
  note: 'pass1 checked twice before record (create-criticize-update x2): (1) inputs exist, S3 P11-P15 B091.3/B091.4/B091.5/B094/B094.3 index3 of 6 prev S2, dependency PDF-SEGMENT-U10-ravi-PROD DONE fresh
    git 2af6c685, prev PDF-SEG-CONTEXT-U10S2-ravi-PROD-R DONE fresh git, priority4 held_on empty, no prior U10S3 context pair (only ravi PROD copy; unit-10 pairs S1 CONF, S1 REG2, S2 REG33); (2) recheck:
    same input both sides diff=side tokens only, input_sha e2d7d8e6 skill_sha 80910dfc identical, all 3 source pins match git hash-object and fresh tree (segments 18763a19, transcript 42c28f33, standards
    02ed877b), standards_ids WHOLE transcript+visual groups T1-T4 V1-V45 49 ids verified against pinned STANDARDS.draft.json (A-1316), deliverable check binds --unit unit-10 --segment S3 --segment-index
    3 --prev-segment S2 + V45, target outputs absent, mint_critique audit p0 clean both; pass2 owed noema (minted_by ravi both), leave PENDING'
  side: ravi
- pass: 2
  by: noema-antistall0918
  at: '2026-12-19T14:24:45+00:00'
  verdict: clean
  note: 'pass2 noema-antistall0918 head 5867ef11: pair diff side tokens only (instance_id/side/lead_inbox/target paths/check paths/mint second), same input_sha e2d7d8e6 skill_sha 80910dfc both, 3 source
    pins exact in fresh tree (segments 18763a19 transcript 42c28f33 standards 02ed877b), standards_ids whole T1-T4 V1-V45 =49, depends PDF-SEGMENT-U10-ravi-PROD DONE and prev U10S2-ravi-PROD-R DONE re-fetched,
    scope unit-10 S3 index3 prev S2, deliverable check binds --unit unit-10 --segment S3 --segment-index 3 --prev-segment S2, target context_pack/submit absent both sides, held_on empty, minted_by ravi
    so pass2 noema is non-minter; clean -> CLAIMABLE'
  side: noema
history:
- 2026-12-19T14:16:45+00:00 PLANNED->PENDING minted
- 2026-12-19T14:24:45+00:00 PENDING->CLAIMABLE inputs ready critique pass2 clean by noema-antistall0918
- 2026-12-19T14:25:56+00:00 CLAIMABLE->CLAIMED by Context-0925
- 2026-12-19T14:27:23+00:00 CLAIMED->RUNNING
- 2026-12-19T14:27:23+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md
- 2026-12-19T14:28:08+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-19T14:31:01+00:00 IN_REVIEW->DONE cross-review yes by noema-antistall0923
maker_run: Context-0925
kill_at: '2026-12-19T14:45:56+00:00'
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U10S3-ravi-REG34/context_pack.md
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: pack S3 index3 prevS2 standards whole T1-T4 V1-V45 one Purpose P11-P15 balloons verbatim B091.3/B091.4/B094/B094.3 P13 silent, checks rerun exit0, S2 carry-in only S4 excluded
  at: '2026-12-19T14:28:08+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-19T14:28:08+00:00'
reviewed_at: '2026-12-19T14:31:01+00:00'
review_wait_minutes: 3.6
review:
  by: noema-antistall0923
  verdict: 'yes'
  evidence: 'cross-review noema-antistall0923: pack unit-10 S3 index3 carry_in unit-10/S2 standards whole T1-T4 V1-V45, exactly one Purpose, panels P11-P15 beats B091.3/B091.4/B091.5/B094/B094.3 per segments.json at cited sha, sampled 5/5 balloons+visuals verbatim vs TRANSCRIPT_LOCKED at cited sha (P13 silent), S2 boat/house carry-in only, S4 B094.2/B088 pull-back excluded, submit instance+result present, maker Context-0925 != reviewer, 0/5 wrong'
  at: '2026-12-19T14:31:01+00:00'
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
