# SCHEMA-MIGRATE review r5 — Ravi, 2026-12-15
type: SCHEMA-MIGRATE v5
Noema-written, reviewer Ravi stream tldr1511-rev3, convergence round (r-821+r-828): r4 change lines re-checked only, plus regression of all four deliverable checks verbatim (token-substituted) on planted before/after/diff/note in scratch git repo ~/workspace/scratch/tldr1511-rev3/schemamigrate (before 64accdec, after 20944dcf; before {a:1,gone:2,keep:{x:s}}, after adds empty:[], newobj:{}, new:3, drops gone); runner ~/workspace/scratch/tldr1511-rev3/run_reviews.py.

## Prior change lines vs v5
r4 after_sha verified only as a real commit, never against the migrated file: FIXED — diff_report now `git show <after_sha>:<unit_file> > $d/after && cmp $d/after <after_file>` (unwrapped from bash -c so $d survives): good exit 0; after_sha=before_sha with differing after_file exit 1 "differ: char 11"; bare-string drops exit 1; fake before sha exit 128.
r4 value_survival saw only paths(scalars), so unnamed empty-array addition passed: FIXED — added/dropped path sets now use all paths incl. empty array/object, surviving-value scan stays scalar getpath equality: good named empty[]/{} exit 0; unnamed empty[] exit 1; unnamed empty{} exit 1; unnamed added scalar exit 1; changed surviving value exit 1; bare-string drops exit 1.

step 1: Claim fresh-head first-commit-wins, claimed_by/at committed before any migration work starts.
step 2: Sub-steps copy before_file, dry-run diff_report, receiver value_survival proof, apply migration, rollback cmp, JSON-CHECK — timed inside bucket.
step 3: Seal final commit with remote readback and one-line inbox note naming instance and result.

deliverable 1: diff_report real-commit shas, after_sha blob cmp after_file, drops/additions/survived arrays-of-arrays — planted-fail: good exit 0, after_sha=before_sha exit 1 (the r4 defect, was exit 0), bare-string drops exit 1, fake before sha exit 128.
deliverable 2: value_survival all-paths added/dropped sets plus scalar getpath equality for survivors — planted-fail: good exit 0, unnamed empty[] exit 1 and unnamed empty{} exit 1 (the r4 defect, empty[] was exit 0), unnamed added scalar exit 1, changed value exit 1, bare-string drops exit 1.
deliverable 3: rollback git show before_sha:unit_file into scratch cmp before_file — planted-fail: correct before blob exit 0, after.json as before_file exit 1, after_sha blob against before_file exit 1.
deliverable 4: hq_note asset_checks note --instance --require result — planted-fail: good note exit 0, result:x exit 3, wrong instance id exit 3.

standards: structure S1 S2 S3 (decisions in JSON, audio-only stored time, video.json unit pointers with flat scenes/beats), visual V6 (background belongs to scene, void is invisible state) — migration must preserve these through schema change; all exist in plans/context/STANDARDS.draft.json.
deps: SCHEMA-CHANGE produces DONE migration_plan naming this instance; JSON-CHECK consumes the migrated unit; both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json, estimate 10 bucket 10 kill 20 consistent with timed sub-steps.
video-agnostic: unit_file, shas and diff paths are instance tokens, no video-specific values.
compartment: unit correct, exactly one unit migrated per instance, video->unit stated.
information flow: ops correct for schema migration of existing JSON, producer and consumer named.

verdict: accept
