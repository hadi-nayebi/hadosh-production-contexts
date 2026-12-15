---
id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
kind: leaf
status: draft-for-review
version: 1
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
depends_on: [PDF-SEG-CONTEXT]
inputs: [context pack, transcript]
readiness: pickable only when depends_on inputs exist; else HELD held_on exact input
instance_fields: {lifecycle: PLANNED, held_on: null, source: null, source_sha: null, target_files: [], target_paths: [], may_create_paths: [], attempts: 0, redo_of: null, claimed_by: null, claimed_at: null, done_at: null, readiness_stage: null}
review: {different_worker: true, sample_claims: 5, pass: wrong<=1/5}
communication: {seal_inbox_note: true, email: lead-to-lead planning/decisions only}
commit_schema: {trailers: [Job-Type, Category, Film-Delta, System-Delta, Seal-Type, Seal-Output, Seal-Review, Schema-Version], checker: refuse unlisted target_files/paths; FILL/LINK never add/remove keys}
shared_location: section-zero/jobs/plans/job_types/pdf/
---
# PDF-SEG-DRAFT — Segment draft layout+balloons+effects
## Start
Objective: Segment draft layout+balloons+effects. Instance inputs: context pack, transcript. Claim first (git commit, first-commit-wins), claimed_at starts kill clock (20 min).
## Context gathering
Read instance front matter, depends_on producer outputs, unit transcript/PDF context as applicable, Hadi ARC/walkthrough for the beat, standards. Missing input: HELD held_on exact input, take other work same wake.
## Steps (timed, own work 9 min)
1. Verify inputs/source sha; invalidate dependents if sha changed. (~1 min)
2. skeleton layout; balloons transcript words max2/panel; visual narration; effect annotation. (~7 min)
3. Self-check vs done-check; stage seal: validator/readback. (~1 min)
## Done-check (deterministic vs instance front matter)
panel-beat map complete; transcript most obvious; effects shown. Commit touches only target_files/target_paths (may_create_paths CREATE only).
## Report + git stamp
Report lines: result, evidence, readiness_stage, durations claimed_at/done_at. Commit trailers Job-Type/Category/Film-Delta/System-Delta/Seal-*/Schema-Version. SEALED = remote readback + one-line inbox note.
## Failure
BLOCKED -> HELD with exact cause, worker takes other work. Killed at kill_at: partial never merged, exact step/cause, change something, reactivate; twice killed diagnose type vs input. REJECTED -> -R different worker.
