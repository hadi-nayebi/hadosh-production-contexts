---
id: ASSET-REGISTER
title: Register asset manifest/provenance
group: assets
kind: leaf
status: draft-for-review
version: 1
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
depends_on: [asset produced]
inputs: [asset file, provenance, licence]
readiness: pickable only when depends_on inputs exist; else HELD held_on exact input
instance_fields: {lifecycle: PLANNED, held_on: null, source: null, source_sha: null, target_files: [], target_paths: [], may_create_paths: [], attempts: 0, redo_of: null, claimed_by: null, claimed_at: null, done_at: null, readiness_stage: null}
review: {different_worker: true, sample_claims: 5, pass: wrong<=1/5}
communication: {seal_inbox_note: true, email: lead-to-lead planning/decisions only}
commit_schema: {trailers: [Job-Type, Category, Film-Delta, System-Delta, Seal-Type, Seal-Output, Seal-Review, Schema-Version], checker: refuse unlisted target_files/paths; FILL/LINK never add/remove keys}
shared_location: section-zero/jobs/plans/job_types/assets/
---
# ASSET-REGISTER — Register asset manifest/provenance
## Start
Objective: Register asset manifest/provenance. Instance inputs: asset file, provenance, licence. Claim first (git commit, first-commit-wins), claimed_at starts kill clock (10 min).
## Context gathering
Read instance front matter, depends_on producer outputs, unit transcript/PDF context as applicable, Hadi ARC/walkthrough for the beat, standards. Missing input: HELD held_on exact input, take other work same wake.
## Steps (timed, own work 5 min)
1. Verify inputs/source sha; invalidate dependents if sha changed. (~1 min)
2. manifest fields anchor/scale/alpha/colour/variant/fallback/hash; library id. (~3 min)
3. Self-check vs done-check; stage seal: validator/readback. (~1 min)
## Done-check (deterministic vs instance front matter)
manifest complete; sha verified receiver-side. Commit touches only target_files/target_paths (may_create_paths CREATE only).
## Report + git stamp
Report lines: result, evidence, readiness_stage, durations claimed_at/done_at. Commit trailers Job-Type/Category/Film-Delta/System-Delta/Seal-*/Schema-Version. SEALED = remote readback + one-line inbox note.
## Failure
BLOCKED -> HELD with exact cause, worker takes other work. Killed at kill_at: partial never merged, exact step/cause, change something, reactivate; twice killed diagnose type vs input. REJECTED -> -R different worker.
