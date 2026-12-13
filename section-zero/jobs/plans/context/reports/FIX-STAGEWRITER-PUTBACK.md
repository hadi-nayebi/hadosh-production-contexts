# FIX-STAGEWRITER-PUTBACK report (row 18813, 2026-12-13 15:02 EST) — done-unreviewed

STATS: gaps_closed=0 json_writes=0; tool fix only. GitHub calls by this worker: 0.
Target (verified exact path): plans/context/stage_writer.py

## Fault

Stage LOG 2026-12-13 14:37:36 EST: `LOOP ERROR RemoteDisconnected: Remote end
closed connection without response`. main_cycle() had already emptied
STAGE_QUEUE.jsonl via take_all(); the only put_back paths were Stop
(rate-limit/hour-cap) and not-landed (head moved twice). A generic exception
from gh.call (RemoteDisconnected) propagated to the --loop handler, which only
logs, so the taken entries were silently dropped from the queue (spool dirs
retained). Dropped: 1797190385607-FIX-B072-VOID-DUP-1424 and
1797190341145-11161 (evidence: plans/context/reports/FIX-B072-VOID-DUP-1424.md,
plans/jobs/ctx/11171.md, plans/context/reports/UPDF-APPLY-U04-B045.md).

## Fix (plans/context/stage_writer.py, main_cycle)

- New generic `except Exception` handler around the whole post-take_all cycle:
  put_backs the taken entries (prepended, so order vs entries enqueued during
  the cycle is preserved), logs
  `ERROR <Type>: <msg> | <restored>/<taken> entries back in queue | calls <n>`,
  and returns that string instead of propagating to the --loop handler, so the
  next cycle retries the same entries.
- `landed` flag set the moment commit_and_patch succeeds: a later failure
  (ledger/conflicts/state) never re-queues an already-landed batch. The Stop
  handler got the same guard.
- Dry-run entries were never taken, so they are never put back (no duplicates).
- If put_back itself fails, the log names every unrestored entry id and notes
  the spool dirs are kept for manual re-enqueue (no silent loss).
- Module docstring updated: ANY failure after take_all() puts entries back;
  only a landed batch is consumed.
- Unchanged: an exception in the pre-take_all /rate_limit call leaves the queue
  untouched (entries not yet taken) and still surfaces as LOOP ERROR; the next
  cycle retries. A deterministic (poison) entry now retries each cycle with a
  visible ERROR log line instead of vanishing — same property the Stop path
  already had.

## Test (simulated, planted RemoteDisconnected)

work/18813/test_putback.py — temp STAGE_HID, fake gh module, no GitHub, real
queue/spool untouched. Output work/18813/test-output.txt, rc=0:

```
ERROR RemoteDisconnected: Remote end closed connection without response | 2/2 entries back in queue | calls 1
case1 out='ERROR RemoteDisconnected: Remote end closed connection without response (2 entries back in queue)' queue 2->2 ids=['1797190385607-FIX-B072-VOID-DUP-1424', '1797190341145-11161']
case1 PASS planted RemoteDisconnected: queue restored 2/2, same ids/order
STOP 429 rate limit on /repos/hadi-nayebi/hadosh-production-contexts/git/ref/heads/muse/sz-next - hard stop | calls 1
case2 out='STOP 429 rate limit on /repos/hadi-nayebi/hadosh-production-contexts/git/ref/heads/muse/sz-next - hard stop' queue ids=['1797190385607-FIX-B072-VOID-DUP-1424', '1797190341145-11161']
case2 PASS Stop/429: queue restored 2/2
ERROR RuntimeError: ledger boom | 0/2 entries back in queue | calls 4
case3 out='ERROR RuntimeError: ledger boom (0 entries back in queue)' queue ids=[]
case3 PASS landed-then-error: batch not re-queued (queue 0)
ERROR RuntimeError: plan boom | 0/2 entries back in queue | calls 0
case4 out='ERROR RuntimeError: plan boom (0 entries back in queue)' queue ids=['1797190385607-FIX-B072-VOID-DUP-1424', '1797190341145-11161']
case4 PASS dry-run error: queue unchanged 2/2, no duplicates
ALL PASS (4/4)
```

Case 1 is the exact 14:37 shape: RemoteDisconnected on the ref GET after
take_all(), with the two dropped spool ids — queue restored 2/2, same ids,
same order, ERROR line in the stage LOG. Case 2 = Stop regression, case 3 =
landed batch not re-queued, case 4 = dry-run no duplicates.
py_compile clean.

## Caveat — running loop still has the old code

The live writer (pid 30684, `stage_writer.py --loop 300`, started 13:26 EST,
PPID 1, no supervisor visible) imported the pre-fix code; this fix applies to
any new --once/--loop process only. HQ/supervisor must restart that loop
(between cycles; queue was 0 at 15:02 EST, last batch 14:57:41) for the fix to
be live. This worker did not kill the shared writer: killing it mid-cycle with
the old code would risk the exact drop being fixed, and restart ownership was
not in the task. Until restart, the fault is still live in that process.
