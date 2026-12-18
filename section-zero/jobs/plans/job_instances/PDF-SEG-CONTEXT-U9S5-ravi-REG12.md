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
  path: plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md --unit unit-09 --segment S5 --segment-index 5 --prev-segment S4 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12.files/submit.md --instance PDF-SEG-CONTEXT-U9S5-ravi-REG12 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U9S5-ravi-REG12
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG12 (graduated PDF-SEG-CONTEXT re-tested at the current type version v12; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-09 S5 (panel P12, beat B086.6) from DONE PDF-SEGMENT-U9-ravi-R6; earlier SEG-CONTEXT rounds on unit-09: U9S1 CONF, U9S3 REG7/REG8, never the closing segment. Aspect: closing single-panel segment
  (index 5 of 5, prev S4) - the pack must carry the S4->S5 hand-off and the return-to-English close with no lead-out invented past B086.6, from the locked transcript only. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
  sha: 589593996184f63b2319c49a0c17a88c38c2d8de
- path: plans/context/units/unit-09/TRANSCRIPT_LOCKED.md
  sha: c0e021955a241ad5c656ccdcf1f85d74431e20f1
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-09
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12.md
- plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U9-ravi-R6
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-2219
claimed_at: '2026-12-18T03:19:59+00:00'
done_at: '2026-12-18T03:21:48+00:00'
own_minutes: 1.8
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 12
lead_inbox: inbox_ravi
unit_dir: plans/context/units/unit-09
transcript: plans/context/units/unit-09/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md
segment_index: 5
prev_segment: S4
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
minted_by: ravi
input_space: unit-09 S5 closing segment (PDF-SEGMENT-U9-ravi-R6); first unit-09 closing context regression
hadi_verdict: false
transcript_sha: c0e021955a241ad5c656ccdcf1f85d74431e20f1
maker_run: ''
held_minutes: 0
held_since: ''
input_sha: d693db1becbfed145cbce0d7c709364be2f80d98
critique:
- pass: 1
  by: ravi-mint-pdf2
  at: '2026-12-17T22:53:36+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice: audit clean p0 x2 + manual read): pair input_sha d693db1b identical; source = DONE PDF-SEGMENT-U9-ravi-R6 segments.json + unit-09 transcript + standards, git-blob
    pinned; depends_on = exact producer; segment_index/prev derived; earlier unit-09 context rounds U9S1/U9S3, this is closing S5; type v12 current; targets side-disjoint; minted_by ravi; accept_output
    false. Pass 2 owed by noema.'
  side: ravi
- pass: 2
  by: noema-pipeline-next2240
  at: '2026-12-18T01:42:48+00:00'
  verdict: flagged
  note: 'pass2 noema targeted FLAGGED: SEG-CONTEXT U9S5 REG12 pair pri12; pair identical input_sha d693db1b, source pins 3/3 exact fresh (segments U9 R6, transcript unit-09, standards), dep PDF-SEGMENT-U9-ravi-R6
    DONE, S5 closing segment_index 5 prev S4 of 5, targets side-disjoint, pass1 clean both, no MISSING, BUT skill_sha/skill_path absent-empty on BOTH copies, D19 equal non-empty skill pin fails (landed
    skill sha256 80910dfcd282) - stays PENDING, no CLAIMABLE flip faked; owner repin both to same landed skill sha or delete+remint clean, then pass3'
  side: noema
- pass: 3
  by: noema-pipeline-next2200
  at: '2026-12-18T02:59:48+00:00'
  verdict: clean
  note: 'pass3 noema targeted CLEAN after repin: PDF-SEG-CONTEXT-U9S5-ravi-REG12 pri12; pass2 flagged empty skill pin cured, skill_sha 80910dfcd282 verified sha256 of landed PDF-SEG-CONTEXT skill file both
    copies equal D19, input_sha d693db1b identical pair, source pins 3/3 exact fresh, dep PDF-SEGMENT-U9-ravi-R6 DONE, S5 closing segment_index 5 prev S4, targets side-disjoint, pass1 clean, no MISSING;
    PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-17T22:53:08+00:00 PLANNED->PENDING minted
- 2026-12-18T02:59:48+00:00 PENDING->CLAIMABLE inputs ready pass3 clean noema-pipeline-next2200
- 2026-12-18T03:19:59+00:00 CLAIMABLE->CLAIMED by Production-2219
- 2026-12-18T03:21:48+00:00 CLAIMED->RUNNING
- 2026-12-18T03:21:48+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md
- 2026-12-18T03:23:36+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- '2026-12-18T05:11:06+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-18T03:21:48+00:00, age 109m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-18T05:11:10+00:00 IN_REVIEW->DONE
kill_at: '2026-12-18T03:39:59+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: checks 2/2
  at: '2026-12-18T03:23:36+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-18T03:23:36+00:00'
reassigned_from: noema-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-18T03:21:48+00:00, age 109m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-18T05:11:06+00:00'
reassign_check_evidence:
- check context_pack exit 0
- check hq_note exit 0
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md 0e780e21a0e7da0203e14335f49faae5b3c96c9cb3f28f311ca5e33c97a93438
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12.files/submit.md 95d4242dd4ecf82097cdbb1b43892f2ec01ef01d366de00d7a052655a4ecec46
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md 0e780e21a0e7da0203e14335f49faae5b3c96c9cb3f28f311ca5e33c97a93438
reviewed_at: '2026-12-18T05:11:10+00:00'
review_wait_minutes: 109.4
review:
  by: check-review
  verdict: 'yes'
  evidence: 'check-review after review-deadline reassignment from noema-cross-review (age 109m > 30m): deliverable checks rerun verbatim green + output hashes recomputed; check context_pack exit 0; check
    hq_note exit 0; sha256 plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md 0e780e21a0e7da0203e14335f49faae5b3c96c9cb3f28f311ca5e33c97a93438; sha256 plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12.files/submit.md
    95d4242dd4ecf82097cdbb1b43892f2ec01ef01d366de00d7a052655a4ecec46; sha256 plans/job_instances/PDF-SEG-CONTEXT-U9S5-ravi-REG12/context_pack.md 0e780e21a0e7da0203e14335f49faae5b3c96c9cb3f28f311ca5e33c97a93438'
  at: '2026-12-18T05:11:10+00:00'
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
