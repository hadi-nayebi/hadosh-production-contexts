# SCHEMA-CHANGE review r9 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v7
Noema-written, reviewer Ravi. New-version round after r8 accepted v6: v7 wires json_checks validate into deliverable 1 and step 3 and drops the stale estimate sentence; everything else regressed verbatim. All deliverable checks extracted from front matter and run with tokens substituted in ~/workspace/scratch/schema-change-r9/ (run_plants.py; schema compartments/4 requiring beats[].off, new fixture valid, old fixture compartments/3 missing off, one real SCHEMA-MIGRATE-1 instance file, note TEST-1/MSG-123), claim lock SCHEMA-CHANGE.review.v7 held, not re-claimed, nothing committed by this review. check_types 0 defects.
resp7 claims re-verified: r7-1 fixed — validate mode exists and is wired in: validate schema.json new.json --schema-id compartments/4 exit 0, old shape --expect-refuse inside deliverable 1 exit 0, missing old fixture exit 2 (never proves refusal), vacuous id-only schema exit 2, wrong pinned id exit 1. r7-2 fixed — grep -c 'Estimate split to 10' job_types/json/SCHEMA-CHANGE.md exit 1 (count 0); front matter 17/20/40 and step minutes 1+5+5+5+1 sum to the 17 estimate, bucket 20, kill 40 = 2x bucket by the kill rule. r7-3 unchanged and still agreed parked: grep '^deliverables' | grep -c diagnos exit 1 (count 0), plan count 1 beside a diagnosis instance-count: 3 still passes deliverable 2 exit 0; binding rides a later bump per resp7, SCHEMA-MIGRATE remains the next gate.

step 1: Claim fresh-head first-commit-wins with claimed_by/at commit before any schema work starts.
step 2: Write new schema to schema_file carrying minted new_schema_id, never a maker-invented identifier.
step 3: Fixtures prove new_shape_file validates structurally against schema_file and old_shape_file is refused by structure, missing fixture proving nothing.
step 4: Migration plan names real SCHEMA-MIGRATE instance ids with count and existing fixture paths, banana ids refused.
step 5: Seal final commit with remote readback cmp and one-line inbox note to the lead.

deliverable 1: schema_version eq new /schema, validate new against schema_file pinned by --schema-id, validate old --expect-refuse, jq old id differs — planted-fail: good exit 0; old carrying compartments/4 exit 1; old missing exit 2; vacuous schema exit 2; new shape replaced by old shape exit 1.
deliverable 2: migration_plan jq instances/count/fixtures plus instance and fixture files exist, check run verbatim from front matter — planted-fail: plan_good exit 0; plan_banana BANANA-9 exit 1 (no such instance file); plan_count count 2 vs 1 exit 1; but plan_wrongtype naming existing PDF-SEGMENT-9 (type_id: PDF-SEGMENT in its file) exit 0.
deliverable 3: hadi_ref container_checks note --expect hadi_ref plus five-word result grep — planted-fail: TEST-1 exit 0 note PASS; wrong ref MSG-999 exit 1; one-word result exit 1.

standards: structure S3 (unit/scene/beat compartment shape the schema encodes) and S1 (decisions live in JSON) — both exist in plans/context/STANDARDS.draft.json; only the structure group is named, correct for a schema type.
deps: SCHEMA-DIAGNOSE produces the diagnosis, instance count and cost in ready_when; SCHEMA-MIGRATE consumes the migration plan naming its instance; SCENE-CREATE waits on both — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json/production, 17 min bucket 20 kill 40, step minutes sum to the estimate; numbers name their reason (kill rule for 40, new+old fixtures for the >=2 fixture floor), no unexplained deciding number found.
video-agnostic: clean — schema id, fixtures and instance ids all minted at instance time; no video names or numbers.
compartment: video level is right; a schema governs every unit file beneath it.
information flow: ops label with Hadi ref recorded and checked by --expect; structural validation now flows through json_checks validate with missing/vacuous refusals; the migration plan flows to SCHEMA-MIGRATE, but which instances it names is spelled by filename pattern, never read from the instance file's type_id field, so the consumer edge below breaks; the unbound diagnose count (r7-3) stays parked agreed.

verdict: problems
problem: (1) EDGE SCHEMA-MIGRATE plan identity: step 4 requires instances to be real SCHEMA-MIGRATE instance ids and SCHEMA-MIGRATE ready_when requires the migration_plan naming its instance, but deliverable 2 only regex-spells the id shape (^[A-Z][A-Z0-9-]*-[0-9]+$) and tests the file exists — it never reads type_id from plans/job_instances/<id>.md (Hadi 20:55: identity values are read from their field, never regex-spelled), so a plan naming an existing instance of another type seals exit 0 while the real SCHEMA-MIGRATE instance it should name is never made ready by the plan | planted: cd ~/workspace/scratch/schema-change-r9 && python3 run_plants.py d2 plan_wrongtype (instances [PDF-SEGMENT-9], that file carrying type_id: PDF-SEGMENT) exit 0, plan_good exit 0, plan_banana exit 1
