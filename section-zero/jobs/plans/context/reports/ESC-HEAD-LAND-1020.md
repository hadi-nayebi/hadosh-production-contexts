# ESC-HEAD-LAND-1020 (row 48586) — fresh-pull postgrep at muse/sz-jobs head

STATS: gaps_closed=0 json_writes=0 sourced_bullets=3

## CLAIMS
- jobcommit.py dup_fm_keys gate AT HEAD 2026-12-14 10:44 EST: pusher remote_map.json blob 77e05c48db70cff4fe40d2f00a04a145d7d72eef exactly matches local git-blob hash; head-cache grep dup_fm_keys count 8 (>=1 PASS). Correction owed in n-1458 is landed.
- Rows 48252/48506/48199/48159/48332/48546/48639 ABSENT at head at 10:33/10:36/10:40/10:42/10:44 EST checks (head max ctx row 48119); all exist locally with status/deadline intact and their commits already sit in gitq INFLIGHT — no duplicate flip/mint/re-enqueue made.
- Exact pusher blocker: last landed batch a7f6b25 10:31:23 EST (3 jobs, queue 64); 10:39:06 cycle BATCH jobs 0, sync snap fail EOFError, head moved before PATCH, retry non-FF (422) batch back in queue. Queue depth 10:44 EST: INFLIGHT 74 + QUEUE 16 = 90; pusher not paused, no STOP file, own_calls_last_hour 115. Landing owed by pusher next successful cycle; re-postgrep after it. token esc-head-land-1020-dispatch-1044
