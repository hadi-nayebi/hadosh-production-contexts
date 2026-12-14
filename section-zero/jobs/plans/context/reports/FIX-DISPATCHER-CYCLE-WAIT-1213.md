# FIX-DISPATCHER-CYCLE-WAIT-1213 — producer report (main chat, 2026-12-13 21:29 EST)
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. sz-dispatch-5min cron body rewritten as a REFILL LOOP (iterate claim→spawn→log every ~4 min / on child completion, refill to SLOTS, long rows only first 20 min of run, no new spawns after run age 40 min); schedule every 5 min and timeout 3600 s unchanged — src: cron_view readback 2026-12-13 21:29 EST (interval@5m, timeout_secs 3600).
2. sz-throughput-watchdog hook prompt rewritten off the 6-worker subagent model to LANES/cron model (never spawn parallel dispatcher, never shorten timeout) — src: hooks_update readback 2026-12-13 21:29 EST.
3. BRIEF.md MECHANISM + plans/hq/LANES.md dispatcher row updated to the refill-loop mechanism — src: both files edited this run.
Check: over the first 2 h of refill-loop runs, dispatcher LOG.md iteration lines at least every 10 min while claimable rows exist and own busy < SLOTS (vs 18:18→19:17 and 20:28→21:26 gaps), claimed per run > SLOTS when rows finish early, lane_queue dispatcher done1h > 1.
