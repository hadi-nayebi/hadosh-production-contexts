---
id: N-630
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
updated: "2026-12-11 18:11 EST"
branch: muse/sz-jobs
---
# N-630 DOC audit — dashboard normalization requirements summary (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: grep only over prior JOB docs (JOB-dashboard-stats.md, JOB-dashboard-n186.md, JOB-doc-dashboard-n372.md, JOB-doc-stats-format-n609.md, JOB-doc-frontmatter2-n618.md). ARC: ALL (dashboard integrity, no beat claim). Reviewer ravi, pending-review; never self-review; plan_ready no.

## CLAIMS (3, 0 duplicates)
1. **Canonicalize names before counting.** STATS is exact 19-col: `job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read` (JOB-dashboard-stats.md). Frontmatter must alias `id->job, owner->agent, family->pass`, parse nested+inline review (`reviewer/effective/sourced_items/minutes/ok->verified_ok/wrong->verified_wrong`), and count `status: running|claimed` as running_now with ids; job docs are created `status:running` at dispatch and closed `done-unreviewed` (JOB-dashboard-n186.md). Without aliasing, equivalent jobs split/drop by vocabulary.
2. **Validate by field pattern, normalize-or-exclude legacy rows — never silently parse.** N-609: only 91/117 STATS rows (N-489..N-605) exact-valid; 26 malformed in N-489..N-515 (24-col ×16 truncate-to-19 candidates, shifted 23-col, 10–14-col key:value/key=value to re-map, N-511/N-515 space-separated with no `STATS:` colon = missing to a CSV parser). N-507 proves column-count-only checks false-pass a shifted 19-col row; ingest must check times, `pending-review/ravi` at cols 13–14, numeric fields, and `plan_ready`/flag tail, or exclude N-489..N-515 STATS.
3. **Missing ≠ 0/no, and reconcile denominators explicitly.** N-618: only 119/519 files fully schema-complete; a full-schema dashboard drops/misreads 400/519 (77.1%), and absent effectiveness fields must not be read as 0/no. N-372: 3 ctx files missing `family:`/`owner:` are silently dropped by frontmatter grouping, ctx files (195) exceeded all STATS rows (157) with no filename join key, so neither source alone is a trustworthy denominator — fix is append STATS rows as jobs land + backfill missing frontmatter, and never quote raw counts as "jobs done" while most are `done-unreviewed`/`pending-review` (plan_ready remains no).

STATS: `N-630,ALL,DOC,18:10,18:11,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
