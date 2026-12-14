# PUSHER-INCOMPLETEREAD-0405 producer report (row 38284, 2026-12-14 05:02 EST)
STATS: new_items=1 sourced_items=1 gaps_closed=0 json_writes=0
CLAIMS:
1. Root cause: context/branchsync.py snapshot() single urlopen(tarball).read(); truncation -> IncompleteRead, fallback <=20 blob GETs, stale_local=true (gitq LOG fail IncompleteRead most cycles 2026-12-14 02:19-04:53).
2. Fix: branchsync._download() chunked 256KB, IncompleteRead partial kept + Range resume (206 append / 200 restart), 2/4/8s backoff, 4 attempts; snapshot() re-downloads <=3x on truncated gzip/tar parse, SNAP written only after full parse; pusher_supervise.sh restart_if_stale also on branchsync.py.
3. Planted test context/tests/test_branchsync_incompleteread.py ALL PASS (resume-206, range-ignored-200, persistent-failure raises; mocked, no network).
4. Live consumer: pusher restarted 04:54:06 EST pid 96681 via supervise; gitq LOG 3 consecutive ok: 04:56:05 sync snap 3, 04:58:25 sync snap 3 pulled 3, 05:00:57 sync snap 2 pulled 2, blobGET 0 all.
consumer-check: dashboard snapshot noema_effect.branch_sync ok=true, stale_local=false -- snapshot.json generated 2026-12-14 05:01:23 EST noema_effect.branch_sync ok=True at 05:00 fail_reason=None stale_local=False
  output: snapshot.json generated 2026-12-14 05:01:23 EST branch_sync={'at':'05:00','age_min':0,'ok':True,'pulled':2,'conflicts':1,'fail_reason':None} stale_local=False; gitq LOG 04:56:05 sync snap 3 / 04:58:25 sync snap 3 pulled 3 / 05:00:57 sync snap 2 pulled 2
