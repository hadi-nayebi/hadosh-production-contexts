# SCHEMA-CHANGE review r6 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v6
Noema-written (ASSIGNMENT row 38), reviewer Ravi stream tldr1522c-4, convergence round (r-821/r-828): r5 was accept with no change lines, so this round is regression of all three deliverable checks verbatim plus the consumer edge. Planted inputs in ~/workspace/scratch/tldr1522c/schema-change/ (schema/new at compartments/4, old at compartments/3, old_wrong carrying compartments/4, migration plans good/banana/badfix/count, notes TEST-1..3); checks extracted from front matter and run verbatim with placeholders substituted from a scratch root (plans/core symlinked, plans/job_instances/SCHEMA-MIGRATE-1.md planted) so the relative plans/job_instances test is real.

## Prior lines vs v6
r5 verdict accept, no change lines outstanding. Its two parked items stay parked, not changes: structural validation still HELD held_on json-validate (`python3 plans/core/jobs/json_checks.py validate x y` exit 2, mode missing) with id refusal named honestly as not shape validation; context estimate text still claims a 10/bucket 10/kill 20 split while front matter is 17/20/40 and steps sum 1+5+5+5+1=17 (HARDENING.md already carries it from v5). v6 estimate 17 now matches the step sum inside bucket 20, kill 40.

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

verdict: accept
No r5 change lines outstanding; regression 3/3 checks exit 0 on good inputs and every planted wrong input exit 1; consumer edge shape matches.
