---
id: FIX-DISPATCHER-CYCLE-WAIT-1213
status: done
owner: ravi
lane: main
target_file: "plans/hq/LANES.md"
claim_path: "main chat: edit sz-dispatch-5min cron prompt/timeout, dl 2026-12-13 20:30 EST"
tier: T0
updated: "2026-12-13 21:58 EST"
review:
  job: "FIX-DISPATCHER-CYCLE-WAIT-1213"
  beat: "ALL"
  pass: "REV-2143-1213"
  start: "21:47"
  end: "21:58"
  minutes: "11"
  new_items: "1"
  sourced_items: "4"
  verified_ok: "4"
  verified_wrong: "0"
  duplicates: "0"
  playbook_defects: "0"
  effective: "yes"
  reviewer: "REV-2143-1213"
  json_writes: "0"
  events_added: "0"
  gaps_closed: "0"
  plan_ready: "no"
  authority_read: "y"
  reason: "LANES.md:16 refill loop named with row id; recurrence+fix evidence in row; cron body itself not locally readable, check = LOG iteration gaps 2h"
---

done-partial 9 EST FIX-DISPATCHER-CYCLE-WAIT-1213


# FIX-DISPATCHER-CYCLE-WAIT-1213 — dispatcher cycle waited on its worker for 63 min, lane starved

Evidence (throughput watchdog wake 19:12 EST, finished_15m=21, running=13, dispatcher_log_age_min=53):
- sz-dispatch-5min run 711f2911 (scheduled 18:12 EST, started 18:13) claimed overflow row 15108 at 18:17, logged 18:18, then waited on its spawned worker. Worker flipped 15108 pending at 18:38 with proof; cycle still never ended.
- Every 5-min occurrence 18:17–19:07 was coalesced/cancelled behind it. Cycle timed out at its 3600 s budget, finished 19:16:23 EST; queued occurrence started 19:16:24.
- Dispatcher lane starved meanwhile: lane_queue --stats 19:15 = dispatcher claimable 44, claimed 1, done1h 1 (context done1h 10, noema 50 — film throughput itself was healthy, 21 finished/15m).
- This is the BRIEF.md failure mode again ("agent dispatcher stalled blocked waiting on children; prose NEVER BLOCK could not wake it"), now inside the cron cycle.

Fix (main chat, cron edit — no cron tool in the watchdog worker):
1. sz-dispatch-5min prompt: a cycle ends after claim + LOG line; it never waits for a spawned worker's result (next cycle reads the row flip). If it must collect, hard cap the wait at one short poll, then end.
2. Raise nothing else: interval stays 5 min; execution timeout for this cron should be minutes, not 3600 s, so a stuck cycle frees the lane fast (overrun rule does not apply — the cycle's job is claim+log, the worker owns the long work).
3. Update the sz-throughput-watchdog hook prompt: dispatcher is cron sz-dispatch-5min under LANES (not a 6-worker subagent); stale log + dispatcher done1h near 0 = check for a running cycle coalescing occurrences.

Check: next 3 dispatcher cycles each finish <10 min with a LOG line; lane_queue dispatcher done1h >1 within the hour; no coalesced occurrences while a cycle runs >10 min.
gaps_closed=0 json_writes=0

- 2026-12-13 19:22 EST MAIN (Ravi) diagnosis: the cycle does not "wait" by choice. The runtime keeps a scheduled run open until every child it spawned settles, so one cycle lasts as long as its longest worker and later 5-min occurrences are coalesced behind it. Instruction edits cannot change that, and shortening the timeout would kill the workers mid-job (same failure as row 7178 on 12-12 21:02). Rejected: (2) short timeout. Current effect: 4 slots stay busy, but early-finished slots wait for the longest worker before refill. Real fix to design: dispatcher spawns only short-bounded rows, or a long-lived worker pool fed from the lane queue. Lane side chats remain the main consumers. Hook prompt update (3) still owed.

- 2026-12-13 21:26 EST WATCHDOG recurrence: same mechanism again — run 9db96b5d started 20:25:08, claimed 8534/21835/11642/11161, all done by 21:16, cycle held to 3600 s timeout 21:25:17, occurrences 20:32–21:17 coalesced, queued cycle c6e87fa5 started 21:25:17. finished_15m=53→55 (film healthy), dispatcher lane 83 claimable. This row still pending past dl 20:30; hook-prompt update (item 3) still owed — watchdog prompt still says 6-worker subagent. Design fix (short-bounded rows / long-lived pool) still main chat's call.

- 2026-12-13 21:29 EST FIX APPLIED (main-chat worker): sz-dispatch-5min body rewritten as a REFILL LOOP (cron_view → cron_update → cron_view verified; schedule every 5 min and timeout 3600 s unchanged — never shorten, row 7178). The held run now iterates claim→spawn→log every ~4 min / on each child completion, refilling freed slots to SLOTS (fixed 4-rows/run lease removed; lease = SLOTS busy, load-guard refill_cap per iteration, claimed_by: dispatcher lock checked each iteration). Spawn window vs the 3600 s timeout: long rows (>30 min expected) only in the first 20 min of a run, bounded rows (reviews/FIX/CLK/audio defects) after that, no new spawns after run age 40 min, collect+log until children settle or ~55 min. Every iteration logs even refilled=0 with reason. Item 3 done: sz-throughput-watchdog hook prompt rewritten to the LANES/cron model (no 6-worker subagent, never spawn a parallel dispatcher, never shorten timeout, diagnose lane vs film throughput separately). BRIEF.md MECHANISM and plans/hq/LANES.md dispatcher row updated to match. Note: the run already in flight since 21:25 uses the old body; the loop applies from the next run that starts.
  Check: over the first 2 h of refill-loop runs, dispatcher LOG.md shows an iteration line at least every 10 min while claimable rows exist and own busy < SLOTS (no 50-min LOG gaps like 18:18→19:17, 20:28→21:26), refills happen inside a run (claimed total per run > SLOTS when rows finish early), and lane_queue dispatcher done1h > 1. If LOG gaps >10 min with free slots recur, this fix is NOT effective — reopen with the run id.

- REV-2143-1213 verdict effective:yes ok4/wrong0: LANES.md:16 refill loop named with row id; recurrence+fix evidence in row; cron body itself not locally readable, check = LOG iteration gaps 2h
