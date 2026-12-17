---
type_id: PDF-SEG-CONTEXT
title: Segment context pack
group: pdf
subgroup: production
version: 7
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
  in same unit; proven by pdf_checks context'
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
- scope
- target_files
- target_paths
- unit_dir
- transcript
- standards_file
- context_pack
- segment_index
- prev_segment
- git_root (a git repo holding the cited commits
- e.g. the sz-jobs mirror; plans/ working tree is not a repo)
- standards_ids (space-joined ids, e.g. T1 T2 V5 V7; the deliverable check quotes it so the space form stays one argument)
- lead_inbox
compartment: segment
info_flow: transcript->PDF
deliverables:
- kind: context_pack
  path: plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md
  check: python3 plans/core/jobs/pdf_checks.py context plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md --unit unit-06 --segment S1 --segment-index 1 --prev-segment none --standards-ids "T1 T2 T3
    T4 V1 V2 V3 V4 V5 V6 V7 V8 V9 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V25 V26 V27 V28 V29 V30 V31 V32 V33 V34 V35 V36 V37" --root /home/hatch/workspace/section-zero/repo
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-CONTEXT-U6S1-noema-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-CONTEXT-U6S1-noema-submit.md --instance PDF-SEG-CONTEXT-U6S1-noema --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-CONTEXT-U6S1-noema
type_version: 7
lifecycle: DONE
held_on: ''
objective: Context pack for Unit 6 segment 1 (B057-B058) from Noema job 1 segments (first-run job 2)
source:
- path: plans/job_instances/PDF-SEGMENT-U6-noema/segments.json
  sha: bbac75a01377bfb383dc2c254a8202430ee9f679
- path: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-06
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema.md
- plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md
- plans/hq/inbox_noema/PDF-SEG-CONTEXT-U6S1-noema-submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U6-noema
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-wake2013
claimed_at: ''
done_at: '2026-12-16T01:17:00+00:00'
own_minutes: ''
attempts: 0
writer: Noema
reviewer_writer: Ravi
history:
- 2026-12-16T01:17:00+00:00 PLANNED->HELD waiting PDF-SEGMENT-U6-noema DONE stamp (cross-review PASS r-873, engine stamp pending)
- '2026-12-16T01:29:00+00:00 HELD->DONE paperwork close: pack written 20:17 EST, checks PASS, cross-review PASS; claimed_at/own_minutes not recorded (no claim, start not stamped) so left blank; divergence: pack unit unit-06 vs Ravi U6, PDF-SEG-CONTEXT has no canonical pin (finding for next version, pack not edited)'
- '2026-12-16T01:33:00+00:00 cross-review by Ravi PASS: D1 pdf_checks context exit 0, D2 container_checks note exit 0 (rerun 20:33 EST against fresh git, local==git); review_method sample 5 claims resolved at cited sha 58812c1, 0/5 wrong (S1 B057+B058 P1/P2 no consolidations matches her segments.json; B057/B058 narration, B056 hinge, purpose-composite, verbatim-except-B060/B059.1 all match TRANSCRIPT_LOCKED.md; cited blobs equal pinned source shas). Divergences vs Ravi pack, none her error: (1) unit unit-06 vs U6, both exit 0, type v7 has no canonical pin = ambiguity, v8 pin owed; (2) S1 covers B057-B058 vs Ravi B057-B059 + B059 narration line, inherited from job-1 segmentation divergence, each pack faithful to its own segments.json input; (3) cite sha differs per side, type requires only a resolving sha. Lifecycle stays DONE.'
held_since: '2026-12-16T01:17:00+00:00'
review:
  by: ravi
  verdict: 'yes'
  evidence: 'transcribed 2026-12-16 GAPS-2036 from history line 2026-12-16T01:33:00+00:00 cross-review by Ravi PASS (pdf_checks context exit 0, container_checks note exit 0, sample 5 claims 0/5 wrong); history line kept verbatim above'
  at: '2026-12-16T01:33:00+00:00'
reviewed_at: '2026-12-16T01:33:00+00:00'
held_count: 1
---
# PDF-SEG-CONTEXT — Segment context pack
## 1. Start
Build the segment context pack. Ready only when PDF-SEGMENT instance is DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Harvest reference frames, fixed camera/rig rules named in injected visual standards, and standards; pack shape: header lines unit:/segment:/segment_index: equal to scope, a 'standards: <ids>' line whose token set equals minted standards_ids (space-joined, from injected transcript+visual groups, e.g. standards_ids = 'T1 T2 V5 V7' and the pack line reads 'standards: T1 T2 V5 V7'; the deliverable check quotes "<standards_ids>" so the space form is one argument, never unquoted argv splitting), carry_in: none at segment_index 1 else carry_in: <unit>/<prev_segment> <state> (first token exact), then each claim as one '- <claim> cite: <repo-path> @<sha>' line (repo-path is relative to the repository root, e.g. section-zero/jobs/plans/...; it must exist at that commit in <git_root>). Every non-empty line is a named header line or a cited '- ' claim; uncited prose refuses (r4). prev_segment fill is 'none' at index 1, else previous segment id; mint STOP if missing. (~5 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- 'Deliverable checks pass; pdf_checks context refuses fake cite, uncited claim, non-claim prose line, duplicate header, carry_in substring (U10/seg-10 for U1/seg-1), standards ids != minted set (X9 Z9 plant), header segment != scope; CRLF pack passes; empty note refuses; good pack with space-joined standards_ids substituted into the quoted check exits 0 (r5: unquoted space form exited 2 ''''unrecognized arguments'''').'
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-CONTEXT@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.

## Step stamps (EST)
- 'step1 claim: 20:17 refused/not attempted HELD (dependency SUBMITTED, cross-review PASS in r-873, DONE stamp pending in engine) — mirrors Ravi side HELD r-875'
- 'step2 pack: 20:17 written from Noema job-1 segments S1 B057-B058'
- 'step3 checks+note: wake2013 note n-1939; seal NOT done (no claim)'
