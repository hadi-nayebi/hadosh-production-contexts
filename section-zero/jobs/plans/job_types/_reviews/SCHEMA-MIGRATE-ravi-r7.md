# SCHEMA-MIGRATE review r7 — Ravi, 2026-12-15
type: SCHEMA-MIGRATE v5
Noema-written, reviewer Ravi stream tldr1942. Agree round: owner resp6 assessed r6-1 minor L2xI4=8 (crafted drop+re-add report no honest producer emits; refusing it rides next bump); Ravi agreed all minor lines in r-865. Steps, deliverables, standards and deps carried from r6 (same version v5); deliverable checks re-run verbatim from the v5 front matter in ~/workspace/scratch/tldr1942/ this round.

step 1: Claim fresh-head first-commit-wins, claimed_by/at committed before any migration work starts.
step 2: Sub-steps copy before_file, dry-run diff_report, receiver value_survival proof, apply migration, rollback cmp, JSON-CHECK — timed inside bucket.
step 3: Seal final commit with remote readback and one-line inbox note naming instance and result.

deliverable 1: diff_report real-commit shas, after_sha blob cmp after_file, drops/additions/survived arrays-of-arrays — good exit 0; planted-fail: after_sha=before_sha exit 1.
deliverable 2: value_survival all-paths added/dropped sets plus scalar getpath equality for survivors — good exit 0; planted-fail: unnamed changed value unit.dur 5->9 exit 1; minor plant: same change laundered as drop+re-add of ["unit","dur"] plus a nonexistent addition exit 0 (r6-1, parked).
deliverable 3: rollback git show before_sha:unit_file into scratch cmp before_file — good exit 0; planted-fail: after.json as before_file exit 1.
deliverable 4: hq_note asset_checks note --instance --require result — good note exit 0; planted-fail: result:x exit 3.

standards: structure S1 S2 S3 (decisions in JSON, audio-only stored time, video.json unit pointers with flat scenes/beats), visual V6 (background belongs to scene, void is invisible state) — migration must preserve these through schema change; all exist in plans/context/STANDARDS.draft.json.
deps: SCHEMA-CHANGE produces DONE migration_plan naming this instance; JSON-CHECK consumes the migrated unit; both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json, estimate 10 bucket 10 kill 20 consistent with timed sub-steps.
video-agnostic: unit_file, shas and diff paths are instance tokens, no video-specific values.
compartment: unit correct, exactly one unit migrated per instance, video->unit stated.
information flow: ops correct for schema migration of existing JSON, producer and consumer named.

verdict: accept
r6-1: agree — owner minor L2xI4=8, parked in _later/SCHEMA-MIGRATE.md; launder plant reproduced exit 0 this round, unnamed change refused exit 1; drop+re-add refusal rides next bump per resp6 (r-865 agreement)
