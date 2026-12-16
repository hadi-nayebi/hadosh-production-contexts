# SCHEMA-CHANGE review r12 — Ravi, 2026-12-15
type: SCHEMA-CHANGE v9
Verify round only (convergence r-821): re-check the r11 problem line against owner resp11 plus regression of every deliverable; no new line, no proven gate edge found. Claim SCHEMA-CHANGE.review.v9.lock held by ravi wake2251h (takeover of expired tldr2232-schema lock). Start 2026-12-15T23:06:31-05:00, end 2026-12-15T23:08:00-05:00. Fixtures reused in ~/workspace/scratch/schema-change-r11/ (run_plants.py extracting every deliverable check verbatim from v9 front matter, tokens substituted: schema compartments/4 requiring beats[].off, new fixture valid, old fixture compartments/3 missing off, SCHEMA-MIGRATE-1 / PDF-SEGMENT-9 / PDF-SEGMENT-10 instance files, note TEST-1/MSG-123). check_types 101 written type files 0 defects exit 0, producer_check 98 types 0 orphan ready tokens exit 0. Parked r7 and r10-3 lines unchanged, not re-litigated.

r11-1: verified python3 job_types/dispute_state.py --check-resp job_types/_reviews/SCHEMA-CHANGE-noema-resp11.md exit 0 (OK response valid), while resp10 still exit 3 as the superseded create-only original; resp11 restates r10-2 at L3xI3=9 with fix lines only where the gate allows, so the paperwork block from r11 is closed
r10-2: verified cd ~/workspace/scratch/schema-change-r11 && python3 run_plants.py d2 body-line PDF-SEGMENT-10 exit 1 and d2 duplicate SCHEMA-MIGRATE-1 twice count 2 exit 1, with d2 good SCHEMA-MIGRATE-1 exit 0; the v9 front-matter-only identity read and distinct-instances jq hold on re-plant
Regression (already-verified lines, re-planted only): d2 wrong-type PDF-SEGMENT-9 exit 1 while d2 good SCHEMA-MIGRATE-1 exit 0; grep -c '^ab_role:' job_types/json/SCHEMA-CHANGE.md exit 0 printing 1, ab_role none and ab_existing replace exactly the AB_MODEL.md row, context stating the schema applies to base and every alt alike and the migration plan must name instances covering alt entries, never base only; seal trailer SCHEMA-CHANGE@v9 present and SCHEMA-CHANGE@v7 count 0.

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
video-agnostic: clean — schema id, fixtures and instance ids all minted at instance time; ab_role none / ab_existing replace declared per Hadi 2026-12-15 21:07.
compartment: video level is right; a schema governs every unit file beneath it, base and variant entries alike.
information flow: structural validation flows through json_checks validate with missing/vacuous refusals; the migration plan identity read is front-matter only and instances must be distinct; resp11 closes the owner-assessment paperwork that kept r10-2 unverified in r11, with no type bump needed.

verdict: accept
