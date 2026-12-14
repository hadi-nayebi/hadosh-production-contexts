# GATE-CLAIMREVIEW-EMPTY-0043 — claim-review empty against non-empty backlog is now loud

Root cause (dispatcher LOG 00:35/00:37/00:39, backlog 36, review slots 0/4
under SURGE alloc 3/4): every unclaimed done-unreviewed row was
dispatcher-produced (lane=dispatcher or claimed_by=dispatcher), so the
producer-never-reviews-own-lane rule in `claim_review()` skipped them all —
and the CLI printed `# claimed 0` and exited 0. The dispatcher read that as
idle capacity and filled its review slots with overflow production, three
cycles running. The skip rule itself is correct (independent review); the
silence was the defect.

Fix in `plans/context/lane_queue.py`:
- `claim_review_detailed(who, n, now, dry_run)` returns
  `(got, skipped[(label, reason)], backlog_total)`; every done-unreviewed row
  not handed out on a short/empty claim gets a named reason: no target_file,
  live review claim (who/at/ttl), producer-lane (lane/owner/claimed_by), or
  learning own-id. `claim_review()` is now a thin wrapper (callers unchanged).
- CLI `claim-review <who> [--n K] [--dry-run]`: prints claimed paths, backlog
  total, and one `# skipped <row> <id>: <reason>` line per skipped row to
  stderr whenever fewer than K were claimed. **0 claimed against backlog > 0
  exits 3** with `# CLAIMREVIEW-EMPTY: ... route these rows to another lane,
  do not fill review slots with production`. Backlog truly 0 still exits 0.
- `--dry-run` probes eligibility without stamping review claims (used below so
  the consumer check does not steal real rows for 40 min).

Planted tests (all pass):
- `lane_queue.py --test-review-claim`: CLAIMREVIEW-EMPTY PASS (3
  dispatcher-produced rows, dispatcher claim → got [] + 3 producer-lane skip
  reasons, backlog 3); CLAIMREVIEW-OLDEST PASS (oldest eligible 920 returned
  ahead of newer 921 and the dispatcher rows; dry-run stamps nothing);
  REVIEW-CLAIM TEST PASS (no double claim, own-lane skip, TTL expiry).
- `lane_queue.py --test`: TEST PASS (no regression).
- CLI planted in a scratch tree: 3 dispatcher-produced rows →
  `claim-review dispatcher --n 3` printed the 3 `# skipped ... producer-lane
  dispatcher` lines + CLAIMREVIEW-EMPTY and exited 3; after adding an older
  teamwork row the same command claimed it (920.md, review_claimed_by stamped)
  and exited 0.

consumer-check: `python3 plans/context/lane_queue.py claim-review dispatcher --n 3 --dry-run` → would claim jobs/ctx/31896.md + jobs/ctx/32037.md, `# would claim 2 review rows for dispatcher (ttl 40m, backlog 32)`, exit 0, with 30 `# skipped ... producer-lane dispatcher (lane=... owner=ravi claimed_by=dispatcher)` lines on stderr naming why the rest of the backlog is not dispatcher-reviewable. (Dry-run: no real row stamped.)

Note for the dispatcher: exit 3 / CLAIMREVIEW-EMPTY means its review slots
cannot be filled from this backlog — the rows need another lane (reviews /
learning / teamwork), not overflow production in the review slots. Partial
claims (got < K, exit 0) now also list every skip reason on stderr.
