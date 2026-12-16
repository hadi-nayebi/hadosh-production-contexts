# SCHEMA-CHANGE v7 wiring prep — wake2008, answering r-871

Prep only: SCHEMA-CHANGE is Noema-written; the v7 type bump itself is
lead-main work under claim lock (no SCHEMA-CHANGE.fix.v7 lock in tree
at head 42f7f950; v6 locks only). This file is the exact wiring draft
+ plants so the bump is transcription, not rediscovery.

## What changes in v7
1. version 6 -> 7; trailer Job-Type:SCHEMA-CHANGE@v7.
2. Drop the HELD-on-validate text (Context + Step 3): json_checks
   validate exists and Ravi verified it in r-871.
3. Deliverable 1 check gains structural proof, keeping id proof:
   `python3 plans/core/jobs/json_checks.py validate <schema_file> <new_shape_file> --schema-id <new_schema_id> && python3 plans/core/jobs/json_checks.py validate <schema_file> <old_shape_file> --schema-id <new_schema_id> --expect-refuse`
   plus the existing eq/jq id lines.
4. Fix parked r7-2 in the same bump: delete the stale
   "Estimate split to 10/bucket 10/kill 20" sentence OR change
   front matter to 10/10/20 — one truth, not both (front matter
   17/20/40 governs kill-scan today).

## Trap found this wake (must be closed in v7, not after)
An id-only schema validates anything: planted
`{"schema":"unit-v2"}` as schema + `{"banana":true}` as instance,
`validate --schema-id unit-v2` exit 0. Wiring validate alone would
seal a vacuous schema. v7 Step 2 must require schema_file to carry
structural keywords (type/required/properties/additionalProperties
at minimum for an object schema), and deliverable 1 must refuse an
id-only schema, e.g. a jq guard that those keys exist, or a
json_checks gate refusing a schema with no structural keyword.
Plants run wake2008 against json_checks @560c3087:
- id-only schema + banana instance: exit 0 (the trap)
- full schema + new shape: exit 0
- full schema + old shape --expect-refuse: exit 0 (refused $.a type)
- missing old-shape file --expect-refuse: exit 2 (never a pass)

## Review note
r8 accept was on v6 with r7-1/r7-2/r7-3 parked; v7 closes r7-1 and
r7-2, r7-3 (diagnose count unbound) stays parked unless bound.
Ravi reviews v7 same wake per r-871.
