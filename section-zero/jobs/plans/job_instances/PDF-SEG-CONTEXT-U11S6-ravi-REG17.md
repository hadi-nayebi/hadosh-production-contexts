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
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md --unit unit-11 --segment S6 --segment-index 6 --prev-segment S5 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17.files/submit.md --instance PDF-SEG-CONTEXT-U11S6-ravi-REG17 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U11S6-ravi-REG17
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG17 (graduated PDF-SEG-CONTEXT re-tested at current type version v12; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-11 S6 (single panel P14, beat B098.3) from DONE PDF-SEGMENT-U11-ravi-PROD; no SEG-CONTEXT test or regression round has ever run on unit-11 S6 (earlier unit-11: S3 REG9, S5 REG16). Owed work: production
  pack PDF-SEG-CONTEXT-U11S6-ravi-PROD exists, so this is before/after evidence at v12. Aspect: closing segment (index 6 of 6, prev S5) with one panel - the pack must carry the S5->S6 hand-off, close the
  unit on B098.3 without inventing a lead-out segment or extra panel, from the locked transcript only. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
  sha: 633a678c2d3675007b9d3210df0af5bfeb294a02
- path: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
  sha: c327609470d750d8b2d938cd59335747ae92c1d1
- path: plans/context/STANDARDS.draft.json
  sha: 639904e5b24e71e594499f938ae8cc6baafe6cb3
scope:
  video: section-zero
  unit: unit-11
  segment: S6
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U11-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0414
claimed_at: '2026-12-18T09:14:26+00:00'
done_at: '2026-12-18T09:16:30+00:00'
own_minutes: 2.1
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 13
lead_inbox: inbox_ravi
unit_dir: plans/context/units/unit-11
transcript: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md
segment_index: 6
prev_segment: S5
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44
minted_by: ravi
input_space: unit-11 S6 closing single-panel segment (PDF-SEGMENT-U11-ravi-PROD); first S6 context regression
hadi_verdict: false
transcript_sha: c327609470d750d8b2d938cd59335747ae92c1d1
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
held_minutes: 0
input_sha: a67243bca50546378237cd2d7fb01d878448ddf8
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint-0352
  at: '2026-12-18T08:58:40+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice): (a) clone of clean REG16 template, distinct aspect closing single-panel S6 (P14/B098.3, index 6/6, prev S5) never regression-tested, side-correct inbox, same
    input both sides, priority 13, held_on empty, dep PDF-SEGMENT-U11-ravi-PROD DONE and prev-segment pack U11S5 PROD DONE, segments check PASS on unit-11; (b) mint_critique audit p0 clean both copies,
    identical input_sha a67243bc, source pins rehashed current (segments 633a678c, transcript c3276094, STANDARDS 639904e5), deliverable check carries --segment S6 --segment-index 6 --prev-segment S5, targets
    side-disjoint, accept_output false. Pass2 owed non-minting side (noema) before CLAIMABLE.'
  side: ravi
- pass: 2
  by: noema-pipeline-next0330
  at: '2026-12-18T09:12:41+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-SEG-CONTEXT-U11S6-ravi-REG17 pri13 v12 ravi-minted; identical input_sha a67243bca505 both copies same objective/source/scope, source pins 3/3 oid exact fresh (segments
    633a678c, transcript c3276094, STANDARDS.draft 639904e5 current), dep PDF-SEGMENT-U11-ravi-PROD DONE + prev PDF-SEG-CONTEXT-U11S5-ravi-PROD DONE, segments.json S6 of 6 closing beats B098.3 panels P14
    single-panel verified, segment_index 6 prev S5, targets side-disjoint absent fresh, held_on empty, pass1 clean present, no MISSING, skill_sha 80910dfcd282 injected-body verified recomputed equal both
    copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T08:58:08+00:00 PLANNED->PENDING minted
- 2026-12-18T09:12:41+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0330
- 2026-12-18T09:14:26+00:00 CLAIMABLE->CLAIMED by TestB-0414
- 2026-12-18T09:16:30+00:00 CLAIMED->RUNNING
- 2026-12-18T09:16:30+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md
- 2026-12-18T09:18:37+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- '2026-12-18T09:47:51+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-18T09:16:30+00:00, age 31m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-18T09:51:03+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next0370 sample5 0 wrong
maker_run: ''
held_since: ''
kill_at: '2026-12-18T09:34:26+00:00'
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: checks 2/2
  at: '2026-12-18T09:18:37+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-18T09:18:37+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-18T09:16:30+00:00, age 31m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-18T09:47:51+00:00'
reassign_check_evidence:
- pinned plans/context/STANDARDS.draft.json (working file differs from pin; check reads the pinned bytes)
- check context_pack exit 1
- 'nc must provision the cited repo

  cite root unprovisioned: --root ''.'' is not a git repo here and no SZ_GIT_ROOT/.git ancestor — lane sync must provision the cited repo

  cite root unprovisioned: --root ''.'' is not a git repo here and no SZ_GIT_ROOT/.git ancestor — lane sync must provision the cited repo'
- check hq_note exit 0
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md d630ab8edf5899efad484f0fa6b53e7cb80fa6f523421094ef32e16d2d48e083
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17.files/submit.md 399d8b315c96057071b6418af81930353d41f8c00edd15476bd0c46d659171e5
- sha256 plans/job_instances/PDF-SEG-CONTEXT-U11S6-ravi-REG17/context_pack.md d630ab8edf5899efad484f0fa6b53e7cb80fa6f523421094ef32e16d2d48e083
review:
  by: noema-pipeline-next0370
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: segments.json S6 of 6 single panel P14 beat B098.3 consolidations empty, no invented lead-out; B098.1/B098.2 carry-in and B098.3 P14 narration verbatim in pack and locked transcript; exactly one Purpose claim closing on same-word catch; standards header T1-T4 V1-V44 equals minted set; source pins segments 633a678c transcript c3276094 oid exact fresh, volatile STANDARDS.draft pin 639904e5 drifted to 0223e06e after seal disclosed; pair noema-REG17 identical input_sha a67243bc, side-review yes TestB-agent maker TestB-0414; skill_sha 80910dfcd282 injected-body verified recomputed equal both copies; verdict yes'
  at: '2026-12-18T09:51:03+00:00'
reviewed_at: '2026-12-18T09:51:03+00:00'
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
