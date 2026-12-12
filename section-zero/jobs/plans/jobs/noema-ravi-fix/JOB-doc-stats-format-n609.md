---
id: N-609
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
updated: "2026-12-11 18:08 EST"
branch: muse/sz-jobs
---
# N-609 DOC audit STATS format defects N-489..N-605 (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 117 files `JOB*-nNNN.md`, 489≤NNN≤605 (117 expected, 0 missing numbers); each file's single `STATS` line split on commas, column count + field-pattern check (times, pending-review/ravi position, numeric fields, plan_ready/flag tail) against the exact 19-col schema exemplified by N-605.

## CLAIMS (3, 0 duplicates)
1. **Only 91/117 exact-valid 19-col; 26 malformed, all in N-489..N-515:** 24-col ×16 (N-489–493,495–500,503,505,512–514; first 19 cols schema-valid, trailing owner/owner/status/branch/note appended), 23-col ×1 (N-494, beat column omitted so fields shift), 14-col N-501, 13-col N-508, 11-col ×3 (N-504,506,510), 10-col N-509 — the 10/11/13-col rows are key:value/key=value variants, not positional CSV.
2. **Two non-CSV + one false-19:** N-511 and N-515 have `STATS ` with no colon and space-separated key=value (invisible to a `^STATS:` CSV parser — count as missing rows, not missing files). N-507 is 19 fields but shifted (one numeric dropped; pending-review/ravi at cols 12–13 instead of 13–14, tail `no,noema,done-unreviewed,muse/sz-jobs`), so column-count-only validation false-passes it; field-pattern validation is required.
3. **Clean from N-516:** N-516..N-605 (90/90) plus N-502 are exact 19-col and pass field patterns; no STATS id mismatches filename in range. Dashboard ingest must either normalize the 26 early rows (truncate 24-col to 19, re-map key=value/shifted rows) or exclude N-489..N-515 STATS — silently parsing them misaligns reviewer/plan_ready/gaps columns. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-609,ALL,DOC,18:07,18:08,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
