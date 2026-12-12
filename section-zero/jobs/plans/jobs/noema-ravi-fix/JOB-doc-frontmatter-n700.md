---
id: N-700
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-700 DOC — JOB frontmatter missing-required-field census

Pending: read-only grep of frontmatter in `JOB*.md` (this directory); never run project code.
Observe: 600 files, 0 without frontmatter. Required set = id, beat, kind, owner, reviewer, status, plan_ready, gaps_closed, duplicates, json_writes. Present = non-empty and not `?` (reviewer counts top-level or nested `review.reviewer`). Method: regex over the leading `---…---` block only; no project code run.
Plan/Execute: census below. Verify: counts cross-check top-level key frequencies (e.g. status 600 keys/2 placeholders, id 597 keys, beat 596 keys/19 placeholders). Condense: dashboard cannot trust older-schema files for kind/gaps/duplicates; backfill or treat absent as unknown, never 0.
Reviewer is ravi; never self-review — status stays done-unreviewed, plan_ready no.

## Census (n=600)
| field | present | missing/`?` |
|---|---|---|
| id | 597 | 3 |
| beat | 577 | 23 |
| kind | 225 | 375 |
| owner | 589 | 11 |
| reviewer | 339 | 261 |
| status | 598 | 2 |
| plan_ready | 349 | 251 |
| gaps_closed | 206 | 394 |
| duplicates | 206 | 394 |
| json_writes | 278 | 322 |

Complete on all 10 required fields: 202/600. Nested `review.reviewer`: 111 files; top-level reviewer: 228.

## Claims (max 3)
1. Only 202/600 (33.7%) JOB docs carry all 10 required fields non-empty; gaps_closed and duplicates are the scarcest (206 present, 394 missing each), followed by kind (225/375 missing).
2. Core identity is near-complete — id 597, status 598, owner 589, beat 577 present — so missingness is schema-era (older family/stage/review-block files), not wholesale absence; 0/600 lack frontmatter.
3. Reviewer/plan_ready gaps (261 and 251 missing) block any honest verified/plan-ready dashboard rollup from frontmatter alone; absent must render unknown, not pass/0.
