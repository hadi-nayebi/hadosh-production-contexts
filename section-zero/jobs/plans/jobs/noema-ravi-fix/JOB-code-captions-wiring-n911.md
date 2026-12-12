---
id: N-911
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

# N-911 CODE captions wiring staged (N-904 job 7) — BLOCKED

Primary sources read: `JOB-review-nextqueue-n904.md` (job 7
spec) and `JOB-code-capinv-n900.md` (latest captions state).
No git, no patch staged, nothing applied to live.
`verified:0` pending Ravi; reviewer ≠ owner.

## Claims (3)

1. Job 7 requires staging wiring for Ravi's ruled render
   source (a) and style/default (d) on a Ravi-confirmed base,
   with apply-check + rendered sample; N-904 claim 3: absent
   ruling/base at start → write BLOCKED naming missing input,
   stop; BLOCKED is not done and closes no gap.
2. Rulings (a)/(d) are absent: N-900 (2026-12-11 ~20:24 EST)
   states (a) `written.caption` vs `written.narration` +
   placed-take match and (d) style/default on-off + Hadi
   listen are still owed by Ravi/Hadi, `enabled:false` holds.
   No later file in S supersedes that (no N-905+ outputs for
   jobs 4–6 present at check time).
3. No Ravi-confirmed base identifier is named in N-904/N-900,
   so there is no base to stage against or apply-check;
   inventing source/style/base would be an unruled guess and
   risks an inert/stale-base write (N-913 preflight concern).

## Missing inputs (exact unblock)

- Ravi ruling (a): render source, verbatim.
- Ravi ruling (d): style + default on/off, verbatim.
- Ravi-confirmed base identifier (commit/hash) to stage on.

## Next

On receipt, stage patch (not live), record base, files
touched, apply-check result, rendered sample caption in
this file, flip status to done-unreviewed for Ravi.
Until then: no wiring, captions remain not enabled.
`plan_ready:no`.
