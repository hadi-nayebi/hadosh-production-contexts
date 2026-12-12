---
id: N-374
row: DOC-DUPIDS-N216-371
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-dupids-n374.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:26"
end: "17:29"
branch: muse/sz-jobs
---

# N-374 DOC duplicate-id audit JOB N-216..N-371 + STATS-noema.csv (read-only grep/read, no code run)

ARC: pipeline-integrity audit, no beat/ARC step; protects every ARC-tagged row from double-counting. Snapshot 17:26–17:29 EST while parallel workers were appending (STATS grew 158→159 lines during audit), so counts are as-of snapshot, not live truth.

3 load-bearing claims, 0 duplicates:
1. **No cross-file duplicate id in N-216..N-371.** 156 files carry filename suffixes n216..n371, all 156 unique; frontmatter ids across all key variants also total 156 unique. The only repeated id token is N-231, which appears twice in the *same* file (`loop-1658/JOB-ctx-w-b019-n231.md:2-3`, both `id:` and `job:`) — redundant, not a collision. Decision: no renumbering needed inside the range; do not merge/delete any of the 156 docs on duplicate grounds.
2. **10 of 156 docs hide from the canonical `^id:` grep — schema split, not missing jobs.** Key variants in range: `id:` 146 files, `job_id:` 3 (N-219, N-221, N-222), `job:`-only 7 (N-224, N-225, N-226, N-227, N-229, N-230, N-232), all in `loop-1658/`. A dashboard counting only `^id: N-` reports 146/156 and would falsely flag those 10 as missing (or invite re-issuing their ids, creating real duplicates). Decision: normalize those 10 keys to `id:` (r-022 schema) before any id-reissue; until then every audit must grep `^(id|job_id|job):`.
3. **STATS-noema.csv has zero duplicate rows in range but is mostly absent for the range; the one real duplicate id in the whole system is N-113, outside the range.** In-range STATS rows: 19 of 156 present (N-234, N-235, N-236, N-241, N-323, N-328, N-329, N-333, N-334, N-335, N-342, N-347, N-352, N-354, N-363, N-364, N-368, N-370, N-371), 0 duplicated, 137 missing — so STATS cannot currently prove done/verified counts for N-216..N-371. Whole-file: 0 exact duplicate rows; sole duplicated job-column value is `N-113` ×2 (STATS lines 41 `B049,W` and 100 `ALL,SYNC`), matching two different JOB docs sharing `id: N-113` (`JOB-ctx-w-b049.md`, `JOB-r021-r022-schema-claim.md`). Decision: Ravi to rule (a) backfill 137 STATS rows from frontmatter or declare frontmatter the source of truth, and (b) renumber one N-113; Noema does not self-fix either.

Gaps: 10 non-canonical keys, 137 missing STATS rows, N-113 collision unresolved, counts will drift as parallel appends continue. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS row appended for N-374.
