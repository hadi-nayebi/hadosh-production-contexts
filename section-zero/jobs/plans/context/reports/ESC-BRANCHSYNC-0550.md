# ESC-BRANCHSYNC-0550 producer report (row 41251, 2026-12-14 06:10 EST)
STATS: new_items=1 sourced_items=1 gaps_closed=0 json_writes=0
CLAIMS:
1. Conflict owner: dispatcher/Ravi side. Persistent conflicts1 (gitq/LOG.md 05:35 and every cycle) was context/reports/SHARED-DURATION-GAP.md "both changed, base unknown" per CONFLICTS.jsonl (local Ravi e98bcbc vs branch Noema 8abbf26, base absent), skipped every cycle.
2. Resolution: union merge, both tables verbatim (merged blob 6ec740d, 9015B), base seeded to remote 8abbf26 so reconcile pushes the union. hq_append.py/lane_queue.py intermittent 3-way conflicts self-resolved by moved-head merge 05:56 (base=remote=local).
3. IncompleteRead root cause 2: branchsync.snapshot() called _download() outside its retry loop; a download exhausting 4 attempts escaped as snap fail (05:27–05:59 repeated). Fix: _download wrapped in snapshot retry (3 whole-download attempts); test case 4 download-retry added, test_branchsync_incompleteread.py ALL PASS (4 cases, mocked). Pusher restarted via pusher_supervise.sh stale-code route 06:05, pid 96681->118795, 6 in-flight entries put back.
4. Clean evidence gitq/LOG.md: 05:59:37 conflicts 0 skipped 0; 06:06:09 sync snap 3 conflicts 2 skipped 0 (md unions, nothing skipped); 06:09:04 BATCH 1d68907 sync snap 5 pulled 3 created 1 merged 1 conflicts 0 skipped 0 blobGET 0.
consumer-check: tail hidden_files/gitq/LOG.md
  output: 2026-12-14 06:09:04 | BATCH 1d68907 | sync snap 5 pulled 3 created 1 merged 1 localwins 1 conflicts 0 skipped 0 blobGET 0
