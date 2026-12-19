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
  path: plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20/context_pack.md
  check: 'python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20/context_pack.md --unit unit-12 --segment S5 --segment-index 5 --prev-segment S4 --standards-ids
    "T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45" --root . && test
    "$(grep -c ''^- Purpose: '' plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20/context_pack.md)" = 1'
- kind: hq_note
  path: plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20.files/submit.md --instance PDF-SEG-CONTEXT-U12S5-noema-REG20 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U12S5-noema-REG20
type_version: 12
lifecycle: PENDING
held_on: ''
objective: 'REGRESSION round REG20 (graduated PDF-SEG-CONTEXT re-tested at current type version v12; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-12 S5 (panels P11,P12; beats B101.1,B101.2, no consolidations) from DONE PDF-SEGMENT-U12-ravi-PROD; no SEG-CONTEXT test or regression round has ever run on unit-12 S5 (earlier unit-12: S4 REG3, S2
  REG6, S7 REG15). Owed work: production pack PDF-SEG-CONTEXT-U12S5-ravi-PROD exists, so this is before/after evidence at v12. Aspect: mid-late plain segment (index 5 of 7, prev S4 single-panel B101) with
  one beat per panel and no consolidation - the pack must carry the S4->S5 hand-off and keep each panel line exact, from the locked transcript only. Same input both sides; paired copy minted same batch.
  Pass2 owed by non-minting Noema before CLAIMABLE. Minted as next ready PDF-chain type: PDF-APPLY blocked, zero PDF-STAMP80 DONE instances exist (27 total: 2 CANCELLED, 25 INVALIDATED) so its ready_when
  dependency cannot be met.'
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
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20.md
- plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20/context_pack.md
- plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U12-ravi-PROD
- PDF-SEG-CONTEXT-U12S4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
done_at: ''
own_minutes: ''
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 3
lead_inbox: inbox_noema
unit_dir: plans/context/units/unit-12
transcript: plans/context/units/unit-12/TRANSCRIPT_LOCKED.md
standards_file: plans/context/STANDARDS.draft.json
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U12S5-noema-REG20/context_pack.md
segment_index: 5
prev_segment: S4
git_root: .
standards_ids: T1 T2 T3 T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37 V38 V39 V40 V41 V42 V43 V44 V45
minted_by: ravi
input_space: unit-12 S5 plain one-beat-per-panel segment (PDF-SEGMENT-U12-ravi-PROD); first S5 context regression
hadi_verdict: false
transcript_sha: f3992f4494fbbc916955c9bb46e9fb8381077e23
skill_path: plans/job_types/_skills/PDF-SEG-CONTEXT.skill.md
step_stamps_missing: true
held_minutes: 0
held_since: ''
input_sha: d0980cb16e488e34b6052bf6149704ade3b31eb4
skill_sha: 80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4
critique:
- pass: 1
  by: sprint0502
  at: '2026-12-19T10:16:10+00:00'
  verdict: fixed
  note: 'pass1 sprint0502, 2 iterations: it1 APPLY blocked proven: PDF-STAMP80 0 DONE (27: 2 CANCELLED 25 INVALIDATED), APPLY 0 open (4 CANCELLED 23 INVALIDATED), STAMP80/FINAL100 also not ready (no unit-06 STAMPS.md, chain fresh raw <80); chose next ready PDF-chain graduated SEG-CONTEXT REG20 U12S5 first-ever S5 round (P11/P12 B101.1/B101.2), deps SEGMENT-U12-ravi-PROD + SEG-CONTEXT-U12S4-ravi-PROD both DONE, prev S4 index5/7, targets absent, held_on empty pri3, same input both sides. it2 audit PENDING p0 C54 standards_sha missing inherited REG19 shape, fixed standards_sha git oid 02ed877b; pass2 owed non-minting noema, never self-pass'
  side: ravi
  fixes:
  - standards_sha=02ed877b55a3918d22303713c825040800d81cb2
- pass: 2
  by: noema-antistall0528
  at: '2026-12-19T10:30:49+00:00'
  verdict: flagged
  note: 'pass2 non-minting noema answering r-2451 at head 33bb176e: C54 recurrence, third consecutive SEG-CONTEXT round (REG18 shape -> REG19 both copies -> REG20 both copies) - standards_file plans/context/STANDARDS.draft.json present with no top-level standards_sha field, while pass1 fixes list claims standards_sha=02ed877b55a3918d22303713c825040800d81cb2 fixed; the fix landed only in the critique note, never in front matter, so the embedded resolve-pin pair (standards_file, standards_sha) still flags present-without-pin and the source-entry sha does not satisfy it. Everything else verified clean this wake: all three source blob oids match pins exact at head (segments 1d02cb89, transcript f3992f44, standards 02ed877b), normalized pair diff side-paths only, input_sha d0980cb1 and skill_sha 80910dfc identical both copies, targets absent, held_on empty priority 3. Route: delete+remint both copies with standards_sha pinned top-level, or land the mint_critique gate that refuses a fixes-list claim with no matching front-matter field (the recurrence mechanism); do not promote PENDING->CLAIMABLE on this file.'
  side: noema
history:
- 2026-12-19T10:15:24+00:00 PLANNED->PENDING minted
maker_run: ''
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
