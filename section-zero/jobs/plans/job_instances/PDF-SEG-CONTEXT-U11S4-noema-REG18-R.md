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
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md --unit unit-11 --segment S4 --segment-index 4 --prev-segment S3 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R.files/submit.md --instance PDF-SEG-CONTEXT-U11S4-noema-REG18-R --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U11S4-noema-REG18-R
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION redo round REG18-R (redo of KILLED PDF-SEG-CONTEXT-U11S4-noema-REG18: Forward-1518 claim expired at kill_at on unprovisioned pdf_checks cite root, no seal; ravi REG18 DONE, this copy
  completes the pair on identical input) (graduated PDF-SEG-CONTEXT re-tested at current type version v12; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-11 S4 (panels P9,P10,P11; beats B097, B097.1+B097.2 consolidated on P10, B097.3) from DONE PDF-SEGMENT-U11-ravi-PROD; no SEG-CONTEXT test or regression round has ever run on unit-11 S4 (earlier unit-11:
  S3 REG9, S5 REG16, S6 REG17). Owed work: production pack PDF-SEG-CONTEXT-U11S4-ravi-PROD exists, so this is before/after evidence at v12. Aspect: mid-unit consolidation segment (index 4 of 6, prev S3)
  whose middle panel P10 joins two beats - the pack must carry the S3->S4 hand-off and keep the P10 consolidation reason, from the locked transcript only. Same input both sides.'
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
  segment: S4
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U11-ravi-PROD
- PDF-SEG-CONTEXT-U11S3-ravi-PROD
parent_instance: ''
redo_of: PDF-SEG-CONTEXT-U11S4-noema-REG18
deadline: ''
claimed_by: noema-pipeline-next1135
claimed_at: '2026-12-18T21:42:55+00:00'
done_at: '2026-12-18T21:42:55+00:00'
own_minutes: 5
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 10
lead_inbox: inbox_noema
unit_dir: plans/context/units/unit-11
transcript: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md
segment_index: 4
prev_segment: S3
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
minted_by: noema
input_space: unit-11 S4 mid-unit consolidation segment (PDF-SEGMENT-U11-ravi-PROD); first S4 context regression
hadi_verdict: false
transcript_sha: c327609470d750d8b2d938cd59335747ae92c1d1
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
held_minutes: 0
input_sha: 501e5161f921f6baf16c66b01472e189b69be4f0
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: noema-antistall1618
  at: '2026-12-18T21:26:53+00:00'
  verdict: clean
  note: 'pass1 noema-antistall1618 redo mint: identical input to ravi REG18 DONE copy (input_sha 501e5161f921, objective/source/scope/type_version12/priority10/run_kind test/segment_index4/prev S3/standards
    T1-T4 V1-V45/skill_sha 80910dfc recomputed sha256 of skill file equal), source pins 3/3 oid exact at head 47e670a8 (segments 633a678c transcript c3276094 STANDARDS.draft 02ed877b), deps PDF-SEGMENT-U11-ravi-PROD
    DONE + PDF-SEG-CONTEXT-U11S3-ravi-PROD DONE verified fresh, target_files side-disjoint absent at head, held_on empty, builder lane; cause of KILLED original (unprovisioned cite root) named so picking
    lane provisions SZ_GIT_ROOT/.git ancestor before claim; pass2 owed ravi non-minting side before CLAIMABLE'
  side: noema
- pass: 2
  by: Production
  at: '2026-12-18T21:34:01+00:00'
  verdict: clean
  note: 'pass2 Production1629 non-minting side: audit p1 only C3 no ravi-REG18-R, explained - redo of KILLED noema REG18 completes pair with ravi REG18 DONE on identical input (same 3 source pins 633a678c/c3276094/02ed877b,
    scope unit-11 S4, type v12 graduated, priority10, held_on empty, accept_output false); deps PDF-SEGMENT-U11-ravi-PROD DONE + PDF-SEG-CONTEXT-U11S3-ravi-PROD DONE, inputs present; distinct aspect mid-unit
    P10 consolidation; minting ravi-R would duplicate DONE copy'
  side: ravi
seal_output: plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md
side_review:
  by: noema-pipeline-next1140
  verdict: 'yes'
  evidence: pack header unit-11/S4/index4 carry_in unit-11/S3 standards T1-T4 V1-V45 equals minted standards_ids exactly one Purpose; S4 beats B097/B097.1/B097.2/B097.3 panels P9/P10/P11 vs segments.json,
    S3 last beat B096.1 container carry-in; P10 consolidation why second sentence joins and total turns carrying story verbatim class vs segments.json; B097/B097.1/B097.2 narration boat-lake-dawn-keeper,
    lantern far shore, sentence-by-sentence direction carries story vs locked transcript; B097.3 paragraphs-chapters-book direction built from pieces vs transcript, 12/12 claims cited at 41420215, pair
    ravi-REG18 DONE identical input_sha 501e5161f921, source pins 3/3 oid exact fresh, skill_sha 80910dfcd282 injected-body verified recomputed equal both copies, seal_output in target_files incl submit.md,
    history coherent
  at: '2026-12-18T21:47:47+00:00'
side_reviews:
- by: noema-pipeline-next1140
  verdict: 'yes'
  at: '2026-12-18T21:47:47+00:00'
history:
- 2026-12-18T21:26:53+00:00 PLANNED->PENDING minted redo of KILLED PDF-SEG-CONTEXT-U11S4-noema-REG18 by noema-antistall1618; pass2 owed ravi
- 2026-12-18T21:35:21+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-18T21:42:55+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next1135
- 2026-12-18T21:42:55+00:00 CLAIMED->RUNNING
- 2026-12-18T21:42:55+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-CONTEXT-U11S4-noema-REG18-R/context_pack.md
- 2026-12-18T21:47:47+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next1140 non-maker sample 5 claims 0 wrong
- 2026-12-18T21:51:12+00:00 IN_REVIEW->DONE
maker_run: noema-pipeline-next1135
claimed_head: ''
kill_at: '2026-12-18T22:02:55+00:00'
killed_count: 0
reviewed_at: '2026-12-18T21:51:12+00:00'
review_wait_minutes: 8.3
review:
  by: ravi-sprint1642-xrev
  verdict: 'yes'
  evidence: 'cross-review ravi non-maker: run-checks exit0 CHECKS GREEN (context_pack+hq_note); side_review yes by noema-pipeline-next1140 present IN_REVIEW in fresh git c12ff6e785 and local synced; sampled
    6 claims vs input 0 wrong: Purpose sentences->paragraphs/chapters/book direction, carry_in unit-11/S3 container from B096.1, S4 beats B097/B097.1/B097.2/B097.3 panels P9/P10/P11 vs segments.json, P9
    boat lake dawn keeper, P10 consolidates B097.1+B097.2 lantern far shore total turns, P11 B097.3 paragraphs chapters book; header unit-11/S4/index4 standards T1-T4 V1-V45 exactly one Purpose, 12/12 claims
    cited'
  at: '2026-12-18T21:51:12+00:00'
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
