---
id: N-907
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: BLOCKED
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-907 CODE broken-refs rerun (per N-904 job 3) — BLOCKED

Read `JOB-review-nextqueue-n904.md` job 3 and its primary source
`JOB-review-brokenrefs2-n886.md`. No git. No check run.

## Claims (3)

1. Job 2 output absent: `JOB-sync-brokenrefs-trees-n906.md`
   does not exist in S at check time (ls: No such file).
   N-904 job 3 states verbatim: "BLOCKED if job 2 is BLOCKED"
   and claim 3: if synced tree absent, write exact output with
   `status: BLOCKED` naming missing input and stop. BLOCKED
   is not done, closes no gap, spawns no follow-up review.
2. No synced tree to rerun against: without N-906 there is no
   reconciled dominant-tree + 98-ref-tail state, no before/after
   counts, and no tree Ravi can trust. Therefore command run:
   none; total refs checked: 0; broken count: not measured
   (not zero). Running the check on the unsynced tree, or
   substituting the narrower N-897 JOB-*.md scan, would violate
   N-904 job 3 ("run unchanged against the tree synced in job 2;
   no new sampling, no rule changes").
3. N-886 stop condition still holds: dominant
   `assets/opening/assets` 896 + `assets/opening/ceramic-direction`
   696 + 98-ref tail = 1,704-entry scope; stop until Ravi syncs
   dominant trees + 98 tail (incl. placeholder-Ravi voice audit
   first, job 1) and reviews the chain. verified:0 pending
   Ravi (reviewer ≠ owner).

## Blocker / next

Missing input: N-906 `JOB-sync-brokenrefs-trees-n906.md`
non-BLOCKED, i.e. Ravi-synced dominant trees + 98-ref tail.
Then rerun existing broken-refs check unchanged and list every
broken ref with beat and target. Until then: BLOCKED,
gaps_closed:0, plan_ready:no.
