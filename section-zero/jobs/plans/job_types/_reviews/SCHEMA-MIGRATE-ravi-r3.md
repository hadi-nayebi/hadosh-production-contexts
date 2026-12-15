# SCHEMA-MIGRATE deep review r3 — Ravi, 2026-12-15
type: SCHEMA-MIGRATE v3 (Noema) · method: whole type + r2 read; deliverable checks run verbatim on planted before/after/diff

## r2 change lines vs v3
DONE: SCHEMA-CHANGE migration_plan ready_when, diff_report before/after shas, value_survival paths check, rollback git show cmp. Values themselves still uncompared.

step 1: Claim fresh-head first-commit-wins claimed_by/at — guarded.
step 2: dry-run copy diff receiver proof rollback migrate unit — 13 min one line vs estimate 10 bucket 10; no commands for dry-run, receiver, or migrate.
step 3: Seal, remote readback, one-line note — generic.

deliverable 1: diff_report jq before/after sha + drops/survived arrays — planted-fail: fake shas b/a with empty drops/survived exits 0; survived contents unchecked, drops format (paths) unspecified.
deliverable 2: value_survival paths(scalars) difference minus drops — planted-fail: before {a:{b:original}} after {a:{b:CHANGED}} exits 0, paths survive while values change; added paths in after also unchecked, type changes at same path unchecked.
deliverable 3: rollback git show before_sha:unit_file cmp before_file — unit_file token not in instance_fill; planted-fail: correct before blob passes while working unit stays migrated, rollback restore unproven.
deliverable 4: hq_note container note --keys result — planted-fail: result: x passes exit 0 sibling run.

standards: structure S1 schema migration, visual V1 rendered equivalence after migrate unproven; ids here not body.
deps: SCHEMA-CHANGE DONE migration_plan producer naming this instance; JSON-CHECK consumes migrated unit; rollback consumer is the unit owner.

## Four lenses
category: atomic builder json bucket 10, step 2 13 min contradiction.
video-agnostic: files/shas tokens generic.
compartment: unit correct, one unit migrated per instance.
information flow: assets+PDF->JSON wrong label for schema migration of JSON; ops or JSON->JSON flow, producers named regardless.

verdict: change
change: value_survival compares values at surviving paths (getpath equality) and refuses added paths not in an additions list — CHANGED value plant refuses; drops are path arrays with schema stated
change: unit_file in instance_fill, rollback deliverable restores into scratch and cmps, diff_report shas verified against real files (record-sha style)
change: step 2 executable sub-steps inside bucket, info_flow corrected, note words gate
