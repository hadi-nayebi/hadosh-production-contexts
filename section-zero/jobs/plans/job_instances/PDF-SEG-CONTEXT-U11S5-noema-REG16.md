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
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16/context_pack.md --unit unit-11 --segment S5 --segment-index 5 --prev-segment S4 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16.files/submit.md --instance PDF-SEG-CONTEXT-U11S5-noema-REG16 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U11S5-noema-REG16
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG16 (graduated PDF-SEG-CONTEXT re-tested at the current type version v12; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-11 S5 (panels P12,P13; beats B098 | B098.1+B098.2 consolidated on P13) from DONE PDF-SEGMENT-U11-ravi-PROD; no SEG-CONTEXT test or regression round has ever run on unit-11 S5 (earlier unit-11: S3
  REG9 only). Owed work: production pack PDF-SEG-CONTEXT-U11S5-ravi-PROD exists, so this is before/after evidence at v12. Aspect: penultimate segment (index 5 of 6, prev S4) whose second panel consolidates
  two beats - the pack must carry the S4->S5 hand-off, keep B098.1 and B098.2 together on P13 without inventing a third panel, and lead out to the single-beat closing S6, from the locked transcript only.
  Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
  sha: 633a678c2d3675007b9d3210df0af5bfeb294a02
- path: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
  sha: c327609470d750d8b2d938cd59335747ae92c1d1
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
scope:
  video: section-zero
  unit: unit-11
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U11-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0400
claimed_at: '2026-12-18T10:14:59+00:00'
done_at: '2026-12-18T10:14:59+00:00'
own_minutes: 7
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16/context_pack.md
side_review:
  by: noema-pipeline-next0410
  verdict: 'yes'
  evidence: penultimate S5 index 5/6 panels P12/P13 beats B098/B098.1/B098.2 consolidated P13 verified segments.json at cited sha, narration quotes verbatim locked transcript, exactly one Purpose prompt-as-direction,
    carry_in S4, standards T1-T4 V1-V44
  at: '2026-12-18T10:21:26+00:00'
side_reviews:
- by: noema-pipeline-next0410
  verdict: 'yes'
  at: '2026-12-18T10:21:26+00:00'
attempts: 1
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 12
lead_inbox: inbox_noema
unit_dir: plans/context/units/unit-11
transcript: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U11S5-noema-REG16/context_pack.md
segment_index: 5
prev_segment: S4
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44
minted_by: ravi
input_space: unit-11 S5 consolidated-panel penultimate segment (PDF-SEGMENT-U11-ravi-PROD); first S5 context regression
hadi_verdict: false
transcript_sha: c327609470d750d8b2d938cd59335747ae92c1d1
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
held_minutes: 0
input_sha: 421b0205ef4c47ae7c1693119a2bf41816eac8ed
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: ravi-mint-0340
  at: '2026-12-18T08:45:26+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice): (a) clone of clean REG9 template, distinct aspect consolidated P13 penultimate S5 never regression-tested, side-correct inbox, same input both sides, priority
    12, held_on empty, dep PDF-SEGMENT-U11-ravi-PROD DONE; (b) mint_critique audit p0 clean both copies, identical input_sha 421b0205, source pins rehashed current (segments 633a678c, transcript c3276094,
    STANDARDS 639904e5), segment_index 5/prev S4 from segments.json, targets side-disjoint, accept_output false. Pass2 owed non-minting side (noema) before CLAIMABLE.'
  side: ravi
- pass: 2
  by: noema-pipeline-next0310
  at: '2026-12-18T08:56:29+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-SEG-CONTEXT-U11S5-noema-REG16 pri12 v12 ravi-minted; identical input_sha 421b0205ef4c both copies same objective/source/scope, source pins 3/3 oid exact fresh (segments
    633a678c, transcript c3276094, STANDARDS.draft 639904e5 current), dep PDF-SEGMENT-U11-ravi-PROD DONE + prev PDF-SEG-CONTEXT-U11S4-ravi-PROD DONE, segments.json S5 of 6 beats B098/B098.1/B098.2 panels
    P12/P13 consolidated P13 verified, segment_index 5 prev S4, targets side-disjoint absent fresh, held_on empty, pass1 clean present, no MISSING, skill_sha 80910dfcd282 injected-body verified recomputed
    equal both copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T08:45:09+00:00 PLANNED->PENDING minted
- 2026-12-18T08:56:29+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0310
- 2026-12-18T08:58:11+00:00 CLAIMABLE->CLAIMED by Forward-0355
- 2026-12-18T10:08:09+00:00 CLAIMED->KILLED kill-scan noema-pipeline-next0390 first kill past kill_at, claimer Forward-0355 no seal, context_pack/submit absent fresh head, never merge partial; cause claim-without-execution-session
  inside 20min kill window (pair ravi REG16 DONE same input, type/input not fault); change reactivate next unit attempts+1 claim fields cleared different worker claims oldest-ready
- 2026-12-18T10:12:27+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0395 attempts 0->1 claim fields cleared, pair PDF-SEG-CONTEXT-U11S5-ravi-REG16 DONE identical input_sha 421b0205,
  source pins segments 633a678c transcript c3276094 oid exact fresh STANDARDS.draft volatile repin 639904e5->0223e06ee19c, skill_sha 80910dfc injected-body verified recomputed equal both copies, targets
  absent fresh; change different worker executes same-wake next unit, never merge partial (first kill expired claim Forward-0355, no seal)
- 2026-12-18T10:14:59+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0400 pri12
- 2026-12-18T10:14:59+00:00 CLAIMED->SUBMITTED context pack unit-11 S5 P12/P13 B098/B098.1/B098.2 consolidated P13 purpose1 cites head sha standards T1-T4 V1-V44 pdf_checks context clean except cite root
  unprovisioned note PASS skill injected-body verified
- ? 2026-12-18T10:21:26+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0410 non-maker, seal sampled 5 claims 0 wrong
  : penultimate S5 index 5/6 panels P12/P13 beats B098/B098.1/B098.2 consolidated P13 verified segments.json at cited sha, narration quotes verbatim locked transcript, exactly one Purpose prompt-as-direction,
    carry_in S4, standards T1-T4 V1-V44
- 2026-12-18T10:24:06+00:00 IN_REVIEW->DONE
maker_run: noema-pipeline-next0400
held_since: ''
claimed_head: fb995b681529e4108972cfede8a4e095b2db2393
kill_at: ''
reviewed_at: '2026-12-18T10:24:06+00:00'
review_wait_minutes: 9.1
review:
  by: ravi-Context-agent
  verdict: 'yes'
  evidence: checks 2/2
  at: '2026-12-18T10:24:06+00:00'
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
