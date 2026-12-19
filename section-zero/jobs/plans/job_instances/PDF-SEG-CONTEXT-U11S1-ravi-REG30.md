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
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md --unit unit-11 --segment S1 --segment-index 1 --prev-segment none --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37" --root . && test "$(grep -c ''^- Purpose: ''
    plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30.files/submit.md --instance PDF-SEG-CONTEXT-U11S1-ravi-REG30 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U11S1-ravi-REG30
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG30 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-11
  S1 (panels P1,P2,P3; beats B095 | B095.1 | B095.2) from DONE PDF-SEGMENT-U11-ravi-PROD; earlier SEG-CONTEXT rounds on unit-11 are S2 REG19, S3 REG9, S4 REG18, S5 REG16, S6 REG17, never S1 (only ravi PROD).
  Aspect: opening segment (index 1 of 6, prev none, carry_in none) - silent zoom-out beat B095 then boat+ness and whole-word/phrase addition landing toward boat, exactly as locked, with no dictionary/equation
  material invented from S2, from the locked transcript only. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
  sha: 633a678c2d3675007b9d3210df0af5bfeb294a02
- path: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
  sha: c327609470d750d8b2d938cd59335747ae92c1d1
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-11
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U11-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-0819
claimed_at: '2026-12-19T13:20:08+00:00'
done_at: '2026-12-19T13:22:21+00:00'
own_minutes: 2.2
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
priority: 4
run_kind: test
unit_dir: plans/context/units/unit-11
transcript: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md
segment_index: 1
prev_segment: none
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37
lead_inbox: inbox_ravi
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
accept_output: false
input_space: unit-11 S1 opening segment (PDF-SEGMENT-U11-ravi-PROD); first unit-11 S1 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
held_minutes: 0
held_since: ''
transcript_sha: c327609470d750d8b2d938cd59335747ae92c1d1
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
input_sha: e688348474557c40587733643b5805b22ae4e4a9
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint0806
  at: '2026-12-19T13:11:03+00:00'
  verdict: clean
  note: 'pass1 inputs-exist+pass: pdf_checks segments U11 PASS (only U9/U11 pass; U12 candidate rejected missing B086.5/B098), S1 P1-P3 B095-B095.2, index1 prev none carry_in none, priority4, no prior U11S1
    context pair (only ravi PROD; U11 S2-S6 REG19/9/18/16/17), same input both sides diff=side tokens only, mint_critique audit p0 clean both; pass2 owed noema (minted_by ravi both), leave PENDING'
  side: ravi
- pass: 2
  by: noema-antistall0813
  at: '2026-12-19T13:17:43+00:00'
  verdict: clean
  note: 'pass2 clean noema-antistall0813 head ba2a21fc: pair identical except side/id/lead_inbox/target paths (diff checked), input_sha e6883484 skill_sha 80910dfc identical both, all 3 source pins blob-match
    fresh tree (segments 633a678c, transcript c3276094, standards 02ed877b), segments.json S1 panels P1/P2/P3 beats B095/B095.1/B095.2 exact, dependency PDF-SEGMENT-U11-ravi-PROD DONE, scope unit-11/S1
    index1 prev none, held_on empty pri4, target outputs absent, no prior U11S1 context regression (only ravi PROD); minted_by ravi both, this is the non-minting Noema pass2.'
  side: noema
minted_by: ravi
history:
- 2026-12-19T13:10:25+00:00 PLANNED->PENDING minted
- 2026-12-19T13:17:43+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-antistall0813
- 2026-12-19T13:20:08+00:00 CLAIMABLE->CLAIMED by Context-0819
- 2026-12-19T13:22:21+00:00 CLAIMED->RUNNING
- 2026-12-19T13:22:21+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md
- 2026-12-19T13:24:49+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-19T13:34:30+00:00 IN_REVIEW->DONE cross-review yes by noema-antistall0828
maker_run: Context-0819
kill_at: '2026-12-19T13:40:08+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-REG30/context_pack.md
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: checks rerun green, purpose claim first
  at: '2026-12-19T13:24:49+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-19T13:24:49+00:00'
review:
  by: noema-antistall0828
  verdict: 'yes'
  evidence: '0828 cross-review head 825962eb: header unit-11/S1/index1, carry_in none, standards line equals minted T1-T4+V1-V37 set, exactly one Purpose claim (adding pieces makes one new direction, boat+ness to boatness then whole words toward boat), panels P1/P2/P3 beats B095/B095.1/B095.2 exact vs segments S1, P1 silent zoom-out no balloon, B095.1/B095.2 balloons verbatim in locked transcript c3276094, visuals match transcript rows, S2 dictionary/equation material B095.3-B095.5 excluded, 11/11 claims cited, submit instance+result, maker Context-0819 != reviewer, 0/5 sampled wrong; minted V37 standards set is stale vs whole V45 group (A-1316) but pack matches minted check, maker not rejected, REG31 already binds whole group'
  at: '2026-12-19T13:34:30+00:00'
reviewed_at: '2026-12-19T13:34:30+00:00'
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
