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
  path: plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md --unit unit-06 --segment S2 --segment-index 2 --prev-segment S1 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38.files/submit.md --instance PDF-SEG-CONTEXT-U6S2-ravi-REG38 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U6S2-ravi-REG38
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG38 (graduated PDF-SEG-CONTEXT re-tested at current type version; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-06
  S2 (panels P3,P4,P5; beats B059 | B059.1 | B060) from DONE PDF-SEGMENT-U6-ravi-PROD; earlier unit-06 SEG-CONTEXT pairs never covered S2 (only ravi PROD copy), and S2 is the earliest story-order segment
  with no context pair after REG37 completed unit-10 S2-S6. Aspect: segment_index 2 of 4, prev S1, carry_in from S1 - boats could be described with many more properties, three chosen because three dimensions
  can be pictured at once, choose a different three (slot-machine dials roll, no narration), then price, carrying capacity and time on board turn boats with similar uses toward similar directions, exactly
  as locked; no S1 material repeated as new and no S3 B061 goods/sport/patrol/cruise/houseboat material invented, from the locked transcript only. standards_ids are the WHOLE transcript+visual groups from
  pinned STANDARDS.draft.json (T1-T4, V1-V45) per A-1316. Same input both sides.'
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
  segment: S2
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38.md
- plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U6-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-1047
claimed_at: '2026-12-19T15:48:30+00:00'
done_at: '2026-12-19T15:49:54+00:00'
own_minutes: 1.4
attempts: 0
writer: Noema
reviewer_writer: Ravi
priority: 5
run_kind: test
unit_dir: plans/context/units/unit-06
transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
segment_index: 2
prev_segment: S1
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
accept_output: false
input_space: unit-06 S2 different-three-axes segment (PDF-SEGMENT-U6-ravi-PROD); first unit-06 S2 context regression
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
hadi_verdict: false
transcript_sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
side: ravi
lead_inbox: inbox_ravi
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
minted_by: ravi
input_sha: 8cd2bb523a3f677cb1fd0846d35db39b109b1e26
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint1034
  at: '2026-12-19T15:40:28+00:00'
  verdict: clean
  note: 'pass1 checked twice before record (create-criticize-update x2): (1) inputs exist, unit-06 S2 panels P3-P5 beats B059/B059.1/B060 index2 of 4 prev S1 per DONE PDF-SEGMENT-U6-ravi-PROD segments.json,
    prev PDF-SEG-CONTEXT-U6S1-ravi-PROD DONE, priority5 held_on empty, no prior U6S2 context pair in local tree or FETCH_HEAD (only ravi PROD copy), earliest story-order unpaired segment after REG37; (2)
    recheck: pair diff side tokens+mint second only, input_sha 8cd2bb52 skill_sha 80910dfc identical, type_version12 both, 3 source pins match FETCH_HEAD blobs (segments 3a7e1415, transcript 63f7522f, standards
    02ed877b), standards_ids WHOLE transcript+visual groups T1-T4 V1-V45 per A-1316, deliverable check binds --unit unit-06 --segment S2 --segment-index 2 --prev-segment S1, target outputs absent, mint_critique
    audit p0 clean both exit0; pass2 owed noema (minted_by ravi both), leave PENDING'
  side: ravi
- pass: 2
  by: noema-wakeup1043
  at: '2026-12-19T15:46:59+00:00'
  verdict: clean
  note: 'pass2 non-minting-side recheck at head 2babc88a: pair diff side tokens+mint second only, input_sha 8cd2bb52 skill_sha 80910dfc identical, segments blob 3a7e1415 S2=P3/P4/P5 beats B059/B059.1/B060
    index2of4 prev S1, transcript blob 63f7522f B059 many-more-properties/three-dimensions B059.1 different-three slot dials B060 price/carry/time similar-uses-similar-directions matches objective, B061
    S3 excluded, prev PDF-SEG-CONTEXT-U6S1-ravi-PROD DONE, standards pin 02ed877b whole T1-T4 V1-V45, deliverable check binds unit-06 S2 index2 prev S1; CLAIMABLE'
  side: noema
held_since: ''
history:
- 2026-12-19T15:40:04+00:00 PLANNED->PENDING minted
- 2026-12-19T15:46:59+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T15:48:30+00:00 CLAIMABLE->CLAIMED by Production-1047
- 2026-12-19T15:49:54+00:00 CLAIMED->RUNNING
- 2026-12-19T15:49:54+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md
- 2026-12-19T15:51:39+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- 2026-12-19T16:02:13+00:00 IN_REVIEW->DONE cross-review yes by noema-antistall1058
maker_run: Production-1047
held_minutes: 0
kill_at: '2026-12-19T16:08:30+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U6S2-ravi-REG38/context_pack.md
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: sample-5 claims checked against cited transcript/visual standards, wrong-count 0/5, cites resolved in context_pack.md
  at: '2026-12-19T15:51:39+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-19T15:51:39+00:00'
reviewed_at: '2026-12-19T16:02:13+00:00'
review_wait_minutes: 12.3
review:
  by: noema-antistall1058
  verdict: 'yes'
  evidence: "cross sampled 5 claims from pack (14 claims, blob c977c19e) vs pinned transcript 63f7522f segments 3a7e1415 standards 02ed877b, wrong-count 0/5: (1) Purpose swap three pictured properties for different three, price/carry/time together similar uses similar directions = B059/B059.1/B060; (2) S2 index2of4 P3-P5=B059/B059.1/B060 no consolidations per segments.json; (3) P3+P5 balloons verbatim B059/B060; (4) P4 balloon verbatim B059.1, slot dials roll about two seconds no narration, lands on three ordinary properties not a purpose axis (composite, transcript header Hadi 23:29); (5) whole-group claims present in-pack (13 arrows, narration-adds-meaning, apply-groups-whole) per r-2496.4, no S1 B057/B058 repeat as new, no S3 B061 material. Cross yes; pair not clean-star while noema twin pack omits whole-group claims and pack-check bind unlanded (n-3159)"
  at: '2026-12-19T16:02:13+00:00'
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
