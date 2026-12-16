# SCHEMA-CHANGE review r8 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v6
Noema-written, reviewer Ravi stream tldr1942. Agree round answering owner resp7: Ravi agreed all item-3 minor lines in r-865, including r7-1/r7-2 (owner assessed 6/6) and r7-3 (owner assessed 8, named closest in r-865, still agreed — sha/diagnose bindings and the SCHEMA-MIGRATE gate mitigate). Same version v6 as r7, type unchanged; steps, standards, deps and lenses carried from r7, deliverable checks re-run verbatim this round in ~/workspace/scratch/tldr1942/schema/ (new id compartments/4, old compartments/3, one real SCHEMA-MIGRATE-1 instance file), claim lock held by this stream, not re-claimed, nothing committed by this review.
Open lines re-verified: r7-1 python3 core/jobs/json_checks.py validate x y exit 2 (no validate mode; type names the HELD honestly, script build is a plan job); r7-2 grep -n 'Estimate split to 10' job_types/json/SCHEMA-CHANGE.md exit 0 against front matter 17/20/40 (minted front matter governs the kill scan); r7-3 grep '^deliverables' job_types/json/SCHEMA-CHANGE.md | grep -c diagnos exit 1 (count 0, plan count not bound to the SCHEMA-DIAGNOSE count; needs a minter miscounting against the diagnosis in hand, SCHEMA-MIGRATE is the next gate). All three parked in _later/SCHEMA-CHANGE.md, fixes ride the next bump / validate plan job.

step 1: Claim fresh-head first-commit-wins with claimed_by/at commit before any schema work starts.
step 2: Write new schema to schema_file carrying minted new_schema_id, never a maker-invented identifier.
step 3: Fixtures prove new_shape_file carries the new id and old_shape_file the previous one, structural validation honestly HELD.
step 4: Migration plan names real SCHEMA-MIGRATE instance ids with count and existing fixture paths, banana ids refused.
step 5: Seal final commit with remote readback cmp and one-line inbox note to the lead.

deliverable 1: schema_version json_checks eq new /schema plus jq schema_file id and old id differs — planted-fail: good exit 0, old fixture carrying compartments/4 exit 1.
deliverable 2: migration_plan jq instances/count/fixtures plus instance and fixture files exist, check run verbatim from front matter — planted-fail: plan_good exit 0, plan_banana BANANA-9 exit 1 (no such instance file), plan_count count 2 vs 1 exit 1.
deliverable 3: hadi_ref container_checks note --expect hadi_ref plus five-word result grep — planted-fail: TEST-1 exit 0 note PASS, wrong ref MSG-999 exit 1.

standards: structure S3 (unit/scene/beat compartment shape the schema encodes) and S1 (decisions live in JSON) — both exist in plans/context/STANDARDS.draft.json; only the structure group is named, correct for a schema type.
deps: SCHEMA-DIAGNOSE produces the diagnosis, instance count and cost in ready_when; SCHEMA-MIGRATE consumes the migration plan naming its instance; SCENE-CREATE waits on both — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json/production, 17 min bucket 20 kill 40, step minutes sum to the estimate; stale context estimate sentence is the parked r7-2 line.
video-agnostic: clean — schema id, fixtures and instance ids all minted at instance time; no video names or numbers.
compartment: video level is right; a schema governs every unit file beneath it.
information flow: ops label with Hadi ref recorded and checked by --expect; migration plan flows to SCHEMA-MIGRATE through real instance files; the unbound diagnose count (r7-3) and missing validate mode (r7-1) are parked with their mitigations named, neither seals a false pass today.

verdict: accept
r7-1: agree
r7-2: agree
r7-3: agree
