---
id: N-673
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
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-673 DOC audit: N-113 duplicate-id packet (updated counts)

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: cross-cutting job-identity/dashboard integrity. Never self-review; reviewer ravi pending-review. Prior packets N-374/N-386/N-393/N-402/N-663 established the collision; below is only the refreshed evidence + ruling checklist, 0 duplicate claims.

## CLAIMS (3, 0 duplicates)
1. **Collision unchanged at 18:17 EST, identities separable only by file/beat/family.** 573 `JOB*.md`; 570 `id:` lines, 569 unique, sole duplicate `N-113` ×2: `JOB-ctx-w-b049.md` (beat B049, family W, done-partial-unreviewed, 15:25–15:27) vs `JOB-r021-r022-schema-claim.md` (beat ALL, family SYNC, done-unreviewed, 15:23–15:25, earlier). `STATS-noema.csv` mirrors it: line 41 `N-113,B049,W` and line 100 `N-113,ALL,SYNC`. Bare `N-113` therefore names neither job; any citation/dashboard key must carry file or beat+family until ruled.
2. **Reference counts do not break the tie (refreshed).** `N-113` now appears in 23 JOB files / 39 lines (N-402 counted 14 files earlier — inbound ambiguity is growing, not shrinking). Filename references are tied 7 files each for `JOB-ctx-w-b049.md` and `JOB-r021-r022-schema-claim.md`, so neither keeper choice is cheaper by local inbound count; first-come favours SYNC (15:23), HQ n-036 claim was asserted for B049 W (N-386, unweighed). Drive/GitHub/HQ inbound refs are out of this local grep scope — unchecked, not zero.
3. **Ruling packet for Ravi (one decision, then one atomic change).** Ravi picks: (a) SYNC keeps N-113 (first-come), B049 W renumbered; (b) B049 W keeps N-113 (HQ claim), SYNC renumbered; or (c) composite key `(job,beat,pass)` with acceptance + dashboard keys rewritten same change. Whichever: Ravi assigns the new id (Noema does not self-assign), frontmatter `id:` + the matching STATS row + an alias/history row in the csv (old→new, reason) change together, append-only HQ history untouched, and a duplicate/missing-`id:` hard-fail gate (N-663 claim 3) lands so this cannot recur. Until ruled, counts must state N-113 double-counts one id.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-673,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
