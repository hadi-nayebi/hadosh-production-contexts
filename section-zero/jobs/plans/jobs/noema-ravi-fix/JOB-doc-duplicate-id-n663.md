---
id: N-663
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-663 DOC audit: duplicate-id census

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: cross-cutting job-identity/dashboard integrity. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Exactly one duplicate id in 564 files.** 561 files carry a first `id:` line, 560 unique values, 1 duplicate group: `N-113` ×2 — `JOB-ctx-w-b049.md` and `JOB-r021-r022-schema-claim.md`. No file carries more than one `id:` line, and `N-663` was unused before this file, so the collision is isolated, not systemic — but any dashboard keyed on `id` silently merges or drops one of the two N-113 jobs.
2. **Three files are invisible to an `id:`-keyed census.** `JOB-ctx-w-b055-critique.md` (`job: N-119`), `JOB-ctx-w-b056.md` (`job: N-120`), `JOB-ctx-w-b059.md` (`job: N-123`) use the legacy `job:` key instead of `id:`; those three values are unique and collide with nothing. Unified count: 564 files = 563 distinct identifiers + 1 duplicate. An id-only dashboard undercounts by 3 and double-counts N-113.
3. **Fix is a gate, not a renumber by fiat.** Ravi decides which N-113 keeps the id (renumbering either unilaterally breaks existing HQ/stats references); the three `job:` files migrate to `id:`; thereafter the validator/dashboard build must hard-fail on duplicate or missing `id:` (seeded-defect row T6 in N-657) rather than silently merging. Until that gate is seen to fail on a seeded duplicate, plan_ready=no.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-663,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
