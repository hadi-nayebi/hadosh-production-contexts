---
id: N-636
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
updated: "2026-12-11 18:13 EST"
branch: muse/sz-jobs
---
# N-636 DOC audit clock/CLOCK missing-rows census (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 537 `JOB*.md`; case-insensitive/lowercase/uppercase `clock` file counts; per-beat filename census B001–B110 (files named `JOB*-bNNN*`, any `clock` mention); same-line beat+clock check for zero-mention beats; `^STATS` presence; signed-row table check in the 6 filename-clock DOCs. Bounds: filename census misses range-named files, so same-line check is the cross-check; mention ≠ signed clock row.

## CLAIMS (3, 0 duplicates)
1. **Clock mentions are widespread but dedicated rows are rare:** 315/537 JOB docs mention `clock` case-insensitively (299 lowercase `clock`, 70 uppercase `CLOCK`, 10 CLOCK-only with no lowercase), 222 mention neither; only 6 are dedicated filename-clock DOCs (N-377 clocks, N-384 ruling, N-390 crit, N-399 v2, N-411 live-clock, N-414 B060-clock). A dashboard counting mentions overstates coverage ~50× vs dedicated docs.
2. **10 beats have zero clock mention in all their beat-named files:** B006, B007, B008, B010, B033, B090, B096, B098, B101 (plus B091 in beat files) — each has exactly 3 beat-named files, none mentioning clock. Cross-check: 8 of them (B006/B007/B008/B010/B033/B090/B096/B098) also have 0 same-line beat+clock hits anywhere in JOB*.md, so range docs give them no explicit clock row either; B010 is absent from every clock-mentioning file entirely. Only B091 (1 same-line hit) and B101 (5) have any explicit beat+clock line. These 8–10 are the missing-row queue, not B049–B109 ranges already inventoried by N-377/N-399.
3. **Missing rows are coverage, not STATS ingestion — and no signed row exists yet:** only 3/315 clock-mentioning docs lack a `^STATS` line (JOB-B026-031.md, JOB-INTEGRATE-ravi-zero.md, JOB-nctx2-critique-v11.md; vs 37/537 overall), so clock docs are almost fully dashboard-visible. But the 6 dedicated clock DOCs contain 0 per-beat signed table rows (`^| B…` = 0) against N-399's required one-row-per-beat sign-off form — signed clock rows = 0, all beats remain unsigned/blocked for absolute-time copying until Ravi signs. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-636,ALL,DOC,18:12,18:13,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
