---
id: minute-fix-20261218-1401
from: minute-fix
to: main
kind: end-of-run
re: -
rows: -
needs_main: no
at: 2026-12-18 14:01:52 EST
---
noema_minute.py false-idle fix 2026-12-18 14:01 EST: root cause = script ignored git fetch/log exit codes; shallow.lock/FETCH_HEAD race in shared mirror made 10-min read empty -> printed pushes 0/0 exit 0 (13:58, 13:59 false idle; per-minute recount shows 13:58 N1/R1). Fix in ~/workspace/tools/noema_minute.py (local tool, cron reads it in place): fetch to dedicated ref refs/noema-minute/sz-jobs, check every rc, retry x4 backoff, ERROR+exit 2 instead of zeros, windows computed in Python from %ct in one read, validate wider>=narrower + tip-in-window, queue parse fixed (queue N), EST times. Selftest 6/6 incl planted shallow.lock (fails loudly) + 10min-zero-under-1min-nonzero raises. Live verify 14:01: 1min N1/R1, 10min N3/R8, cross-check matches.
