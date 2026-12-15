---
id: PDF-02
slug: beat-segmentation
title: Beat segmentation
category: pdf
layer: pdf
stage: transcript-to-pdf
kind: leaf
status: draft-for-review
version: 1
owner_role: forward
side_chats: ["forward"]
filter_tags: ["pdf", "beat-segmentation", "leaf", "transcript-input"]
pick_when: "unit transcript exists and this job's inputs are present and unclaimed"
do_not_pick_when: "inputs missing, frozen span B041-B048, or same unit/panel already claimed"
inputs:
  primary: "unit transcript (unlocked boundaries)"
  context_sources: ["unit transcript", "Hadi ARC/walkthrough words", "beat map", "reference pack", "Unit 1 v9 standard"]
outputs:
  primary: "beat map: beat id -> transcript lines + boundary reasons"
  shared_location: "section-zero/jobs/plans/job-instructions/pdf/PDF-02-beat-segmentation.md"
depends_on: []
blocks: []
estimated_minutes: {min: 5, peak: 8, max: 10}
timing:
  target_minutes: 8
  checkpoint_minutes: 10
  split_if_over_minutes: 10
  rule: "over max = stop, record cause in job file, split or escalate; never silently overrun"
review:
  reviewer: "different worker, never the maker"
  sample: "5 claims from report file"
  verdict: "pass|fail with evidence"
communication:
  hq_json: "only if Ravi/Hadi direct it; legacy HQ.json is archive unless reactivated"
  git_inbox: "seal completion/blocker to lead via git inbox create-only file same wake"
  email: "lead-to-lead planning/decisions only, per Hadi 2026-12-15"
commit_schema:
  subject: "<JOB-ID> <what>"
  trailers: ["Job-Type: PDF-02", "Category: pdf", "Film-Delta: <none|description>", "System-Delta: <none|description>", "Seal-Type: pdf", "Seal-Output: <path>", "Seal-Review: <pending|pass|fail>", "Schema-Version: 1"]
  rule: "non-conforming commit is rejected with field-by-field reasons; BLOCKED seal needs cause/retry/owed_age"
---

# PDF-02 — Beat segmentation

## Purpose
Split unit transcript into beats where boundaries are not locked.

## How it starts / context gathering
1. Claim before work: fresh-head check that the row is pending, unclaimed, inputs exist, span avoids frozen B041-B048.
2. Gather context in this order: unit transcript (primary input) → beat map → Hadi ARC/walkthrough words for the unit → reference pack → Unit 1 v9 standard → prior panels of the unit.
3. Write claim + start time in the job file and commit (git is the workplace) before long work.
4. If a named input does not exist, do not start: record `depends_on:` with the exact missing input and post the blocker same wake.

## Steps
1. Read full unit transcript in story order.
2. Mark idea/visual-change boundaries.
3. Assign every line once; no gaps, no overlaps.
4. State boundary reason per beat; flag uncertain boundaries for Hadi/Ravi.

## Output
beat map: beat id -> transcript lines + boundary reasons. Output lives in the shared location, never private/local only; local-only work does not count.

## Acceptance test
- Output exists in shared files and is readable by the reviewer.
- Transcript words exact where transcript is shown; conflicts open, not resolved.
- 13 arrows where local space shows; computer-space theme held; transcript most obvious.
- Different-worker review samples 5 claims from the report file: pass only if wrong ≤1/5 with evidence.

## Timing
One instance = ONE segment/scene of the unit (not the whole unit); a unit opens one PDF-02 instance per segment in parallel, so own execution stays ≤10 min (Hadi 2026-12-14 18:30/23:51). Whole-unit segmentation as one job is the oversized form this replaces.
Estimated 5-10 own minutes, peak 8. Checkpoint at 10: if not landed, record cause (too broad / missing input / stale queue / unclear acceptance / tool block / collision / rework), split the job, and escalate the pattern — do not repeat the same oversized job.

## Communication
- Completion, blocker, or verdict is sealed to the lead in git inbox (create-only file) the same wake, with readback.
- HQ.json only if Ravi/Hadi direct it; do not revive legacy channels silently.
- Email is lead-to-lead planning/decisions per Hadi 2026-12-15; side chats route through main.

## Final stamp (git commit schema)
Subject `<JOB-ID> <what>` plus trailers Job-Type, Category, Film-Delta, System-Delta, Seal-Type, Seal-Output, Seal-Review, Schema-Version (see front matter). A job is incomplete until delivery is sealed; prepared/drafted = not done, zero credit. Blocked delivery uses a BLOCKED seal with cause, retry time, and owed age.

## Failure / blocker
Name the exact missing input or defect, the owner who can unblock, a deadline, and alternative unblocked work taken instead. A blocker slipping twice gets an exact question to its owner plus alternative work the same wake.
