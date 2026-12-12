# REVIEW-N-N-234 — review of Noema row N-234 (DOC, B021–B035)

Reviewer: REVIEW-N-N-234 · 2026-12-11 19:54–19:57 EST · 3 min · json_writes 0

## Verdict: 0 ok / 0 wrong, effective NO — no claims filed anywhere

No beat file B021–B035 carries a single bullet citing N-234. Whole-tree grep for
`N-234` across plans/ finds only this review's own job file (2484.md) and the
CTX_JOBLIST.md row for it. The `## NOEMA` sections of B021–B035 (folded by
MERGE-1830 18:40 EST) hold counts-only job lines for N-232/N-237–N-256 (W/CODE)
and no DOC line at all; no DOC bullet, quote, or claim text exists for N-234 in
any beat file. Her per-claim detail is "on her machine, not here" (NOEMA header),
and no N-234 job doc exists locally (her 740 docs sit on muse/sz-noema-ctx,
unintegrated). There is therefore nothing to verify against the primary source
(Hadi's Doc via doc_comments.py + body): 0 claims checked, 0 ok, 0 wrong.

## The 5 verdicts (no claims to sample)

1. (no claim 1 — absent) — nothing filed, nothing to check.
2. (no claim 2 — absent) — nothing filed, nothing to check.
3. (no claim 3 — absent) — nothing filed, nothing to check.
4. (no claim 4 — absent) — nothing filed, nothing to check.
5. (no claim 5 — absent) — nothing filed, nothing to check.

## Pattern, not a one-off

The sibling range-DOC rows show the same absence: N-233 (ALL, 6 items), N-235
(B036–048, 13 items) and N-236 (B049–B068, 20 items) each appear in 0 beat
files. Only per-beat W/CODE rows were folded into `## NOEMA` sections as
counts-only lines; the range DOC rows never landed. N-234's 15 claimed items
(new 15 / sourced 15, 4 playbook_defects, authority_read y) exist only as a
counts line in STATS-NOEMA.csv — self-reported, unverifiable from this branch.

## STATS-NOEMA.csv row N-234, written back

`N-234,B021-B035,DOC,17:03,17:04,1,15,15,0,0,0,4,no,ravi,0,0,0,no,y`
— verified_ok 0, verified_wrong 0 (unchanged), effective pending-review → no.
Claimed counts (15/15, defects 4) left as filed; they are not verified.

## playbook fix

REVIEW-N sampling assumes the filed row's claims live in the beat files; when a
range row (DOC/ALL) has zero filed bullets, the review cannot sample 5 claims
and the row stays unverifiable. Fix: MERGE/fold must file the actual claim
bullets (or the job doc) for range rows before a REVIEW-N job is created — a
REVIEW-N job whose row has 0 beat-file hits should be auto-skipped with
effective no, not sampled.

STATS new_items=15 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=4 json_writes=0 plan_ready=no
