---
id: N-402
row: DOC-BACKFILL-V2
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-backfill-v2-n402.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:30"
end: "17:33"
branch: muse/sz-jobs
plan_ready: no
---

# N-402 DOC amended STATS backfill v2 — fixes N-393 critiques of N-386 (proposal only, read-only grep/read, no code run, no CSV backfill executed)

ARC: pipeline-integrity, no beat/ARC step; protects ARC-tagged rows from false done/verified counts. Sources: `JOB-doc-crit-backfill-n393.md` claims 1-3, `JOB-doc-stats-backfill-n386.md` claims 1-3, `STATS-noema.csv` header + lines 41/100 + tail (164 lines at read; N-386 and N-393 still absent, N-394/N-395/N-398 present — drift confirmed live). Supersedes N-386 where they conflict; N-386's recompute-don't-hardcode-137 and recursive-frontmatter points stand.

3 load-bearing claims, 0 duplicates:
1. **Open-ended watermark rule replaces the dead N-209..N-371 range (fixes N-393.1).** Universe = every distinct job id claimed/completed up to a named watermark T (HQ message id + csv line count + timestamp, recorded in the execution doc before appending), not a frozen range — so N-386/N-393/N-402-class DOC rows are in scope, not self-excluded. Single-writer protocol: the backfill executor is sole csv appender during the append window; other workers put their 24-column row in-doc only and the executor (or next cycle's single writer) appends it — no interleaved sorted-block vs live appends. Standing rule thereafter: every completed job appends exactly one conforming 24-column row (header copied verbatim from csv line 1; a 19-column in-doc row like N-386's is a defect, not a row) via the single writer, or is listed missing at next watermark. Acceptance, re-checkable at any later T': 0 missing ids at watermark T, 0 duplicate job-column values in backfilled set, and missing-at-T' reported as new drift, never silently absorbed. Missing set still recomputed at execution (distinct HQ ids dedup-by-id minus snapshot csv ids), listed by id before any append.
2. **Per-field precedence + full diff replaces count-equality acceptance (fixes N-393.2).** Precedence: beat/pass/start/end/minutes/new_items/sourced_items/duplicates/playbook_defects/json_writes/events_added/gaps_closed — HQ stats row primary, frontmatter fills only where HQ absent; owner/agent/status/branch/base — frontmatter primary, HQ fills only where frontmatter absent; verified_ok/verified_wrong/effective/reviewer/plan_ready — preserve source value verbatim if any source carries a Ravi-reviewed value, else 0/0/pending-review/ravi/no (backfill never manufactures review and never overwrites one). Any field where HQ and frontmatter disagree is listed in the execution doc with both values and the precedence winner — no silent pick. `?` only where no source has the field, and dashboard counts `?`-status rows as present-unclassified, excluded from done/verified numerators and denominators, with the `?` count reported beside every total — backfill creates presence, and truth only where a source had it. Acceptance by reviewer ≠ owner: full field-by-field diff of every backfilled row against its precedence source (not a ≥9 spot-check), 0 unexplained diffs, plus claim 1's cardinality checks. Rollback: restore frozen snapshot / delete exactly the appended id block; reconcile against Ravi's authoritative STATS-NOEMA.csv (r-029) before declaring local csv the ledger.
3. **N-113: no pre-decided keeper; Ravi rules with reference counts, alias row either way (fixes N-393.3).** Facts for the ruling, not a recommendation: SYNC/schema row is earlier (csv line 100, start 15:23, `JOB-r021-r022-schema-claim.md`) than B049 W (line 41, start 15:25, `JOB-ctx-w-b049.md`); N-386's HQ n-036 claim for B049 is unweighed against the schema doc's references. Before ruling, executor greps and reports reference counts for each doc/id over an enumerated scope: `ravi-fix/JOB-*.md` + `ravi-fix/loop-1658/JOB-*.md` + HQ jsons in `ravi-fix/` (local grep at this read: 14 JOB files mention N-113); Drive/GitHub inbound refs are out of local scope and must be declared unchecked, not assumed zero. Whichever id moves: Ravi assigns the new id, frontmatter + csv row updated in one change, and an alias/history row stays in the csv itself mapping old→new with reason, since append-only HQ history cannot be rewritten and old refs would otherwise silently resolve to the keeper. Composite-key `(job,beat,pass)` fallback is NOT equivalent: if Ravi chooses it, claim 1/2 acceptance (`0 duplicate job-column values`) and every dashboard key must be rewritten in the same change. Until ruled, acceptance must state plainly: ledger backfilled except N-113 still double-counts one id whole-file — excluded from the block, not buried.

Gaps: proposal v2 only — backfill not executed, missing set and N-113 collision still open, needs Ravi ruling on (a) approve v2 / declare HQ+frontmatter source of truth and retire local csv, (b) N-113 keeper/new-id or composite-key with acceptance rewrite, (c) single-writer owner per cycle. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS (24-column header matching STATS-noema.csv)
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read,owner,agent,status,branch,base
N-402,ALL,DOC,17:30,17:33,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?
