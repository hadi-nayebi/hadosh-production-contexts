---
id: N-373
row: DOC-FRONTMATTER-AUDIT
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-frontmatter-n373.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:26"
end: "17:29"
branch: muse/sz-jobs
---

# N-373 DOC frontmatter audit N-289..N-371 (read-only, no code run)

ARC: n/a DOC audit; no beat claim. Schema source: JOB-r021-r022-schema-claim.md (N-113)
frontmatter = id,row,beat,family,stage,status,owner,updated,attempts,report,
review{reviewer,ok,wrong,effective,sourced_items,minutes},start,end,branch.
Sample (10, spread): N-289,N-295,N-300,N-309,N-320,N-330,N-340,N-350,N-360,N-371.
Never self-review; reviewer ravi pending-review.

3 load-bearing claims, 0 duplicates:
1. **No missing r-022 keys in sample: 10/10 complete.** Every sampled file carries
   all 14 top-level keys + all 6 review subfields, status done-unreviewed,
   owner noema, reviewer ravi, effective pending-review. Dashboard key-presence
   is not the gap; do not spend a refill batch adding keys.
2. **Present-but-invalid values break script-readability (the real defect).**
   N-320: row "?", review ok/wrong "?", branch muse/sz-noema-ctx (9/10 others
   muse/sz-jobs) — row/branch joins will silently drop or misfile it.
   N-300: updated/start/end unquoted full datetimes vs quoted "HH:MM" elsewhere —
   YAML parses these as timestamps, not strings. Fix: validator must reject
   "?" placeholders and enforce quoted HH:MM + canonical branch, not just keys.
3. **Schema drift is already diverging.** N-330 adds extra plan_ready/json_writes
   keys (harmless alone, unversioned); STATS tail length differs (N-350/N-371
   append owner/status/branch/? fields absent in N-289/N-309/N-330);
   sourced_items semantics vary for SKIP (N-289/N-295/N-350 =0, N-300 =3).
   Without a pinned schema version, STATS-noema aggregation will miscount.

Gaps: sample only (10/~83), not exhaustive; no validator run (read-only task);
plan_ready=no, json_writes=0, gaps_closed=0. Decision for Ravi: pin r-022
validator (reject ?, enforce types/branch, version extras) before more DOC jobs.

STATS: `N-373,ALL,DOC,17:26,17:29,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y`
