# FIX-PUSHER-QUEUE-DRAIN (row 6216) — closed with measured evidence, no code change

Measured 2026-12-13 16:43–16:44 EST (TZ=America/New_York). The defect named at
06:18 (queue 87, oldest 42.2 min, median 25.1 min, last cycle 0 commits / 9
calls of blob fetches) no longer exists; the batch regime already in
plans/context/pusher.py (one batch commit per ~3-min cycle, FIX-2235) drains
the queue. No pusher.py edit made — changing working code would be churn.

## Current state (16:43:30 EST)
- context/gitq/QUEUE.jsonl: depth 2 (CONVERGE-1635-1213, TLDR-1632-1213),
  ages 1.55 / 1.52 min, oldest 1.55 min, median 1.54 min.
- pusher.py --status: queue 2, own_calls_last_hour 145 (cap in code 160),
  last cycle 16:43:19 landed 1 commit / 5 jobs / 7 calls, sha 6fc2477,
  paused_until 0, no STOP file. Heartbeat 16:43:19 (~62 s old at check);
  pusher process alive (--loop 180).

## Sustained window (hidden_files/gitq/LOG.md, 15:34–16:43 EST, 69 min)
- 24 logged cycles; queue after each cycle max 7, values
  [1,2,0,0,0,0,1,2,3,1,0,2,0,2,2,2,4,1,3,4,4,7,4,2] — depth <20 throughout,
  well past the 30-min sustained requirement.
- own last hr max 151 (<=250 required) across the window.
- blobGET 0 in every cycle — the per-file blob GET drain problem is gone
  (cache/base-tree reuse already in place).
- 22 batch commits landed 78 jobs in the window.

## No lost jobs
- Ledger files match landed batches 1:1, e.g. jobs/ledger/20261213-164314.json
  = 5 entries [AUDIO-U06-PAUSE, AUDIO-U04-PAUSE, AUDIO-U05-PAUSE,
  SYNC-MERGE-1643, SWEEP-1643] = the 16:43 batch's 5 jobs; 164025 (2) and
  163653 (3) likewise match their batches.

## Verdict vs objective
Queue <20 ✓ (max 7 over 69 min), oldest <10 min ✓ (1.55 min now; cycles land
every ~3 min with queue returning to 0–4), own_calls_last_hour <=250 ✓
(145 now, max 151), 0 lost jobs ✓ (ledger per landed job). Closed done.
