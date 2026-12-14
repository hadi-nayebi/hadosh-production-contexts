# DASH-FUTURE-READNOW-1343 — row 52386, dispatcher worker, 2026-12-14 14:36 EST (dl14:54)

## STATS
- collect.py VERSION 160 -> 161; branch_sync age/future vs panel READ time via
  new `_branch_sync_timing(stamp_dt, read_now=None)` (read_now defaults
  datetime.now(TZ) at read), replacing collect-start `(NOW - _t)` comparisons.
  >2 min future threshold and -10..0 age clamp unchanged.
- Edited 14:34:13 EST in a verified no-collect gap (pgrep dashboard/collect.py
  empty before and after edit).
- test_v161.py planted both cases, output `test_v161 PASS`; py_compile ok.
- ship.py local dashboard commit 8b8c330; mirror FAILED 422 'Update is not a
  fast forward' on muse/sz-dashboard (remote ahead of local base, not forced;
  local commit kept, next ship retries; divergence is dashboard-lane work).
  Ship also carried already-dirty tracked FLAGS.md/LOG.md/SNAP_LOG.md/
  mainchat.stamp/unit_events.json (ship.py commits every tracked change).
- Next snapshot: gen 2026-12-14 14:34:54 EST, collector_version=161,
  errors=[], branch_sync at=14:33 age_min=1 future_stamp=false ok=true.

## CLAIMS
- Stamp written during a long collect (collect-start+150s, read after stamp)
  no longer flags future; genuinely future stamp (read+300s) still flags.
  Both planted in test_v161.py; old comparison asserted to flag case 1.
- Snapshot840 defect (gen13:43, branch_sync at13:45 future=true age0 ok=true)
  cannot recur from collect duration alone; future_stamp now means the gitq
  stamp is >2 min ahead of when the panel read it.

consumer-check: row names no consumer: command; consumer = next snapshot:
generated_at 2026-12-14 14:34:54 EST collector_version 161 errors []
branch_sync={'at': '14:33', 'age_min': 1, 'future_stamp': False, 'ok': True, 'pulled': 0, 'conflicts': 0}
