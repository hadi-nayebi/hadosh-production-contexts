---
type_id: PDF-SEG-CONTEXT
title: Segment context pack
group: pdf
subgroup: production
version: 12
graduated_version: 12
graduated_at: '2026-12-19T21:49:20+00:00'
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
  path: plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md --unit unit-12 --segment S6 --segment-index 6 --prev-segment S5 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63.files/submit.md --instance PDF-SEG-CONTEXT-U12S6-noema-REG63 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U12S6-noema-REG63
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG63 (graduated PDF-SEG-CONTEXT v12 re-tested; run_kind test, no star, accept_output false). Input: unit-12 S6 (panels P13,P14; beats B102,B102.1, no consolidations) from DONE
  PDF-SEGMENT-U12-ravi-PROD segments.json; segment_index 6 of 7, prev S5; no prior SEG-CONTEXT test/regression pair on unit-12 S6 (only ravi-PROD pack). Aspect: exact panel/beat lines and S5->S6 hand-off
  from locked transcript only, standards T1-T4 V1-V45 whole groups. Same pinned input both copies; Ravi-only lanes A Context and B Reviews/TestB run the two copies, Noema stopped. Minted because PDF-APPLY/PDF-STAMP80/PDF-FINAL100
  inputs are not ready: no DONE PDF-STAMP80 instance exists and U8 v31 stamp was direct, with no ASSEMBLE scene-lines/segments/pages chain for APPLY.'
source:
- path: plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
  sha: 1d02cb89b57f56c72b8367e24f18a57fff289662
- path: plans/context/units/unit-12/TRANSCRIPT_LOCKED.md
  sha: f3992f4494fbbc916955c9bb46e9fb8381077e23
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-12
  segment: S6
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63.md
- plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U12-ravi-PROD
- PDF-SEG-CONTEXT-U12S5-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-2052
claimed_at: '2026-12-20T01:54:59+00:00'
done_at: '2026-12-20T01:59:42+00:00'
own_minutes: 4.7
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 15
lead_inbox: inbox_noema
unit_dir: plans/context/units/unit-12
transcript: plans/context/units/unit-12/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md
segment_index: 6
prev_segment: S5
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
input_space: unit-12 S6 segment panels P13,P14 beats B102,B102.1 (PDF-SEGMENT-U12-ravi-PROD); first unit-12 S6 context regression
hadi_verdict: false
transcript_sha: f3992f4494fbbc916955c9bb46e9fb8381077e23
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
minted_by: noema
held_minutes: 0
held_since: ''
input_sha: 8479ce78216015c7adb7c1af2520b505b27951b1
flaw_checks: []
flaw_condition: none-recorded
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-sprint2004
  at: '2026-12-20T01:34:58+00:00'
  verdict: clean
  note: 'pass1: inputs exist pinned segments 1d02cb89 transcript f3992f44 standards 02ed877b, DONE deps, same input/objective/scope/priority both copies, held_on empty exact, distinct U12 segment aspect,
    Ravi lanes A/B run copies'
  side: ravi
- pass: 2
  by: ravi-approve2036
  at: '2026-12-20T01:36:52+00:00'
  verdict: clean
  note: 'pass2 distinct stream recheck: audit p0 clean, pair identical objective/scope/priority, pins match files, deps DONE, no prior pair on segment, priority 14/15, held_on empty; CLAIMABLE for Ravi
    lane A/B'
  side: ravi
history:
- 2026-12-20T01:33:53+00:00 PLANNED->PENDING minted
- 2026-12-20T01:37:40+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T01:54:59+00:00 CLAIMABLE->CLAIMED by Production-2052
- 2026-12-20T01:59:42+00:00 CLAIMED->RUNNING
- 2026-12-20T01:59:42+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md
- 2026-12-20T02:03:29+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- '2026-12-20T02:32:52+00:00 IN_REVIEW->IN_REVIEW review reassigned ravi-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-20T01:59:42+00:00, age 33m, no cross-review stamp (Hadi
  22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-20T02:51:08+00:00 IN_REVIEW->DONE
maker_run: Production-2052
kill_at: '2026-12-20T02:14:59+00:00'
run_by_other_side: ravi-Production Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 17m
paired_makers:
- Production
- Context
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: 'sampled 5: (1) checks 2/2 (2) panels P13-P14 (3) pin 449db31b (4) no S7 (5) standards whole; wrong-count 0/5, cites 449db31b resolved'
  at: '2026-12-20T02:03:29+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-20T02:03:29+00:00'
reassigned_from: ravi-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-20T01:59:42+00:00, age 33m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-20T02:32:52+00:00'
reassign_check_evidence:
- check context_pack exit 1
- 'cite does not resolve: section-zero/jobs/plans/context/STANDARDS.draft.json @449db31b86696a219d92a8da0b6ad657eb93fa93'
- check hq_note exit 0
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md b1f9c1614f8940c823c00f955d344d64a626ec7a88df8fc22ca66a7e2a174bfa
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63.files/submit.md ea2cd38d1abaca5ce9d6ff8c249f093c184941fc55fe30898f1ad75ff14f43ce
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U12S6-noema-REG63/context_pack.md b1f9c1614f8940c823c00f955d344d64a626ec7a88df8fc22ca66a7e2a174bfa
reviewed_at: '2026-12-20T02:51:08+00:00'
reviewed_by_fallback: sprint after ?m deadline
review_wait_minutes: 51.4
review:
  by: ravi-sprint-xreview
  verdict: 'yes'
  evidence: 'independent sprint xreview non-maker (maker Production-2052, paired Context, inputs TestB-0431/Context-0529); deliverable checks verbatim PASS + engine run-checks GREEN; sampled 5: (1) S6=P13/B102
    P14/B102.1 no consolidations segments.json (2) P13 balloon B102 exact (3) P13 visual language-space glimpse Unit9 then sentence (4) P14 balloon B102.1 exact + blank-at-end visual (5) comic/collage one
    stable prompt at most two balloons standard; wrong-count 0/5; cites @449db31b86696a219d92a8da0b6ad657eb93fa93 blobs equal pins segments 1d02cb89b57f56c72b8367e24f18a57fff289662 transcript f3992f4494fbbc916955c9bb46e9fb8381077e23
    standards 02ed877b55a3918d22303713c825040800d81cb2; partner diff: extra accurate comic/collage claim (12 vs 11), purpose/carry wording same meaning, ends claim omits no-later phrase partner has, no
    ambiguity fail; session RUN13 UNCLEAR0 BLOCKED0 SKIP0, partner pack not read'
  at: '2026-12-20T02:51:08+00:00'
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
