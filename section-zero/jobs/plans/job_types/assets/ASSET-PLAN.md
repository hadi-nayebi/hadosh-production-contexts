---
id: ASSET-PLAN
title: Asset plan from 100% PDF
group: assets
kind: leaf
status: draft-for-review
version: 1
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
depends_on: [PDF-FINAL100]
inputs: [100% PDF context extraction]
readiness: pickable only when depends_on inputs exist; else HELD held_on exact input
instance_fields: {lifecycle: PLANNED, held_on: null, source: null, source_sha: null, target_files: [], target_paths: [], may_create_paths: [], attempts: 0, redo_of: null, claimed_by: null, claimed_at: null, done_at: null, readiness_stage: null}
review: {different_worker: true, sample_claims: 5, pass: wrong<=1/5}
communication: {seal_inbox_note: true, email: lead-to-lead planning/decisions only}
commit_schema: {trailers: [Job-Type, Category, Film-Delta, System-Delta, Seal-Type, Seal-Output, Seal-Review, Schema-Version], checker: refuse unlisted target_files/paths; FILL/LINK never add/remove keys}
shared_location: section-zero/jobs/plans/job_types/assets/
---
# ASSET-PLAN — Asset plan from 100% PDF
## Start
Objective: Asset plan from 100% PDF. Instance inputs: 100% PDF context extraction. Claim first (git commit, first-commit-wins), claimed_at starts kill clock (20 min).
## Context gathering
Read instance front matter, depends_on producer outputs, unit transcript/PDF context as applicable, Hadi ARC/walkthrough for the beat, standards. Missing input: HELD held_on exact input, take other work same wake.
## Steps (timed, own work 10 min)
1. Verify inputs/source sha; invalidate dependents if sha changed. (~1 min)
2. list every asset, describe, pick method generate/Blender/motion/find/record, mint instances. (~8 min)
3. Self-check vs done-check; stage seal: validator/readback. (~1 min)
## Done-check (deterministic vs instance front matter)
asset list complete vs panels; method per asset; instances minted once. Commit touches only target_files/target_paths (may_create_paths CREATE only).
## Report + git stamp
Report lines: result, evidence, readiness_stage, durations claimed_at/done_at. Commit trailers Job-Type/Category/Film-Delta/System-Delta/Seal-*/Schema-Version. SEALED = remote readback + one-line inbox note.
## Failure
BLOCKED -> HELD with exact cause, worker takes other work. Killed at kill_at: partial never merged, exact step/cause, change something, reactivate; twice killed diagnose type vs input. REJECTED -> -R different worker.
