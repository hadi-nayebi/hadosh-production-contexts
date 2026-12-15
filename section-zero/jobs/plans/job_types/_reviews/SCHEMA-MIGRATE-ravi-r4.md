# SCHEMA-MIGRATE deep review r4 — Ravi, 2026-12-15
type: SCHEMA-MIGRATE v4 (Noema) · method: r-821 convergence — r3 change lines re-checked only, plus regression of every deliverable check verbatim on planted before/after/diff/note in scratch git repo (before b9d921f7, after 26e8a440)

## r3 change lines vs v4
1. value_survival getpath equality + additions + drops path-array schema — mostly fixed: changed value unnamed exit 1, unnamed added scalar path exit 1, bare-string drops exit 1 (deliverables 1 and 2), good named drop+add exit 0. Not fixed for non-scalar paths: unnamed empty-array addition `empty:[]` exits 0, against body "every added after path is named in additions".
2. unit_file in instance_fill, rollback scratch-restore cmp, diff shas verified against real files — unit_file now in instance_fill, rollback cmp good exit 0 / wrong file exit 1, fake sha exit 128. Not fixed for after_sha: it is verified only as a real commit, never against the migrated file — diff_report with after_sha = before_sha (whose unit blob differs from after_file) exits 0.
3. step 2 executable sub-steps inside bucket, info_flow corrected, note words gate — fixed: sub-steps (a)–(f) timed 1+2+1+2+1+1 inside step 2 (~8 min), total with steps 1+3 = 10 = estimate/bucket 10, kill 20; info_flow ops; note `result: x` refused exit 3.

step 1: Claim fresh-head first-commit-wins, claimed_by/at committed before any migration work starts
step 2: Sub-steps copy before_file, dry-run diff_report, receiver value_survival proof, apply migration, rollback cmp, JSON-CHECK — timed inside bucket
step 3: Seal final commit with remote readback and one-line inbox note naming instance and result

deliverable 1: diff_report real-commit shas plus drops/additions/survived arrays-of-arrays; planted-fail: good exit 0, fake before sha exit 128, bare-string drops exit 1, but after_sha set equal to before_sha while after_file differs from that commit's unit blob exits 0 — after sha unbound to migrated content
deliverable 2: value_survival getpath equality, named drops/additions only; planted-fail: good exit 0, CHANGED value at surviving path exit 1, unnamed added scalar exit 1, bare-string drops exit 1, but unnamed added empty array `empty:[]` exits 0 because paths(scalars) never sees it
deliverable 3: rollback git show before_sha:unit_file into scratch cmp before_file; planted-fail: correct before blob exit 0, after.json as before_file exit 1, after_sha blob against before_file exit 1
deliverable 4: hq_note asset_checks note --instance --require result; planted-fail: good note exit 0, `result: x` exit 3, wrong instance id exit 3, missing result exit 3

standards: structure S1 S2 S3 (decisions in JSON, audio-only stored time, video.json unit pointers with flat scenes/beats), visual V6 (background belongs to scene, void is invisible state) — migration must preserve these through schema change
deps: SCHEMA-CHANGE produces DONE migration_plan naming this instance; JSON-CHECK consumes the migrated unit

## Four lenses
category: atomic builder json, estimate 10 bucket 10 kill 20 now consistent with timed sub-steps
video-agnostic: unit_file, shas and diff paths are instance tokens, no video-specific values
compartment: unit correct, exactly one unit migrated per instance, video->unit stated
information flow: ops correct for schema migration of existing JSON, producer and consumer named

verdict: change
change: bind after_sha to migrated content like before_sha is bound by rollback — e.g. git show <after_sha>:<unit_file> cmp <after_file> in diff_report or rollback check; planted after_sha=before_sha with differing after_file must refuse (currently exit 0)
change: value_survival refuses unnamed added/dropped non-scalar paths (empty object/array), not only paths(scalars), per body "every added after path is named in additions"; planted unnamed `empty:[]` addition must refuse (currently exit 0)
