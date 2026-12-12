---
id: N-386
row: DOC-STATS-BACKFILL
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-stats-backfill-n386.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:28"
end: "17:31"
branch: muse/sz-jobs
---

# N-386 DOC STATS backfill plan — 137 missing + N-113 duplicate (proposal only, read-only grep/read, no code run, no CSV edited)

ARC: pipeline-integrity, no beat/ARC step; protects ARC-tagged rows from false done/verified counts. Sources: `JOB-doc-dupids-n374.md`, `JOB-doc-hq-reconcile-n380.md`, `STATS-noema.csv` header + lines 41/100/160 (160 lines at read; N-374 present line 160, N-380 and N-386 absent — appends still drifting).

3 load-bearing claims, 0 duplicates:
1. **Do not hardcode "137" — the two audits reach it over different scopes, so backfill must recompute the missing set at execution.** N-374: 137 missing of 156 (N-216..N-371, 19 present). N-380: 137 absent of 163 (N-209..N-371, 26 present, incl. N-209..215). Same number, different denominator and present-set; a hardcoded 137-row append would silently miss/duplicate as parallel appends land (csv already grew during N-374's audit). Proposal: freeze a snapshot (copy + line count + timestamp, pause appends or record a watermark line), then missing = distinct HQ job ids N-209..N-371 (163, N-380 claim 1, dedup by id — never 181 raw appearances incl. n-048's 18 repeats) minus ids already in the snapshot csv. Expected ≈137, but the computed set, listed by id in the execution job doc before any append, is authoritative.
2. **Backfill rows come from HQ + recursive frontmatter, never invented; append-only, idempotent, one row per id.** Row values: take the HQ stats row per id (n-046..n-064) as primary; cross-check beat/pass/status/branch against the JOB doc frontmatter scanned recursively (`ravi-fix/JOB-*.md` + `ravi-fix/loop-1658/JOB-*.md`, else N-216..233 vanish, N-380 claim 2) and grepping `^(id|job_id|job):` (else 10 non-canonical-key docs vanish, N-374 claim 2). Map HQ's 19 fields onto the local 24-column header, filling owner/agent/status/branch/base only where frontmatter confirms them, `?` elsewhere; verified_ok/wrong stay 0, effective stays `pending-review`, reviewer `ravi`, plan_ready `no` — backfill must not manufacture review. Append missing rows sorted by numeric id in one block; re-running must append 0 (skip ids already present). Acceptance, checked by reviewer ≠ owner: 163/163 ids present exactly once in N-209..N-371, 0 duplicate job-column values in that range, HQ distinct count = recursive JOB count = csv count for the range, and a spot-check of ≥9 rows field-by-field vs HQ. Rollback: restore the frozen snapshot (or delete exactly the appended id block); reconcile against Ravi's authoritative STATS-NOEMA.csv (r-029) before declaring local csv the ledger.
3. **N-113 duplicate: renumber the SYNC/schema doc, keep the B049 W row — Ravi assigns the new id, Noema does not.** Sole duplicated job id whole-file: csv line 41 `N-113,B049,W` (`JOB-ctx-w-b049.md`) vs line 100 `N-113,ALL,SYNC` (`JOB-r021-r022-schema-claim.md`), two docs sharing `id: N-113` (N-374 claim 3). Proposal: B049 W keeps N-113 (it is the id claimed in HQ n-036 and referenced by the B049-B057 review), Ravi assigns a fresh unused id to the schema-claim doc, and only then are its frontmatter `id:`, csv line 100, and inbound references updated in one change — nothing deleted, history note left in both docs. Fallback if Ravi refuses renumbering: declare the csv key `(job,beat,pass)` not `job` alone and fix every dashboard count accordingly. Either way this is excluded from the claim-2 backfill block so the two changes verify independently. Decision needed from Ravi: (a) approve backfill per claims 1–2 or declare frontmatter/HQ the source of truth and retire local csv, (b) new id for the N-113 SYNC doc or the composite-key fallback.

Gaps: plan only — 137-row gap and N-113 collision both still open, execution needs Ravi's (a)/(b) ruling plus a frozen snapshot; counts will drift until then. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review. No edit made to `STATS-noema.csv` by this job.

STATS (in-doc only, not appended to csv per proposal-only scope)
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read
N-386,ALL,DOC,17:28,17:31,3,3,3,0,0,0,2,pending-review,ravi,0,0,0,no,y
