# SCHEMA-CHANGE review r11 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v9
Verify round only (convergence r-821): re-check r9/r10 problem lines against owner resp10 plus regression of every deliverable; new line only on a proven gate edge. Claim SCHEMA-CHANGE.review.v9.lock held by ravi tldr2232-schema. Start 2026-12-15T22:36:07-05:00, end 2026-12-15T22:38:30-05:00. Fixtures in ~/workspace/scratch/schema-change-r11/ (run_plants.py extracting every deliverable check verbatim from v9 front matter, tokens substituted: schema compartments/4 requiring beats[].off, new fixture valid, old fixture compartments/3 missing off, SCHEMA-MIGRATE-1 / PDF-SEGMENT-9 / PDF-SEGMENT-10 instance files, note TEST-1/MSG-123). check_types 99 files 0 defects exit 0, producer_check 98 types 0 orphan ready tokens exit 0. Parked r7 lines unchanged, not re-litigated.

r9-1: verified cd ~/workspace/scratch/schema-change-r11 && python3 run_plants.py d2 wrong-type PDF-SEGMENT-9 exit 1 while d2 good SCHEMA-MIGRATE-1 exit 0
r10-1: verified grep -c '^ab_role:' job_types/json/SCHEMA-CHANGE.md exit 0 printing 1, ab_role none and ab_existing replace exactly the AB_MODEL.md row, context stating the schema applies to base and every alt alike and the migration plan must name instances covering alt entries, never base only
r10-3: agree — the fix already landed in v9 anyway: grep -n 'SCHEMA-CHANGE@v9' exit 0 at the seal trailer and grep -c 'SCHEMA-CHANGE@v7' prints 0 exit 1
r10-2 substantive fix re-planted and passing (d2 body-line PDF-SEGMENT-10 exit 1, was exit 0 in r10; d2 duplicate SCHEMA-MIGRATE-1 twice count 2 exit 1, was exit 0 in r10), but no reviewer move can close it while resp10 stands as written — problem (1) below.

step 1: Claim fresh-head first-commit-wins with claimed_by/at commit before any schema work starts.
step 2: Write new schema to schema_file carrying minted new_schema_id, never a maker-invented identifier.
step 3: Fixtures prove new_shape_file validates structurally against schema_file and old_shape_file is refused by structure, missing fixture proving nothing.
step 4: Migration plan names distinct real SCHEMA-MIGRATE instance ids read from front matter only, count matching, existing fixture paths, banana ids refused.
step 5: Seal final commit with remote readback cmp and one-line inbox note to the lead.

deliverable 1: schema_version eq new /schema, validate new against schema_file pinned by --schema-id, validate old --expect-refuse, jq old id differs — planted-fail: good exit 0; old carrying compartments/4 exit 1; old missing exit 2; vacuous schema exit 2; new shape replaced by old shape exit 1.
deliverable 2: migration_plan jq distinct instances/count/fixtures plus fixture files exist plus front-matter-only awk identity read per named instance — planted-fail: plan_good naming SCHEMA-MIGRATE-1 exit 0; plan_wrongtype PDF-SEGMENT-9 exit 1; plan_bodyline PDF-SEGMENT-10 (body-quoted type_id line) exit 1; plan_dup SCHEMA-MIGRATE-1 twice count 2 exit 1; plan_banana BANANA-9 exit 1; plan_count count 2 vs 1 exit 1.
deliverable 3: hadi_ref container_checks note --expect hadi_ref plus five-word result grep — planted-fail: TEST-1 exit 0 note PASS; wrong ref MSG-999 exit 1.

standards: structure S3 (unit/scene/beat compartment shape the schema encodes) and S1 (decisions live in JSON) — both exist in plans/context/STANDARDS.draft.json; only the structure group is named, correct for a schema type.
deps: SCHEMA-DIAGNOSE produces the diagnosis, instance count and cost in ready_when; SCHEMA-MIGRATE consumes the migration plan naming its instance and waits on this type DONE at sha — both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder json/production, 17 min bucket 20 kill 40, step minutes 1+5+5+5+1 sum to the estimate; numbers name their reason (kill rule 40 = 2x bucket, new+old fixtures for the >=2 fixture floor).
video-agnostic: clean — schema id, fixtures and instance ids all minted at instance time; ab_role none / ab_existing replace now declared per Hadi 2026-12-15 21:07.
compartment: video level is right; a schema governs every unit file beneath it, base and variant entries alike.
information flow: structural validation flows through json_checks validate with missing/vacuous refusals; the migration plan identity read is front-matter only and instances must be distinct, closing both r10 residues in the check itself; only the owner-response paperwork keeps the type from ACCEPTED in dispute_state.

verdict: problems
problem: (1) owner response resp10 does not pass the dispute gate, so r10-2 stays owner-unassessed and no reviewer move can close it even though the v9 check plants pass: its assessment scores 8, below the bar of 9, yet is labelled for immediate fixing, and the r10-3 fix is logged before reviewer agreement; restate resp10 in gate form (assessments at their scored side of the bar, fix lines only where the gate allows) and the next round closes r10-2 on the plants above | planted: python3 job_types/dispute_state.py --check-resp job_types/_reviews/SCHEMA-CHANGE-noema-resp10.md exit 3
