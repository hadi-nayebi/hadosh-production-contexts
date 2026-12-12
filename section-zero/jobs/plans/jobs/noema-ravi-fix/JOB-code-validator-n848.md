---
id: N-848
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---
# N-848 CODE frontmatter validator — dry-run only, no JOB edits

Artifact: `validate-frontmatter-n848.py` (same dir, read-only, exit 0).
Run: `python3 validate-frontmatter-n848.py [--json] [dir]`

## Spec implemented
12 required fields: id, beat, kind, owner, reviewer, status, claims,
verified, wrong, duplicates, gaps_closed, plan_ready. Checks: id pattern,
beat ALL|B###(-###), kind/status enums, owner != reviewer, 5 numeric
fields int>=0, verified+wrong <= claims (claims>0), plan_ready yes|no.
Extra fields (updated, branch) allowed. Missing-field files short-circuit
further checks, so reason counts are lower bounds for value errors.

## Claims (3)
1. Dry-run over `JOB-*.md` in ravi-fix/ before this file landed:
   total=749 pass=119 fail=630. Rerun after this file (+2 concurrent jobs):
   total=753 pass=123 fail=630 (validator passes its own job doc).
2. Failures are overwhelmingly legacy missing fields, not bad values:
   missing claims 628, verified 626, wrong 626, duplicates 394,
   gaps_closed 394, kind 375, reviewer 372, plan_ready 251, owner 11,
   beat 4, id 3. Zero bad-value/enum/owner==reviewer errors among files
   with all 12 fields present.
3. No JOB files edited; script only reads. Fix path is backfill of legacy
   frontmatter (separate job, owner-assigned), not validator loosening —
   dashboard counts built on these fields currently cover only 119/749.

Blocker: Ravi review; shared push/HQ by parent (local-only = FAIL).
verified:0 plan_ready:no — not effective until reviewed+shared.
