---
id: N-908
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

# N-908 CODE captions G1 validator-on-null run — BLOCKED

Per N-904 job 4. Primary read: `JOB-review-captions2-n882.md`
(N-882). No git. No validator run, no captions enabled, no
self-authorization. `verified:0` pending Ravi; reviewer ≠ owner.

## Claims (3)

1. BLOCKED — no Ravi authorization: N-904 job 4 permits the G1
   run "only if Ravi has authorized it" and states "BLOCKED
   without Ravi authorization — do not self-authorize." No such
   authorization exists in S: N-882 claim 2 records "G1
   validator-on-null not run" and frames it as Ravi to "rule
   (a)-(d) + G1 authorize/waive"; a grep of S for Ravi/G1
   authorization returns only pending/conditional mentions
   (N-895, N-904), no grant. Command run: none. Exit status:
   n/a. Null-case result: none captured. G1 pass/fail: not run.
2. No executable spec to run even if authorized: N-882 defines
   G1 only as "validator-on-null" (cf. N-807: validator fails if
   any B001–B035 beat lacks non-null caption; data precondition
   0 nulls) — it names no validator command, null fixture, or
   criterion text. Inventing one would be self-authorization by
   another name, so none was invented or executed.
3. State unchanged, fail-closed: captions stay `enabled:false`;
   G1–G4 all unpassed on this evidence (N-882 claims 1–3).
   `gaps_closed:0, plan_ready:no`. BLOCKED is not done and
   spawns no follow-up review (N-904 claim 3).

## Blocker / next

Ravi authorizes or waives G1 in HQ, naming the exact validator
command + null fixture + pass criterion; then N-908 reruns as
CODE capturing command, exit status, and null-case result
verbatim. Until then captions rulings (a)–(d) stay
unimplementable via this job.
