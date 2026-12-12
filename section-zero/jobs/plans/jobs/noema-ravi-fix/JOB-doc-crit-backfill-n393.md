---
id: N-393
row: DOC-CRIT-BACKFILL
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:32 EST"
attempts: 1
report: JOB-doc-crit-backfill-n393.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:29"
end: "17:32"
branch: muse/sz-jobs
---

# N-393 DOC critique of N-386 stats-backfill plan (read-only grep/read, no code run, no CSV edited)

ARC: pipeline-integrity, no beat/ARC step; a backfill that passes its own acceptance while the ledger keeps drifting falsifies done/verified counts for every ARC-tagged row. Sources: `JOB-doc-stats-backfill-n386.md` claims 1-3, `JOB-doc-hq-reconcile-n380.md` claims 1-3, `JOB-doc-dupids-n374.md` claims 1-3, `STATS-noema.csv` header + lines 41/100/159-161 (161 lines at read).

3 load-bearing critiques, 0 duplicates:
1. **Scope is already obsolete and self-excluding — acceptance can PASS while the gap regrows.** N-386 freezes the universe at N-209..N-371, but the csv already carries scattered post-range rows (line 159 N-372, 160 N-374, 161 N-389) while N-386 itself is absent, and its in-doc STATS row uses a 19-column header against the csv's 24-column header — the plan's own author row does not conform to the ledger it repairs. With 9 workers appending every cycle, a one-off 163/163 check is stale on arrival; "pause appends or record a watermark" names no lock owner or mechanism, so the freeze is unenforceable and the sorted-block append will interleave with live appends. Fix before execution: define an open-ended rule (every completed job appends its own conforming 24-column row, or a named single-writer/watermark protocol), extend the missing-set computation to all ids up to the watermark — including N-386/N-393-class DOC rows — and make acceptance "0 missing at watermark T", re-checkable, not "163/163 in a dead range".
2. **No field-level source precedence, and count-equality acceptance does not prove row correctness.** Claim 2 makes HQ primary, frontmatter cross-check, and Ravi's authoritative STATS-NOEMA.csv (r-029, 114 rows) a final reconcile — three sources, no per-field precedence when they disagree on beat/pass/status/branch, and forcing verified_ok/wrong=0, effective=pending-review, plan_ready=no could overwrite a source value rather than preserve it. Filling unconfirmed owner/agent/status/branch/base with `?` backfills rows the dashboard still cannot count by status. Acceptance (163 present once, 0 in-range duplicates, three counts equal, spot-check >=9 rows) proves cardinality, not values: a systematic 19-to-24-column mapping error passes counts and likely passes an unspecified 9-row sample. Fix: precedence table per field, preserve source values verbatim with provenance, full field-by-field diff against HQ for all backfilled rows (reviewer != owner), and state how `?` rows are counted — or admit backfill creates presence, not truth.
3. **N-113 resolution rationale is backwards and its fallback contradicts claim 2.** N-386 keeps N-113 for the B049 W row (csv line 41, start 15:25) and renumbers the SYNC/schema doc (line 100, start 15:23) — the SYNC row is earlier, so first-come argues the opposite; "claimed in HQ n-036" is asserted without weighing the schema doc's own HQ/references. Renumbering also cannot update append-only HQ history or any Drive/GitHub inbound references (grep scope for "inbound references" is undefined), so old references will silently point at the B049 row. The composite-key `(job,beat,pass)` fallback breaks claim 2's acceptance ("0 duplicate job-column values") and every consumer keying on `job` alone, yet is presented as equivalent. Fix: Ravi rules with both docs' reference counts in hand; whichever id moves, leave an alias/history row in the csv itself (not only in docs), enumerate reference scope searched, and if composite key is chosen, rewrite acceptance and dashboard keys in the same change. Excluding N-113 from the backfill block also means the declared-done ledger still double-counts one id whole-file — say so in acceptance, don't bury it.

Gaps: critique only — N-386 plan not executed, 137-row gap and N-113 collision still open, post-371 drift unaddressed by the plan as written. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review. No edit made to `STATS-noema.csv` by this job.

STATS (in-doc only, 24-column header matching STATS-noema.csv)
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read,owner,agent,status,branch,base
N-393,ALL,DOC,17:29,17:32,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?
