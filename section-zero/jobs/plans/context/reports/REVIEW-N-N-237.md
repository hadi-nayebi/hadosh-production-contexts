# REVIEW-N-N-237 — review of Noema row N-237 (W, B021)

Reviewer: REVIEW-N-N-237 · 2026-12-11 19:56–19:59 EST · 3 min · json_writes 0

## Verdict: 0 ok / 0 wrong, effective NO — no claims filed anywhere

The beat file's `## NOEMA` section (B021.md, folded by MERGE-1830 18:40 EST)
holds NO bullet citing N-237. It holds only a counts-only job line:

- `N-237 W 17:03–17:05 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-049)`

Whole-tree checks: no file named `*N-237*` exists locally; `hq/HQ.json`
(233 messages) contains no `N-237` or `n-049` hit; the only other `## NOEMA`
bullets on B021 (n-074 SKIP primary absent; n-081 routing defect) are not
N-237 claims. Her per-claim detail is "on her machine, not here" (NOEMA
header); her 740 job docs sit on muse/sz-noema-ctx, unintegrated into sz-jobs.
There is therefore nothing to verify against the primary source (twodrev
timeline/README/Beat-21 PDF): 0 claims checked, 0 ok, 0 wrong.

Note: the 9 PROPOSED rows in B021.md with pass CTX-W-B021 (18:29) are a
different pass (Ravi W, 18:29) — they cannot be attributed to N-237
(17:03–17:05) and were not counted as her claims.

## The 5 verdicts (no claims to sample)

1. (no claim 1 — absent) — nothing filed, nothing to check.
2. (no claim 2 — absent) — nothing filed, nothing to check.
3. (no claim 3 — absent) — nothing filed, nothing to check.
4. (no claim 4 — absent) — nothing filed, nothing to check.
5. (no claim 5 — absent) — nothing filed, nothing to check.

## STATS-NOEMA.csv row N-237, written back

`N-237,B021,W,17:03,17:05,2,3,3,0,0,0,1,no,ravi,0,0,1,no,y`
— verified_ok 0, verified_wrong 0 (unchanged), effective pending-review → no.
Claimed counts (new 3 / sourced 3, gaps_closed 1, authority_read y) left as
filed; they are not verified — the gaps_closed 1 in particular has no filed
gap-closing row to check.

## playbook fix

Same as REVIEW-N-N-234: REVIEW-N sampling assumes the filed row's claims live
in the beat files; when a W row has zero filed bullets, the review cannot
sample 5 claims and the row stays unverifiable. Fix: MERGE/fold must file the
actual claim bullets (or the job doc) before a REVIEW-N job is created — a
REVIEW-N job whose row has 0 beat-file hits should be auto-skipped with
effective no, not sampled.

STATS new_items=3 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
