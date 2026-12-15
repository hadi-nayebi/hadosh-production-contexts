---
id: GATE-1505p
family: GATE
stage: report
status: done
owner: ravi
updated: "2026-12-15 15:02 EST"
attempts: 1
target_file: plans/context/branchsync.py
---

done GATE-1505p PUSHER-API-SNAP-1500: branchsync pull-down via REST blobs (only needed blobs, sha-checked, 30/cycle budget, refuse on incomplete), truncated tree walked, tarball fallback only on 5xx/no api. Root cause: codeload tarball truncated every cycle from 14:22 (91.0/96.3 MB), all cycles refused, queue blocked 14:10-14:56. Selftest context/tests/test_branchsync_api.py 9/9; old tarball test ALL PASS; pusher selftests delete/inbox/noema-pull PASS. First cycle 14:57 landed 28 jobs, 22 blob GETs (29 calls total).
