---
id: N-422
row: DOC-REVIEW-TRIAGE
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-review-triage-n422.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-422 DOC review-queue triage — oldest 60 (>2h) grouped for Ravi batch

ARC: ALL — queue triage only; no beat/picture/voice claimed, nothing reviewed/validated here. Read-only grep/read, no code run. Scope: `JOB-*.md` in this dir with `pending-review` (282 at check), frontmatter `updated:` 2026-12-11 15:24–15:32 EST = 60 files, >2h old at 17:33 (per N-413 age audit). Max 3 claims.

## The 60, grouped by family/beat

| Family | n | Beats / ids (updated 15:24–15:32) |
|---|---|---|
| W | 19 | B005–B008 (N-109–N-112); B049–B053, B057–B058, B060–B067 (N-113–N-131 subset). 6 `done-partial-unreviewed`: B049, B058, B061, B062, B063, B066 |
| CODE | 20 | B049–B068 complete run (N-133–N-153 subset). `done-partial`: B049 (N-133), B052 (N-136, status lacks `-unreviewed`) |
| REVIEW | 17 | Singles B036, B038, B039, B041–B051 (N-154–N-170 subset; no B037/B040); ranges B049–B057 (N-142), DIRECTION B051–B109 (N-160), ALL effectiveness audit (N-171) |
| Other | 4 | OBSERVE-SYNC B004–B035 (N-105, status `?`), N-CTX-2-CRITIQUE ALL (N-107, status `?`), SYNC ALL (N-113), DOC ALL resource inventory (N-172) |

Overflow, not in the 60: 3 undated W files `JOB-ctx-w-b055-critique.md` (B055), `JOB-ctx-w-b056.md` (B056), `JOB-ctx-w-b059.md` (B059) — no `updated:`, `end: 15:27` per N-413, so effectively >2h too; they fill exactly the W gaps B054–B056/B059 (B054 still absent).

## Proposed Ravi batches (oldest-first within batch, beat-bundled)

1. **Meta first (5):** N-105, N-107, N-113-SYNC, N-171, N-172 — schema/critique/inventory rulings may retire or re-scope rows below; reviewing beat rows before these risks re-review.
2. **B049–B068 bundle (W15 + CODE20 + REVIEW B049–B051/B049–B057/DIRECTION = 40):** review per beat (W+CODE+REVIEW together), B049→B068, so duplicate/contradiction across families is caught in one pass, not three. Include undated W B055/B056/B059 in their beat slots.
3. **Early beats (W B005–B008 + REVIEW B036–B048 = 4+11=15):** no CODE counterpart in this cohort; batch after B049–B068 or in parallel if Ravi splits reviewers — never owner self-review.

## 3 load-bearing claims, 0 duplicates

1. **The >2h cohort is not random backlog: 55/60 are three family sweeps over overlapping beats** (W19 + CODE20 B049–B068 + REVIEW17 mostly B036–B051), so per-family oldest-first review would re-read B049–B051 three times; per-beat bundling (batch 2) is the only ordering that surfaces cross-family duplicates in one pass.
2. **10/60 are not clean done-unreviewed** (6 W `done-partial-unreviewed`, CODE B049/B052 `done-partial`, N-105/N-107 status `?`) — Ravi batch must disposition partial/`?` explicitly (accept-partial vs requeue), or they will age another cycle as neither reviewed nor pending work. Duplicate id `N-113` (W B049 and SYNC ALL) must be disambiguated before any STATS/dashboard counting of this cohort.
3. **True >2h queue is 63, not 60:** the 3 undated W files (B055/B056/B059) are invisible to `updated:`-ageing and fill the apparent W gaps; any Ravi batch cut at exactly 60 by date will strand them again. Age from `end:` and require `updated:` on every JOB (ruling OPEN, per N-413).

Gaps: Ravi review of all 60+3 (incl. this file) OPEN; partial/`?`/duplicate-id disposition OPEN; `end:`-ageing ruling OPEN. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-422,ALL,DOC,17:33,17:36,3,3,3,0,0,0,2,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
