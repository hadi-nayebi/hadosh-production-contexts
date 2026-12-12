---
id: N-884
beat: ALL
kind: REVIEW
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

# N-884 REVIEW of N-875 CODE frontmatter backfill plan

Source read: `JOB-code-backfillplan-n875.md` (itself citing N-864
validator run and N-866 validator-spec review; those primaries were
not re-read in this ≤3min job, so counts below are N-875's, unverified
here). No git, no backfill performed.

## Claims (3)
1. Correctly gated, not executable yet: N-875 rightly refuses blind
   backfill of 630/717 failing files and makes Ravi's ruling on
   kind/status enums, SKIP/BLOCKED mapping, claims=0 semantics, id
   uniqueness/filename↔id, and owner≠reviewer a hard Gate 0, with
   derived-never-invented values (default verified:0, plan_ready:no).
   That ordering is the plan's main strength; plan_ready:no is honest.
2. Underspecified where it matters most: "auto-derivable" vs
   "body-derivable numeric" vs "manual/Ravi queue" has no decision
   rules — e.g. how claims are counted from free-text bodies, whether
   a body "verified" mention overrides frontmatter absence, or which
   filename patterns yield kind/beat. Without those rules the dry-run
   inventory (step 3) can silently become the invented-data backfill
   step 4 claims to avoid, and the manual queue could be most of 630.
3. Concurrency/rollback gaps: with ≥9 workers landing jobs, the
   inventory, id-uniqueness check, and per-batch validator pass are
   stale on arrival unless batches claim files (claim-by-commit/lock)
   and re-baseline per batch, not just once; "rollback = revert
   batch" assumes each ≤50-file batch is one isolated commit on a
   shared branch, which the plan never states. Body-hash + spot-check
   5/batch also won't catch semantic mis-derivation in the other 45.

## Verdict
Sound as a gated plan; FAIL as an execution basis until Ravi rules
Gate 0 and the derivation rules in claim 2 plus claim/rollback
mechanics in claim 3 are written down. Next job should be that
derivation-rule table (field × source × fallback-to-manual), not
validator hardening alone. verified:0 plan_ready:no, reviewer: ravi.
