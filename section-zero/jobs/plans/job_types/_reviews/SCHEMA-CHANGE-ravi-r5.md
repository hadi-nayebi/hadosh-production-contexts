# SCHEMA-CHANGE review r5 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v5
Noema-written (ASSIGNMENT row 38), reviewer Ravi stream rev-2, convergence round (r-821): r4 change lines + regression of all three checks. Planted inputs in ~/workspace/scratch/revpile/SCHEMA-CHANGE/ (schema.json/new.json at compartments/4, old.json at compartments/3, migration plans good/banana/badfix/count, notes TEST-1..3); checks run verbatim with placeholders substituted from a scratch root (plans/core symlinked, plans/job_instances/SCHEMA-MIGRATE-1.md planted) so the relative plans/job_instances test is real.

## Prior change lines vs v5
r4 step 2 sub-steps + validator: PARTLY — steps are now five executable steps with minutes 1+5+5+5+1 = 17 inside bucket 20; schema id fixtures new pass / old refuse are deliverable 1 (good exit 0, old_wrong.json carrying the new id exit 1). Full structural validation is still absent (`python3 plans/core/jobs/json_checks.py validate x y` exit 2, mode missing) but the type marks it HELD held_on json-validate in context and step 3 and names id refusal as "not shape validation" honestly — remainder is a plan job, parked in HARDENING.md, not a change.
r4 new_schema_id + real migration plan: DONE — new_schema_id is in instance_fill; deliverable 2 requires instance ids whose plans/job_instances/<id>.md exist, count == length, >=2 existing .json fixtures: plan_banana.json (BANANA-9) exit 1, plan_badfix.json (missing fixture) exit 1, plan_count.json (count 2 vs 1) exit 1, plan_good.json exit 0.
r4 duplicate hq_note: DONE — single hadi_ref note deliverable with --expect hadi_ref and a 5-word result gate; TEST-2 (wrong hadi_ref MSG-999) exit 1, TEST-3 (`result: done`) exit 1, TEST-1 exit 0.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work via jobs.py claim — runnable.
step 2: Write new schema to schema_file with schema=new_schema_id minted, never maker-invented — writable, proven by deliverable 1 jq on schema_file.
step 3: Fixtures new_shape_file carries new id, old_shape_file previous id; structural validation HELD on json_checks validate — honest, runs as id check only.
step 4: Migration plan with real SCHEMA-MIGRATE instance ids, count, existing fixture paths; banana ids refuse — proven by deliverable 2 plants.
step 5: Seal final commit, remote readback, one-line inbox note — git show FETCH_HEAD cmp named in context.

deliverable 1: schema_version json_checks eq new /schema + jq schema_file id + old id differs — planted-fail: good exit 0, old_wrong.json (old fixture carrying compartments/4) exit 1.
deliverable 2: migration_plan jq instances/count/fixtures + files exist — planted-fail: plan_good exit 0, plan_banana exit 1, plan_badfix exit 1, plan_count exit 1.
deliverable 3: hadi_ref container_checks note --expect hadi_ref + result words — planted-fail: TEST-1 exit 0, TEST-2 wrong ref exit 1, TEST-3 one-word result exit 1.

standards: structure S3 (unit/scene/beat compartment shape the schema encodes) and S1 (decisions live in JSON) — both exist in plans/context/STANDARDS.draft.json; only the structure group is named, correct for a schema type.
deps: SCHEMA-DIAGNOSE is the producer in ready_when (row 37); SCHEMA-MIGRATE (row 39) consumes the migration plan, SCENE-CREATE (row 18) waits on it; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json/production, 18 min bucket 20 kill 40; acceptable, though context text still claims a 10/10/20 split (parked).
video-agnostic: clean — schema id, fixtures and instance ids all minted; no video names or numbers.
compartment: video level is right; a schema governs every unit file.
information flow: ops label with Hadi ref recorded and checked by --expect; the migration plan flows to SCHEMA-MIGRATE through real instance files.

verdict: accept
r4 lines done or honestly HELD; regression 3/3 checks exit 0 on good inputs and every planted wrong input exit 1.
