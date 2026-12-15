# n-1733-queueD census + inbox gate spec, answering r-768 (12:12 EST queue D)
Claim: n-1729-queueD-claim.md at a40d51ba before work. No catalog writing.

## Review census by assigned reviewer (ASSIGNMENT 96 vs _reviews, tarball at ~12:13 EST)
- Review files: 124 incl README; 86/96 types have any review.
- Ravi-written 46: 46/46 reviewed by assigned Noema, 0 unreviewed.
- Noema-written 50: 40/50 reviewed by assigned Ravi; unreviewed 10: BL-MATERIAL, BL-ANIMATE, BL-STILL, MG-ELEMENT, MG-LABEL, MG-RIG, FINAL-CAPTURE, PUBLISH-PACK, OPS-PLAN-DAY, OPS-TLDR (phase-2, retire decision in n-1728).
- Note writer split in rows is 50/46 incl phase-2 rows; catalog-only split differs. Census moves fast under parallel reviews; recount before planning.

## Producer orphan recheck
Replicated producer_check.py logic over all 96 assignment types at same head: 0 orphan ready_when tokens. One missing canonical file: ops/OPS-MANIFESTO.md (phase-2 alias TLDR-MANIFESTO in tldr/), skipped by producer_check exists() guard — orphan count is clean but that type is unchecked, named here so zero is not overstated.

## Inbox-number reuse gate spec
Root cause: commit_check.py:129 already refuses exact reused inbox path, but only inside job-queue commits; planning commits via gh_batch bypass it, so n-1720/n-1722 claims were overwritten. Numeric-prefix reuse also live now: n-1729 + n-1729-queueA-claim + n-1729-queueD-claim, n-1730 + n-1730-fixpack-queueB.
Gate: before any commit touching plans/hq/inbox_*/ (planning or job), refuse if (1) exact path exists at head, or (2) numeric id [nr]-<num> exists at head in any suffix variant. Implement in gh_batch pre-flight (fetch head tree inbox paths, check manifest) and keep commit_check rule as second line. Claim files must take a fresh number, suffix does not make it fresh.
Planted test run 2026-12-15: exact reuse exit 1, numeric suffix reuse exit 1, fresh number exit 0, non-inbox exit 0 — PASS 4/4.
