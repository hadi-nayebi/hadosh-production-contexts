---
id: N-495
kind: DOC
family: DOC
stage: observe
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
updated: "2026-12-11 17:46 EST"
---

# N-495 DOC audit — CODE coverage completeness B001–B111 (read-only grep, no code run)

Scope: `JOB-ctx-code-*.md` in ravi-fix only, beat taken from filename + frontmatter `beat:` (all 131 files carry one). Never self-reviewed; reviewer ravi, pending-review.

## Claims (max 3)

1. **Coverage complete by beat, missing = none.** 131 files cover 111 distinct beats = B001–B111 exactly; missing list empty, no beats outside B001–B111. Canonical recent set: B001–B048 = N-440..N-487, B049–B068 = N-309..N-328, B069–B111 = N-329..N-371. So no further CODE observe spawns are needed for coverage; re-spawning any B001–B111 CODE row is duplication unless Ravi redirects (e.g. ARC-END re-tagging B080–B109 per r-030, which is a different job).
2. **Duplicate beat files: exactly B049–B068 (20 beats, 40 files).** Each has an older unsuffixed file (N-133..N-153, N-142 absent in this set; B049 done-partial-unreviewed, B052 done-partial, rest done-unreviewed) plus the newer `-n309..-n328` file (done-unreviewed). Dashboard/STATS counting files instead of distinct beats overcounts CODE by 20. Ravi to rule which set is authoritative / superseded; do not delete either (append-only, reviewer decision).
3. **Complete ≠ effective.** All 131 files carry a STATS line; statuses: 129 done-unreviewed, 1 done-partial, 1 done-partial-unreviewed; explicit `plan_ready: no` in frontmatter/body throughout, verified_ok still 0 pending Ravi. Coverage also includes phantom/nonexistent IDs B069/B070/B110/B111, whose files document absence — they are not film beats. Judge by Ravi review throughput and plan_ready, not this 111/111.

gaps_closed: 0. duplicates: 0 (this audit; the 20 duplicate beat pairs above are the finding). plan_ready: no.

STATS: `N-495,DOC-CODE-COVERAGE,DOC,17:46,17:47,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,ravi-fix JOB-ctx-code-*.md grep`
