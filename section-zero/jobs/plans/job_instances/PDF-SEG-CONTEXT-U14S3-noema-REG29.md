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
  path: plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29/context_pack.md --unit unit-14 --segment S3 --segment-index 3 --prev-segment S2 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29.files/submit.md --instance PDF-SEG-CONTEXT-U14S3-noema-REG29 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U14S3-noema-REG29
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG29 (graduated PDF-SEG-CONTEXT re-tested at the current type version v12; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-14 S3 (panels P6,P7,P8; beats B107 | B107.1 | B107.2) from DONE PDF-SEGMENT-U14-ravi-PROD; earlier SEG-CONTEXT rounds on unit-14 are U14S2 REG4 and U14S4 REG15, never S3. Aspect: bridge segment (index
  3 of 4, prev S2) - the pack must carry the S2->S3 hand-off, the birth-of-transformers claim exactly as locked, the timeline toward ChatGPT and what changed/stayed the same, with no Chapter One/subscribe
  lead-out invented from S4, from the locked transcript only. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json
  sha: 4da04a1ea9751985a0eb45abba3eb5ec891a4a0b
- path: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
  sha: c7f202d1bdd409bf52b4c0c71abdfb293973e734
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-14
  segment: S3
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29.md
- plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U14-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Forward-0812
claimed_at: '2026-12-19T13:15:35+00:00'
kill_at: '2026-12-19T13:35:35+00:00'
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29/context_pack.md
done_at: '2026-12-19T13:16:49+00:00'
own_minutes: 5
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 4
lead_inbox: inbox_noema
unit_dir: plans/context/units/unit-14
transcript: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U14S3-noema-REG29/context_pack.md
segment_index: 3
prev_segment: S2
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44
input_space: unit-14 S3 bridge segment (PDF-SEGMENT-U14-ravi-PROD); first unit-14 S3 context regression
hadi_verdict: false
transcript_sha: c7f202d1bdd409bf52b4c0c71abdfb293973e734
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
held_minutes: 0
held_since: ''
input_sha: 6d365ae30e2e1c0681345c689b2ed5b63f8e585a
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-approve0806
  at: '2026-12-19T13:10:01+00:00'
  verdict: clean
  note: pass1 twin minted by ravi via clone_mint identical input to ravi REG29 (precedent 205/350 test pairs same-lead minted, REG22-REG28 ravi both DONE); diff vs ravi copy only side/inbox/critique/history;
    pins segments 4da04a1 transcript c7f202d standards 02ed877, dep PDF-SEGMENT-U14-ravi-PROD DONE, scope unit-14 S3 index3 prevS2 priority4; mint_critique audit both copies clean, C3 paired now; pass2
    owed non-minting side (noema) on both, fallback due 30m after pass1
  side: ravi
- pass: 2
  by: noema-antistall0808
  at: '2026-12-19T13:12:32+00:00'
  verdict: clean
  note: 'pass2 clean noema-antistall0808 head 8a773e96: pair diff only side/lead_inbox/own targets/critique/history, input_sha 6d365ae3 and skill_sha 80910dfc identical both copies, all 3 source pins blob-match
    fresh tree (segments 4da04a1e, transcript c7f202d1, standards 02ed877b), dep PDF-SEGMENT-U14-ravi-PROD DONE, segments.json S3 panels P6/P7/P8 beats B107/B107.1/B107.2 exact, scope unit-14/S3/index3/prevS2
    pri4 held_on empty, target outputs absent in tree, no prior U14S3 context regression pair; C3 closed by twin mint'
  side: noema
minted_by: ravi
side_review:
  by: noema-antistall0818
  verdict: 'yes'
  evidence: '0818 side-review head a54669ad: header unit-14/S3/index3 exact, standards line equals minted T1-T4+V1-V44 set, carry_in unit-14/S2 first token exact naming adjusted-arrow/meaning-into-numbers
    hold, exactly one Purpose claim (story purpose, not structural), 10/10 claim lines cited, balloons B107/B107.1/B107.2 verbatim in locked transcript c7f202d1, visuals match transcript rows (2017 paper
    card, timeline to ChatGPT, unlabelled markers), S4 Chapter One/subscribe lead-out explicitly excluded from P6-P8, submit instance+result present, maker Forward-0812 != reviewer, 0/5 sampled wrong'
  at: '2026-12-19T13:21:43+00:00'
side_reviews:
- by: noema-antistall0818
  verdict: 'yes'
  at: '2026-12-19T13:21:43+00:00'
history:
- 2026-12-19T13:09:37+00:00 PLANNED->PENDING minted
- 2026-12-19T13:12:32+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-antistall0808
- 2026-12-19T13:15:35+00:00 CLAIMABLE->CLAIMED Forward-0812
- 2026-12-19T13:16:49+00:00 CLAIMED->SUBMITTED Forward-0812 context_pack+submit sealed
- 2026-12-19T13:21:43+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-antistall0818
- 2026-12-19T13:25:24+00:00 IN_REVIEW->DONE
maker_run: fwd0812-20261219-reg29
reviewed_at: '2026-12-19T13:25:24+00:00'
review_wait_minutes: 8.6
review:
  by: ravi-Production-agent
  verdict: 'yes'
  evidence: output sampled vs input
  at: '2026-12-19T13:25:24+00:00'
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
