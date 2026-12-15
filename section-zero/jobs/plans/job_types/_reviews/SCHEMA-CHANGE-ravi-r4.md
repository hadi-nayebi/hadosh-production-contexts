# SCHEMA-CHANGE deep review r4 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v4 (Noema) · method: whole type + r3 read; deliverable jq run verbatim on planted migration plan

## r3 change lines vs v4
DONE: SCHEMA-DIAGNOSE + Hadi approval ready_when, schema_version eq check, migration_plan count, hadi_ref note expect. Body steps still one compressed line; output promises old-shape refusal no deliverable runs.

step 1: Claim fresh-head first-commit-wins claimed_by/at — guarded.
step 2: change schema version bump migration plan — 18 min in one line against estimate 10 bucket 10 kill 20; no commands, no fixture runs, no instance counting method.
step 3: Seal, remote readback, one-line note — generic.

deliverable 1: schema_version json_checks eq new_shape_file /schema new_schema_id — new_schema_id token not in instance_fill; planted-fail: eq proves a label string, schema file itself never validated, new shape acceptance unproven.
deliverable 2: migration_plan jq instances/count/fixtures — planted-fail: {instances:[banana], count:1, fixtures:[123]} exits 0; instance ids, fixture paths, old-shape refusal all unchecked.
deliverable 3: hadi_ref container note expect hadi_ref — exact ref line, good; planted-fail: invented ref matching the minted token passes, provenance to Hadi message unchecked.
deliverable 4: hq_note container note --keys result — duplicate of deliverable 3 note; planted-fail: result: x passes exit 0.

standards: structure S1 schema compartment versioning; no S-id in body.
deps: SCHEMA-DIAGNOSE DONE with Hadi approval/count/cost producer; SCHEMA-MIGRATE instances consume migration_plan; every JSON type consumes new schema.

## Four lenses
category: atomic builder json bucket 10 but step 2 alone 18 min — sizing contradiction.
video-agnostic: schema ids tokens generic.
compartment: video correct for schema across units.
information flow: ops label for a JSON schema change; diagnose -> change -> migrate chain named in deps.

verdict: change
change: step 2 expanded to executable sub-steps with minutes summing inside bucket (or re-bucket honestly), schema validator run on new-shape fixture pass + old-shape fixture refuse as deliverables, output promise proven
change: new_schema_id in instance_fill; migration_plan instances are real instance ids/files and fixtures are paths that exist, banana plan plant refuses
change: drop duplicate hq_note deliverable or merge into hadi_ref note with words gate
