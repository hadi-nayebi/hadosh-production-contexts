---
id: N-913
beat: ALL
kind: REVIEW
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

# N-913 REVIEW stale-base / inert-key apply preflight — BLOCKED

Per N-904 job 9 (`JOB-review-nextqueue-n904.md`): BLOCKED until
jobs 3 and 7 have non-BLOCKED outputs. No git. `verified:0`
pending Ravi; reviewer ≠ owner.

## Claims (3)

1. Job 3 output absent: `JOB-code-brokenrefs-rerun-n907.md`
   (N-907 CODE broken-refs re-run on synced tree) does not exist
   in S at check time, so there is no non-BLOCKED job-3 output
   to check against an integration base.
2. Job 7 output absent: `JOB-code-captions-wiring-n911.md`
   (N-911 CODE render source + style/default wiring, staged)
   does not exist in S at check time, so there is no staged
   captions wiring, base identifier, or apply-check result to
   preflight for an inert captions key.
3. Therefore apply preflight cannot run: base identifier
   checked = none, stale = unchecked, inert-key = unchecked
   (no file:line evidence available), verdict = NO-GO for Ravi
   integration. This is BLOCKED, not done; it closes no gap
   and spawns no follow-up review (N-904 claim 3).

## Blocker / next

Unblocks only when both N-907 and N-911 land in S with
non-BLOCKED status; then re-run this preflight at apply time
against the then-current base. `plan_ready:no`.
