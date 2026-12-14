# GATE-PUSHER-EOF-1045 producer report (row 48813, dispatcher, 2026-12-14 11:07 EST)

CLAIMS: root cause (recurrence after 46655, gitq LOG sync snap fail EOFError
09:36/09:45/09:53/10:05/10:19/10:31/10:39, queue 64->74->94): (1) branchsync
snapshot() seeded each retry with the truncated/corrupt tar bytes and
Range-resumed them against a newly generated codeload tarball -- a splice of
two representations EOFs every attempt, all retries poisoned by the seed;
(2) _download resume never validated the 206 continues the kept bytes (no
If-Range/ETag, no Content-Range start check); (3) pusher.py swallowed the
failure ('sync snap fail') and pushed anyway against stale local, pulled 0
at 10:31 -- silent stale push, Noema judged from stale counts (L-768).
Fix: branchsync snapshot() fresh download per attempt (seed discarded);
_download sends If-Range with first ETag and discards the seed + restarts
fresh on Content-Range-start/ETag mismatch; pusher.snap_pull() retries once
with 2s backoff then REFUSES the cycle (Stop: entries back in queue, loud
LOG, retry next cycle) -- never push on an unpulled tree.
Planted: test_branchsync_incompleteread.py 9 cases ALL PASS incl. new
truncated-tar-fresh-retry (retry carries no Range) and
range-start-mismatch-restart; test_pusher_snap_gate.py 3 cases ALL PASS
(good passes, truncated-then-good retries, persistent EOF refused).
Live: pusher restarted via pusher_supervise.sh stale-code (pid 58642->71700),
first new-code cycle 11:06:18 sync snap 0 pulled 0 conflicts 0 queue 0;
queue depth 94 (10:45) -> 2 (10:59) -> 0 (11:06); rows 48252/48506/48639
readable at head, remote_map blob == local blob (0bc75f4d/fef884f2/5cb6f696).
consumer-check: python3 context/pusher.py --status -> queue 1 (new work),
own_calls_last_hour 149, last batch 8d4bdc7 11:06:18 jobs 1, not paused.
Partial: no live EOF cycle yet under new code to observe the refusal in
production; planted cases + snap-ok live cycle are the proof so far.
