---
id: N-910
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

# N-910 CODE captions split_rule — BLOCKED until ruling (b)

Primary sources read: `JOB-review-nextqueue-n904.md` (N-904 job 6)
and its named primary source `JOB-review-captions2-n882.md`.
No git. `verified:0` pending Ravi; reviewer ≠ owner.

## Claims (3)

1. N-904 job 6 specifies: implement Ravi's ruled `split_rule`
   (b) only, run it on a fixed fixture set covering
   short/long/multi-line captions, and report patch location,
   fixture inputs, actual splits, and pass/fail per fixture —
   BLOCKED until ruling (b) lands; no invented rule.
2. N-882 records ruling (b) as still awaiting Ravi: G3 awaits
   "`split_rule` (b) beat-level vs per-clip" (plus ear/ASR for
   B001-B010, B032-B035, B027/B030; B032=5, B033=4 clips).
   No ruled beat-level vs per-clip choice is present in that
   primary source, and no N-910/split-rule output pre-exists
   in S.
3. Therefore no rule was invented, no implementation was
   written, and no fixture test was run. Doing so would
   pre-empt Ravi's ruling and could bake in the wrong
   granularity (beat-level vs per-clip).

## Blocker / next

BLOCKED on Ravi ruling (b): beat-level vs per-clip
`split_rule`, with the exact rule text. On ruling, rerun this
job as implementation + fixture test (short/long/multi-line)
per N-904 job 6. BLOCKED is not done, closes no gap, and
spawns no follow-up review. `plan_ready:no`.
