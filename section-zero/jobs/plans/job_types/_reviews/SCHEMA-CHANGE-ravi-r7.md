# SCHEMA-CHANGE review r7 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v6
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v6 file this round; steps, deliverable regression and lenses below are carried from r6 (same version v6, type unchanged since).

step 1: Claim fresh-head first-commit-wins with claimed_by/at commit before any schema work starts.
step 2: Write new schema to schema_file carrying minted new_schema_id, never a maker-invented identifier.
step 3: Fixtures prove new_shape_file carries the new id and old_shape_file the previous one, structural validation honestly HELD.
step 4: Migration plan names real SCHEMA-MIGRATE instance ids with count and existing fixture paths, banana ids refused.
step 5: Seal final commit with remote readback cmp and one-line inbox note to the lead.

deliverable 1: schema_version json_checks eq new /schema plus jq schema_file id and old id differs — planted-fail: good exit 0, old_wrong.json old fixture carrying compartments/4 exit 1.
deliverable 2: migration_plan jq instances/count/fixtures plus instance and fixture files exist — planted-fail: plan_good exit 0, plan_banana BANANA-9 exit 1, plan_badfix missing fixture exit 1, plan_count count 2 vs 1 exit 1.
deliverable 3: hadi_ref container_checks note --expect hadi_ref plus five-word result grep — planted-fail: TEST-1 exit 0, TEST-2 wrong ref MSG-999 exit 1, TEST-3 one-word result exit 1.

standards: structure S3 (unit/scene/beat compartment shape the schema encodes) and S1 (decisions live in JSON) — both exist in plans/context/STANDARDS.draft.json; only the structure group is named, correct for a schema type.
deps: SCHEMA-DIAGNOSE produces the diagnosis, instance count and cost in ready_when; SCHEMA-MIGRATE consumes the migration plan naming its instance; SCENE-CREATE waits on both — all exist in ASSIGNMENT.md rows 37/39/18.

## Broken-edge check
Consumer edge proven by command: plan_good instances = [SCHEMA-MIGRATE-1] with that instance file present, and SCHEMA-MIGRATE ready_when requires a SCHEMA-CHANGE DONE whose migration_plan names this instance — producer output shape matches what the consumer waits for. Observation for the SCHEMA-MIGRATE review, not a defect of this type: SCHEMA-MIGRATE instance_fill carries no migration_plan token, so its naming gate is mint-time prose, not a check; fixing that belongs to that type.

## Four lenses
category: atomic builder json/production, 17 min bucket 20 kill 40, step minutes sum to the estimate; stale context estimate sentence parked in HARDENING.
video-agnostic: clean — schema id, fixtures and instance ids all minted at instance time; no video names or numbers.
compartment: video level is right; a schema governs every unit file beneath it.
information flow: ops label with Hadi ref recorded and checked by --expect; migration plan flows to SCHEMA-MIGRATE through real instance files.

verdict: problems
problem: (1) json_checks.py has no validate mode, so the structural-validation step named in the type cannot run and stays HELD | planted: python3 core/jobs/json_checks.py validate x y exit 2
problem: (2) body context still says the estimate splits to 10/10/20 while front matter says estimated 17 / bucket 20 / kill 40; a worker reading the body self-times against the wrong numbers | planted: grep -n 'Estimate split to 10' job_types/json/SCHEMA-CHANGE.md exit 0
problem: (3) the migration plan's instance count is not bound to the SCHEMA-DIAGNOSE count: deliverable 2 never reads the diagnose output, so a plan with 1 instance passes beside a diagnosis of 3 affected units | planted: grep '^deliverables' job_types/json/SCHEMA-CHANGE.md | grep -c diagnos exit 1
